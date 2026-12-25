# Add shops of the open Overture Maps data (https://overturemaps.org, CDLA-Permissive-2.0 and Apache-2.0) to 「找店家」:
# writes data/shops_overture.json for the region the page shows.
#
#   py -m pip install pyarrow requests
#   py tools/fetch_overture.py                          # newest release
#   py tools/fetch_overture.py --release 2026-12-16.0
#
# Only food places whose own name says they sell a dish of the catalog are kept (「阿明牛肉湯」), with a confidence of
# MIN_CONFIDENCE or more that the place exists. The data has no rating. Run tools/fetch_shops.py first: shops that are
# already in data/shops.json are left out here.

import argparse
import io
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from catalog import load_catalog  # noqa: E402
from chat import find_dishes, normalize, recipe_names  # noqa: E402
from places import MORE_SHOPS_FILE, PAGE_REGION, REGIONS, distance_km, load_map, load_shops  # noqa: E402

BUCKET = "https://overturemaps-us-west-2.s3.amazonaws.com/"
SOURCE = "Overture Maps 開放地點資料"
COLUMNS = ["names", "addresses", "bbox", "confidence", "taxonomy", "operating_status", "phones", "websites"]
BOX = (119.95, 22.4, 121.1, 23.9)      # west, south, east, north
MIN_CONFIDENCE = 0.7
SAME_SHOP_KM = 0.3
# In a shop name these words do not tell that the dish is sold: 烤肉 is mostly a barbecue restaurant, 花捲 is found in
# 麻花捲, 魚粥 in 草魚粥, and 高山茶 is mostly a tea shop.
UNCLEAR = ("烤肉", "花捲", "春捲", "高山茶", "肉乾", "魚粥", "黑白切", "鳳爪", "肉包")
COUNTY = {"台南": "台南市", "高雄": "高雄市"}


class RemoteFile(io.RawIOBase):
    # The part of a file on the web that pyarrow asks for; whole files are about 850 MB.
    def __init__(self, url, size):
        import requests
        self.url, self.size, self.position, self.session = url, size, 0, requests.Session()

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=0):
        self.position = offset + (0 if whence == 0 else self.position if whence == 1 else self.size)
        return self.position

    def read(self, count=-1):
        count = self.size - self.position if count is None or count < 0 else count
        if not count:
            return b""
        answer = self.session.get(self.url, headers={"Range": f"bytes={self.position}-{self.position + count - 1}"}, timeout=60)
        answer.raise_for_status()
        self.position += len(answer.content)
        return answer.content


def listing(query):
    import requests
    answer = requests.get(BUCKET + query, timeout=30)
    answer.raise_for_status()
    return answer.text


def newest_release():
    return sorted(re.findall(r"<Prefix>release/([^/<]+)/</Prefix>", listing("?list-type=2&prefix=release/&delimiter=/")))[-1]


def download(release):
    import pyarrow.parquet as parquet
    west, south, east, north = BOX
    text = listing(f"?list-type=2&prefix=release/{release}/theme=places/")
    files = [(BUCKET + key, int(size)) for key, size in re.findall(r"<Key>([^<]+\.parquet)</Key>.*?<Size>(\d+)", text)]

    def groups(file):
        meta = parquet.ParquetFile(RemoteFile(*file)).metadata
        columns = {meta.row_group(0).column(i).path_in_schema: i for i in range(meta.num_columns)}
        for number in range(meta.num_row_groups):
            edge = {key: meta.row_group(number).column(columns["bbox." + key]).statistics for key in ("xmin", "xmax", "ymin", "ymax")}
            if edge["xmin"].min <= east and edge["xmax"].max >= west and edge["ymin"].min <= north and edge["ymax"].max >= south:
                yield file, number

    def rows(part):
        file, number = part
        return parquet.ParquetFile(RemoteFile(*file)).read_row_group(number, columns=COLUMNS).to_pylist()

    with ThreadPoolExecutor(6) as pool:
        parts = [part for found in pool.map(lambda file: list(groups(file)), files) for part in found]
        return [row for found in pool.map(rows, parts) for row in found
                if west <= row["bbox"]["xmin"] <= east and south <= row["bbox"]["ymin"] <= north]


def town_finder(outline):
    # (lat, lng) -> (city, town) from the drawn map, None outside it.
    projection = outline["projection"]
    towns = []
    for town in outline["towns"]:
        rings = [[tuple(map(int, pair.split())) for pair in ring.split("L")] for ring in re.findall(r"M([^Z]+)Z", town["path"])]
        xs, ys = zip(*(point for ring in rings for point in ring))
        towns.append((town["city"], town["name"], rings, (min(xs), min(ys), max(xs), max(ys))))

    def find(lat, lng):
        x, y = (lng - projection["west"]) * projection["x"], (projection["north"] - lat) * projection["y"]
        for city, name, rings, (left, top, right, bottom) in towns:
            if left <= x <= right and top <= y <= bottom:
                inside = False
                for ring in rings:
                    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
                        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                            inside = not inside
                if inside:
                    return city, name
        return None
    return find


def address_of(row, city, town):
    # City and town from the map; the street only when it is written in Chinese (many are romanised).
    county = COUNTY.get(city) or ("嘉義市" if town in ("東區", "西區") else "嘉義縣")
    street = ((row.get("addresses") or [{}])[0].get("freeform") or "").replace("臺", "台").replace("台灣", "").strip()
    street = re.sub(rf"^\d{{3,6}}\s*|{county}|{town}", "", street).strip()
    return county + town + (street if re.search(r"[路街巷道村里段]", street) and not re.search(r"[A-Za-z]{3}", street) else "")


def shop_of(row, recipes, words, find_town):
    name = ((row.get("names") or {}).get("primary") or "").strip()
    hierarchy = (row.get("taxonomy") or {}).get("hierarchy") or []
    if (hierarchy[:1] != ["food_and_drink"] or (row.get("confidence") or 0) < MIN_CONFIDENCE
            or row.get("operating_status") in ("permanently_closed", "temporarily_closed")):
        return None
    text = normalize(name)
    if not any(word in text for word in words):
        return None
    dishes = [recipe["id"] for start, end, recipe in find_dishes(text, recipes)
              if text[start:end] not in UNCLEAR and not text[start:end].isascii()]
    lat, lng = row["bbox"]["ymin"], row["bbox"]["xmin"]
    place = find_town(lat, lng) if dishes else None
    if not place:
        return None
    shop = {"name": name if len(name) <= 30 else name[:29] + "…", "address": address_of(row, *place), "city": place[0],
            "dishes": list(dict.fromkeys(dishes)), "lat": round(lat, 5), "lng": round(lng, 5)}
    phone = phone_of(row)
    return {**shop, "phone": phone} if phone else shop


def phone_of(row):
    # Landlines only: a mobile number may be somebody's own.
    numbers = [re.sub(r"\D", "", str(phone)) for phone in row.get("phones") or []]
    numbers = ["0" + number.removeprefix("886").lstrip("0") for number in numbers]
    return next((f"{number[:2]}-{number[2:]}" for number in numbers if re.fullmatch(r"0[2-8]\d{7,8}", number)), None)


def score(row):
    # How sure we are that a guest can find and reach the place. It says nothing about the taste.
    street = ((row.get("addresses") or [{}])[0].get("freeform") or "").strip()
    return (row.get("confidence") or 0) + .05 * bool(street) + .05 * bool(phone_of(row)) + .03 * bool(row.get("websites"))


def build(rows, recipes, known, find_town):
    # The best described places first; the same name close by is the same shop.
    words = {name for recipe in recipes for name in recipe_names(recipe) if len(name) >= 2 and not name.isascii()}
    plain = lambda name: re.sub(r"[\W_]|店$", "", normalize(name))
    seen = {}
    for shop in known:
        if "lat" in shop:
            seen.setdefault(plain(shop["name"]), []).append(shop)
    shops = []
    for row in sorted(rows, key=score, reverse=True):
        shop = shop_of(row, recipes, words, find_town)
        if not shop:
            continue
        same = seen.setdefault(plain(shop["name"]), [])
        if all(distance_km(shop["lat"], shop["lng"], other["lat"], other["lng"]) > SAME_SHOP_KM for other in same):
            same.append(shop)
            shops.append(shop)
    return shops


def main():
    parser = argparse.ArgumentParser(description="從 Overture Maps 開放資料產生 data/shops_overture.json")
    parser.add_argument("--release", help="版本，例如 2026-12-16.0（預設最新）")
    release = parser.parse_args().release or newest_release()
    rows = download(release)
    cities = REGIONS[PAGE_REGION]
    shops = [shop for shop in build(rows, load_catalog()["recipes"], load_shops()["shops"], town_finder(load_map())) if shop["city"] in cities]
    lines = ",\n".join(json.dumps(shop, ensure_ascii=False, separators=(",", ":")) for shop in shops)
    MORE_SHOPS_FILE.write_text(f'{{"source": "{SOURCE}", "updated": "{release[:10]}", "shops": [\n{lines}\n]}}\n', encoding="utf-8")
    print(f"{len(rows)} 個地點，{len(shops)} 家店名寫了圖鑑裡的菜，已寫入 {MORE_SHOPS_FILE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
