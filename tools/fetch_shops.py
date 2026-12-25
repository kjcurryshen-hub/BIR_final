# Build data/shops.json for the 「找店家」 page from the Tourism Administration's open data of restaurants
# (https://data.gov.tw/dataset/7779, 政府資料開放授權條款第 1 版).
#
#   py tools/fetch_shops.py                    # download and build
#   py tools/fetch_shops.py --input file.zip   # use a downloaded file (.json or .zip)
#
# Only restaurants whose name or description names a dish of the catalog are kept, with the dishes found. The data has
# no rating, and a restaurant that sells a dish without mentioning it is missed.

import argparse
import datetime
import io
import json
import re
import sys
import zipfile
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from catalog import load_catalog  # noqa: E402
from chat import find_dishes, normalize  # noqa: E402
from places import CITIES, SHOPS_FILE  # noqa: E402

DATASET = "https://data.gov.tw/api/v2/rest/dataset/7779"
SOURCE = "交通部觀光署「餐飲 - 觀光資訊資料庫」開放資料"
# Names too general to say what a shop sells.
TOO_GENERAL = {"sandwich-taiwan", "sushi-taiwan", "hot-pot-taiwan", "steamed-fish", "fried-rice", "goose-meat"}


def download(url):
    with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 (course project)"}), timeout=120) as response:
        return response.read()


def dataset_url():
    files = json.loads(download(DATASET))["result"]["distribution"]
    for item in files:
        if "JSON" in f"{item.get('resourceFormat')} {item.get('resourceDescription')}".upper():
            return item["resourceDownloadUrl"]
    raise SystemExit("資料集裡找不到 JSON 檔，請到 https://data.gov.tw/dataset/7779 手動下載，再用 --input 指定。")


def read_records(raw):
    # The restaurant list inside a .json file or a zip of them, whatever the outer keys are called.
    if raw[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            for name in archive.namelist():
                if name.lower().endswith(".json"):
                    records = read_records(archive.read(name))
                    if records:
                        return records
        return []
    data = json.loads(raw.decode("utf-8-sig"))
    lists = [data] if isinstance(data, list) else [value for value in data.values() if isinstance(value, list)] if isinstance(data, dict) else []
    return next((rows for rows in lists if rows and isinstance(rows[0], dict) and "RestaurantName" in rows[0]), [])


def text_of(value):
    if isinstance(value, dict):
        return "".join(text_of(item) for item in value.values())
    if isinstance(value, list):
        return "、".join(filter(None, (text_of(item) for item in value)))
    return "" if value is None else str(value)


def address_of(value):
    if not isinstance(value, dict):
        return text_of(value)
    # Some streets repeat the city and town.
    return re.sub(r"^(\D{2}[縣市]\D{1,3}?[鄉鎮市區])\1", r"\1", "".join(str(value.get(key) or "") for key in ("City", "Town", "StreetAddress")))


def phone_of(value):
    phones = value if isinstance(value, list) else [value]
    phone = phones[0] if phones else ""
    return text_of(phone.get("Tel") if isinstance(phone, dict) else phone)


def shop_of(row, recipes):
    # One restaurant as the page needs it, or None when it names no dish or has no city.
    dishes = [recipe["id"] for _, _, recipe in find_dishes(normalize(f"{row.get('RestaurantName')}。{text_of(row.get('Description'))}"), recipes)]
    dishes = [dish for dish in dict.fromkeys(dishes) if dish not in TOO_GENERAL]
    address = address_of(row.get("PostalAddress") or row.get("Address")).replace("臺", "台")
    city = next((city for city in CITIES if city in address[:12]), "馬祖" if "連江" in address[:12] else None)
    if not dishes or not city:
        return None
    shop = {"name": row["RestaurantName"].strip(), "address": re.sub(r"^\d{3,6}", "", address), "city": city, "dishes": dishes}
    try:
        lat, lng = float(row.get("PositionLat")), float(row.get("PositionLon"))
    except (TypeError, ValueError):
        lat = lng = 0
    if 21 < lat < 27 and 117 < lng < 123:
        shop.update(lat=round(lat, 5), lng=round(lng, 5))
    phone = phone_of(row.get("Telephones") or row.get("Phone"))
    if phone:
        shop["phone"] = re.sub(r"^\+?886-", "0", phone)
    hours = text_of(row.get("ServiceTimeInfo") or row.get("OpenTime")).strip()
    if hours:
        shop["hours"] = hours[:120]
    return shop


def build(records, recipes, updated):
    shops = [shop for shop in (shop_of(row, recipes) for row in records) if shop]
    shops.sort(key=lambda shop: (CITIES.index(shop["city"]), shop["name"]))
    return {"source": SOURCE, "updated": updated, "shops": shops}


def main():
    parser = argparse.ArgumentParser(description="下載觀光署餐飲開放資料，產生 data/shops.json")
    parser.add_argument("--input", type=Path, help="已下載的 .json 或 .zip")
    args = parser.parse_args()
    raw = args.input.read_bytes() if args.input else download(dataset_url())
    records = read_records(raw)
    if not records:
        raise SystemExit("檔案裡沒有餐飲資料（RestaurantName）。")
    result = build(records, load_catalog()["recipes"], datetime.date.today().isoformat())
    rows = ",\n".join(json.dumps(shop, ensure_ascii=False) for shop in result["shops"])
    SHOPS_FILE.write_text(f'{{"source": "{result["source"]}", "updated": "{result["updated"]}", "shops": [\n{rows}\n]}}\n', encoding="utf-8")
    print(f"{len(records)} 家餐飲，{len(result['shops'])} 家提到圖鑑裡的菜，已寫入 {SHOPS_FILE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
