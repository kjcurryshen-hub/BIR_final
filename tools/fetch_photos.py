# Download dish photos from Wikimedia Commons for the dishes without dataset photos.
#
#   py tools/fetch_photos.py                        # at least 1 photo per dish
#   py tools/fetch_photos.py --per-dish 5 --clip    # at least 5 photos per dish; CLIP keeps the candidates closest to
#                                                   # the dish name (downloads twice as many to choose from)
#   py tools/fetch_photos.py --only stinky-tofu     # only these dishes
#   py tools/fetch_photos.py --reject stinky-tofu   # the main photo is wrong: exclude it and fetch another one
#   py tools/fetch_photos.py --all                  # also dishes that already have dataset photos
#   py tools/fetch_photos.py --missing              # one more photo for every dish the site shows without a photo
#                                                   # (switched-off photos do not count)
#   add --rebuild-index to rebuild the search index afterwards, --no-review to skip the review page,
#   --search-tries N to ask a busy Commons API N times, --max-minutes M to stop after M minutes
# When Wikimedia rate-limits (HTTP 429/503) or the Commons API is still too busy after --search-tries tries, the run
# stops and keeps the photos it already saved; run it again later to go on. --wait-when-limited waits for the
# Retry-After the server asks for (up to 15 minutes) and tries again instead.
#
# Candidates come from data/photo_manifest.json (Wikidata images and earlier Commons searches) and from a Commons
# search for the dish's Chinese and English names. Commons only hosts freely licensed files; the author and license
# of every photo are saved with it in data/catalog.json ("photos", source_type "wikimedia"). New photos are saved as
# web/images/dishes/<id>/<hash>.webp (WebP, longest side 720 px). Photos listed in data/photo_exclude.txt
# (wikimedia/<recipe id>/<Commons file name>) are deleted and never downloaded again; the review page
# docs/photo_review.html (py tools/photo_review.py) writes that list. A Commons file is used for one dish only.
# Wikimedia asks automated clients to identify themselves: set BIR_CONTACT (for example an e-mail address) to add a
# contact to the User-Agent.

import argparse
import hashlib
import html
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from catalog import load_catalog, write_catalog_json  # noqa: E402
from tools.import_dataset import EXCLUDE, read_exclusions  # noqa: E402
from tools.photo_review import commons_file, wikimedia_line, wikimedia_photos  # noqa: E402

DATA = ROOT / "data"
WEB = ROOT / "web"
OUT = WEB / "images" / "dishes"
CATALOG = DATA / "catalog.json"
API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = ("BIRFinalProject-photo-fetch/4.0 (student course project; "
              + os.environ.get("BIR_CONTACT", "no contact given") + ")")
PAUSE = 0.5
SEARCH_PAUSE = 2.0
SEARCH_TRIES = 2      # Commons API is often "too busy": how many times to ask (--search-tries)
WORKERS = 1           # photos downloaded at the same time (Wikimedia rate-limits parallel downloads)
MAX_WAIT = 900        # longest Retry-After (seconds) that is honoured with --wait-when-limited
WAIT_WHEN_LIMITED = False   # default: stop the run when Wikimedia rate-limits or is still too busy
THUMB_WIDTH = 960
MAX_SIDE = 720
MIN_SIDE = 300
SEARCH_LIMIT = 20
IMAGE_TYPES = ("image/jpeg", "image/png", "image/webp")


class Limited(RuntimeError):
    # Wikimedia rate-limits (HTTP 429/503) or is still too busy after the allowed tries: the run stops and keeps
    # the photos it already has, instead of retrying again and again.
    pass


def retry_after(error, attempt):
    value = (error.headers.get("Retry-After") or "").strip() if error.headers else ""
    return int(value) if value.isdigit() else 10 * (attempt + 1)


def fetch(url, tries=4):
    for attempt in range(tries):
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code in (429, 503):
                wait = retry_after(error, attempt)
                if not WAIT_WHEN_LIMITED or wait > MAX_WAIT or attempt + 1 == tries:
                    raise Limited(f"Wikimedia 限速（HTTP {error.code}，要求等 {wait} 秒）") from error
                # --wait-when-limited: wait as long as the server asks (Retry-After), so the rate limit is respected.
                print(f"  伺服器請稍等，{wait} 秒後重試…", flush=True)
                time.sleep(wait)
                continue
            raise
    raise RuntimeError("下載失敗")


def thumb_url(filename, width=THUMB_WIDTH):
    return "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(filename) + f"?width={width}"


def plain(value, limit=120):
    text = html.unescape(re.sub(r"<[^>]+>", "", value or ""))
    return re.sub(r"\s+", " ", text).strip()[:limit]


def search_terms(query):
    # Chinese names are searched as a phrase: otherwise Commons matches files that share a single character.
    return f'"{query}"' if re.search(r"[\u4e00-\u9fff]", query) else query


def api(params, tries=None):
    # One Commons API request. Commons answers "too busy" when it is overloaded: ask again, at most `tries` times
    # (--search-tries), then stop the run (Limited).
    tries = tries or SEARCH_TRIES
    params = dict(params, action="query", format="json", formatversion="2")
    for attempt in range(tries):
        data = json.loads(fetch(API + "?" + urllib.parse.urlencode(params)))
        code = data.get("error", {}).get("code", "")
        if not code:
            return data
        busy = re.search(r"too-busy|ratelimited|maxlag", code)
        if busy and attempt + 1 == tries:
            raise Limited(f"Commons API 太忙（{code}，已問 {tries} 次）")
        if not busy:
            raise RuntimeError(f"Commons API：{code}")
        time.sleep(5 * 2 ** attempt)
    return {}


IMAGE_INFO = {"prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": str(THUMB_WIDTH),
              "iiextmetadatafilter": "Artist|LicenseShortName|LicenseUrl"}


def image_items(data):
    # Usable bitmap files of an API answer (best match first for searches), with author and license.
    found = []
    for page in sorted(data.get("query", {}).get("pages", []), key=lambda page: page.get("index", 0)):
        info = (page.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata", {})
        license_name = plain(meta.get("LicenseShortName", {}).get("value"))
        if info.get("mime") not in IMAGE_TYPES or not license_name:
            continue
        if min(info.get("width", 0), info.get("height", 0)) < MIN_SIDE:
            continue
        found.append({"file": page["title"].removeprefix("File:"), "page": info.get("descriptionurl", ""),
                      "thumb": info.get("thumburl") or info.get("url"), "license": license_name,
                      "license_url": plain(meta.get("LicenseUrl", {}).get("value"), 300),
                      "credit": plain(meta.get("Artist", {}).get("value")) or "Wikimedia Commons"})
    return found


def commons_search(query, limit=SEARCH_LIMIT, tries=None):
    return image_items(api(dict(IMAGE_INFO, generator="search", gsrnamespace="6", gsrlimit=str(limit),
                                gsrsearch=f"{search_terms(query)} filetype:bitmap"), tries or SEARCH_TRIES))


STOP_WORDS = {"taiwanese", "taiwan", "food", "foods", "dish", "dishes", "style", "with", "and", "the", "cuisine",
              "photos", "photo", "from", "street", "night", "market", "markets", "restaurant", "restaurants"}


# Words that name a whole family of food: a category called only "Fried", "Tofu" or "Chicken" is too broad.
GENERIC = {"fried", "grilled", "steamed", "braised", "boiled", "roasted", "roast", "sweet", "spicy", "soup", "noodle",
           "rice", "chicken", "pork", "beef", "duck", "fish", "seafood", "tofu", "cake", "dessert", "drink", "snack",
           "vegetable", "salad", "bread", "pastry", "dumpling", "congee", "porridge", "jelly", "milk", "juice", "egg"}


def name_tokens(text):
    words = re.findall(r"[a-z]+", text.casefold())
    return {word[:-1] if len(word) > 4 and word.endswith("s") else word for word in words
            if len(word) >= 4 and word not in STOP_WORDS}


def dish_categories(recipe, files):
    # Commons categories of the manifest photos that name the dish (e.g. "Category:Aiyu jelly"): their other files
    # are good candidates and need no search request.
    if not files:
        return []
    data = api({"titles": "|".join("File:" + file for file in files[:50]), "prop": "categories",
                "clshow": "!hidden", "cllimit": "max"})
    tokens = set().union(*(name_tokens(name) for name in [recipe.get("english", ""), *recipe.get("aliases", [])]))
    found = []
    for page in data.get("query", {}).get("pages", []):
        for category in page.get("categories", []):
            title = category["title"]
            name = title.removeprefix("Category:")
            words = name_tokens(name)
            inside = bool(words) and words <= tokens and not words <= GENERIC
            if recipe["title"] in name or inside or len(words & tokens) >= 2:
                found.append(title)
    return list(dict.fromkeys(found))[:3]


def category_files(category, limit=50):
    return image_items(api(dict(IMAGE_INFO, generator="categorymembers", gcmtitle=category, gcmtype="file",
                                gcmlimit=str(limit))))


def candidates(recipe, manifest, search=True, enough=12):
    # Manifest candidates first (chosen for this dish earlier), then the files in the dish's Commons categories,
    # then Commons search results for the English and Chinese names (only while there are fewer than `enough`).
    # Commons search is often "too busy": a failed search is skipped after one retry.
    found = [dict(item, thumb=thumb_url(item["file"])) for item in manifest.get(recipe["id"], {}).get("candidates", [])]
    try:
        for category in dish_categories(recipe, [item["file"] for item in found]):
            found += category_files(category)
            time.sleep(PAUSE)
    except Limited:
        raise
    except (urllib.error.URLError, OSError, ValueError, RuntimeError) as error:
        print(f"  讀取分類失敗：{error}", flush=True)
    if search:
        queries = [recipe.get("english", "").split("/")[0].strip(), recipe["title"]]
        for query in dict.fromkeys(query for query in queries if query):
            if len({item["file"] for item in found}) >= enough:
                break
            try:
                found += commons_search(query)
            except Limited:
                raise
            except (urllib.error.URLError, OSError, ValueError, RuntimeError) as error:
                print(f"  搜尋「{query}」失敗：{error}", flush=True)
            time.sleep(SEARCH_PAUSE)
    unique = {}
    for item in found:
        unique.setdefault(item["file"], item)
    return list(unique.values())


def download(item):
    raw = fetch(item["thumb"])
    with Image.open(io.BytesIO(raw)) as image:
        photo = ImageOps.exif_transpose(image).convert("RGB")
    if min(photo.size) < MIN_SIDE * 0.8:
        raise ValueError("照片太小")
    return photo


def photo_name(file_name):
    return hashlib.sha1(file_name.encode("utf-8")).hexdigest()[:12] + ".webp"


def save(photo, path):
    photo = photo.copy()
    photo.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    photo.save(path, "WEBP", quality=80, method=6)


def drop_excluded(recipe, excluded, web=WEB):
    # Delete the Wikimedia photos of a recipe that are in the exclusion list. Returns how many were removed.
    removed = 0
    for image, file_name, record in wikimedia_photos(recipe, web):
        if wikimedia_line(recipe["id"], file_name) not in excluded:
            continue
        (web / image).unlink(missing_ok=True)
        if record is None:
            recipe["photo_source"] = None
        else:
            recipe["photos"].remove(record)
        removed += 1
    if "photos" in recipe and not recipe["photos"]:
        del recipe["photos"]
    return removed


def used_files(recipes):
    files = set()
    for recipe in recipes:
        credit = recipe.get("photo_source") or {}
        if credit.get("url"):
            files.add(credit.get("file") or commons_file(credit["url"]))
        files.update(photo.get("file") for photo in recipe.get("photos", []) if photo.get("source_type") == "wikimedia")
    files.discard(None)
    files.discard("")
    return files


def has_dataset_photos(recipe):
    return any(photo.get("source_type") == "dataset" for photo in recipe.get("photos", []))


def fill_recipe(recipe, manifest, excluded, used, per_dish, scorer=None, search=True, web=WEB, out=sys.stdout):
    # Fetch photos until the recipe has per_dish Wikimedia photos. Returns the number of photos added.
    have = len(wikimedia_photos(recipe, web))
    need = per_dish - have
    if need <= 0:
        return 0
    wanted = need * 2 if scorer else need
    pool = [item for item in candidates(recipe, manifest, search, enough=wanted + 2 + have)
            if item["file"] not in used and wikimedia_line(recipe["id"], item["file"]) not in excluded]
    def attempt(item):
        try:
            return download(item)
        except Limited:
            raise
        except (urllib.error.URLError, OSError, ValueError, RuntimeError) as error:
            print(f"  {item['file']} 下載失敗：{error}", file=out, flush=True)
            return None

    # A few downloads at a time; candidates keep their order, so the result does not depend on timing.
    downloaded, position = [], 0
    with ThreadPoolExecutor(max_workers=WORKERS) as workers:
        while len(downloaded) < wanted and position < len(pool):
            batch = pool[position:position + wanted - len(downloaded)]
            position += len(batch)
            downloaded += [(item, photo) for item, photo in zip(batch, workers.map(attempt, batch)) if photo is not None]
            time.sleep(PAUSE)
    if scorer and downloaded:
        scores = scorer(recipe, [photo for _, photo in downloaded])
        downloaded = [pair for _, pair in sorted(zip(scores, downloaded), key=lambda entry: -entry[0])]
    added = 0
    for item, photo in downloaded[:need]:
        image = f"images/dishes/{recipe['id']}/{photo_name(item['file'])}"
        save(photo, web / image)
        recipe.setdefault("photos", []).append({
            "image": image, "source_type": "wikimedia", "dataset": None, "url": item["page"], "credit": item["credit"],
            "license": item["license"], "license_url": item["license_url"], "file": item["file"]})
        used.add(item["file"])
        added += 1
    return added


def clip_scorer(model, device=None):
    # Similarity of each photo with the dish name (the review page uses the same score).
    from encoders import make_encoder
    encoder = make_encoder(model, device)

    def score(recipe, photos):
        text = encoder.encode_texts([recipe["title"]])[0]
        return [float(value) for value in encoder.encode_images(photos) @ text]
    return score, encoder


def add_rejections(recipes, ids, exclude=EXCLUDE):
    # --reject: put the main Wikimedia photo of each dish in the exclusion list.
    lines = []
    for recipe in recipes:
        if recipe["id"] in ids:
            photos = wikimedia_photos(recipe)
            if photos:
                lines.append(wikimedia_line(recipe["id"], photos[0][1]))
    if lines:
        old = exclude.read_text(encoding="utf-8") if exclude.is_file() else ""
        exclude.write_text(old.rstrip("\n") + ("\n" if old.strip() else "") + "\n".join(lines) + "\n", encoding="utf-8")
    return lines


def main(argv=None):
    global SEARCH_TRIES, WAIT_WHEN_LIMITED
    parser = argparse.ArgumentParser(description="從 Wikimedia Commons 補料理照片")
    parser.add_argument("--per-dish", type=int, default=1, help="每道菜至少幾張 Wikimedia 照片（預設 1）")
    parser.add_argument("--clip", action="store_true", help="多下載一倍候選，用 CLIP 和菜名的相似度挑最好的")
    parser.add_argument("--model", default="chinese-clip", help="--clip 與審核頁用的模型（預設 chinese-clip）")
    parser.add_argument("--only", nargs="*", help="只處理這些食譜 id")
    parser.add_argument("--reject", nargs="*", default=[], help="主照片不對的食譜 id：排除後重新抓")
    parser.add_argument("--all", action="store_true", help="也處理已經有資料集照片的菜")
    parser.add_argument("--missing", action="store_true", help="只處理網站上沒有照片的菜，每道多抓 --per-dish 張（停用的照片不算）")
    parser.add_argument("--no-search", action="store_true", help="只用 data/photo_manifest.json 的候選")
    parser.add_argument("--no-review", action="store_true", help="不產生 docs/photo_review.html")
    parser.add_argument("--rebuild-index", action="store_true", help="完成後重建搜尋索引")
    parser.add_argument("--search-tries", type=int, default=SEARCH_TRIES,
                        help="Commons API 太忙時最多問幾次（預設 2），還是太忙就停下來")
    parser.add_argument("--wait-when-limited", action="store_true",
                        help="被限速時照伺服器要求的秒數等待後重試（預設直接停下來，保留已下載的照片）")
    parser.add_argument("--max-minutes", type=float, help="最多執行幾分鐘，時間到就停下（之後再執行會從還不夠的菜繼續）")
    parser.add_argument("--device", choices=("cpu", "cuda"))
    args = parser.parse_args(argv)
    SEARCH_TRIES = max(1, args.search_tries)
    WAIT_WHEN_LIMITED = args.wait_when_limited

    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    recipes = catalog["recipes"]
    manifest = json.loads((DATA / "photo_manifest.json").read_text(encoding="utf-8"))
    for line in add_rejections(recipes, set(args.reject)):
        print(f"已加入排除清單：{line}")
    excluded = read_exclusions()
    used = used_files(recipes)
    targets = [recipe for recipe in recipes if (args.all or not has_dataset_photos(recipe))
               and (not args.only or recipe["id"] in args.only)]
    if args.missing:
        shown = {recipe["id"] for recipe in load_catalog()["recipes"] if recipe.get("image")}
        targets = [recipe for recipe in recipes if recipe["id"] not in shown and (not args.only or recipe["id"] in args.only)]
    scorer, encoder = (None, None)
    if args.clip:
        try:
            scorer, encoder = clip_scorer(args.model, args.device)
        except ModuleNotFoundError as error:
            parser.exit(1, f"--clip 需要模型套件（{error.name}），請先執行 py -m pip install -r requirements.txt\n")
    print(f"要處理的料理：{len(targets)} 道（每道至少 {args.per_dish} 張 Wikimedia 照片）", flush=True)
    removed = added = 0
    deadline = time.monotonic() + args.max_minutes * 60 if args.max_minutes else None
    for number, recipe in enumerate(targets, start=1):
        if deadline and time.monotonic() > deadline:
            print(f"已達 {args.max_minutes:g} 分鐘，先停在第 {number}/{len(targets)} 道；再執行一次會繼續補還不夠的菜。", flush=True)
            break
        removed += drop_excluded(recipe, excluded)
        try:
            per_dish = args.per_dish + (len(wikimedia_photos(recipe)) if args.missing else 0)
            count = fill_recipe(recipe, manifest, excluded, used, per_dish, scorer, not args.no_search)
        except Limited as error:
            write_catalog_json(CATALOG, catalog)
            print(f"{error}：先停在第 {number}/{len(targets)} 道（{recipe['title']}），已下載的照片都保留；"
                  "稍後再執行一次會繼續補還不夠的菜。", flush=True)
            break
        added += count
        have = len(wikimedia_photos(recipe))
        print(f"[{number}/{len(targets)}] {recipe['title']}：新增 {count} 張，共 {have} 張", flush=True)
        write_catalog_json(CATALOG, catalog)
    write_catalog_json(CATALOG, catalog)
    short = [recipe for recipe in targets if len(wikimedia_photos(recipe)) < args.per_dish]
    print(f"完成：新增 {added} 張、刪除排除的 {removed} 張。不足 {args.per_dish} 張的料理 {len(short)} 道"
          + ("：" + "、".join(f"{recipe['title']} {len(wikimedia_photos(recipe))}" for recipe in short) if short else "。"))
    if not args.no_review:
        try:
            from tools.photo_review import build
            if encoder is None:
                from encoders import make_encoder
                encoder = make_encoder(args.model, args.device)
            items = build(encoder)
            print(f"審核頁：docs/photo_review.html（{len(items)} 張，標紅 {sum(1 for item in items if item.get('red'))} 張）")
        except ModuleNotFoundError as error:
            print(f"沒有產生審核頁（缺少 {error.name}）；裝好模型套件後執行 py tools/photo_review.py")
    if args.rebuild_index:
        from tools.import_dataset import rebuild_index
        return rebuild_index()
    return 0


if __name__ == "__main__":
    sys.exit(main())
