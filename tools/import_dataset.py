# Map the classes of the downloaded photo datasets onto our recipes, then import the photos.
#
#   py tools/import_dataset.py map           # write data/dataset_mapping.csv and data/recipe_ids.csv
#   py tools/import_dataset.py map --reset   # guess every row again (overwrites the rows you edited)
#   py tools/import_dataset.py apply         # import the photos as dataset_mapping.csv says (see run_apply)
#   py tools/import_dataset.py apply --index-per-dish 10 --eval-per-dish 5 --unknown-per-class 3 --seed 2026
#   py tools/import_dataset.py apply --rebuild-index                         # also rebuild the search index
#   py tools/import_dataset.py extra         # only add the photos of data/photo_extra.txt that are not imported yet
#
# Photos listed in data/photo_exclude.txt (written by the review page, py tools/photo_review.py) are left out of the
# index and the test set, and replaced by other photos of the same dish.
#
# data/photo_extra.txt lists more photos for the index, one per line as in data/photo_exclude.txt. Every one of them
# was looked at and shows the dish. They are added to the photos apply picks and never replace a test photo. A line may
# end with " = <recipe_id>"; the photos of UEC-Food256 need it, because that dataset has no rows in dataset_mapping.csv.
#
# data/eval_labels.txt lists the test photos whose label in the dataset is wrong, in the same format: with " = <recipe_id>"
# the photo becomes a test photo of that dish, without it the photo is not used. Both apply and extra follow the list.
#
# Run py tools/download_datasets.py first: the classes and photo counts are read from data/external/raw/.
# dataset_mapping.csv has one row per dataset class:
#   dataset, dataset_class, image_count  where the photos come from
#   recipe_id, recipe_title              our recipe (recipe_title is filled in from recipe_id for checking)
#   role                                 dish     photos of one of our recipes
#                                        unknown  food we do not have (used to test 「無法確定」)
#                                        skip     not a dish or not suitable (places, mixed scenes)
#   note                                 why the row was guessed this way
# The guess only fills recipe_id and role when a name matches exactly; uncertain rows stay blank so they
# can be checked in Excel. No recipe is ever added. Re-running map keeps the rows already in the CSV
# (only image_count and recipe_title are refreshed) and adds rows for new classes.

import argparse
import csv
import datetime
import json
import hashlib
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from catalog import write_catalog_json  # noqa: E402
from tools.download_datasets import (RAW, SOURCES, class_counts, class_folder, image_files,  # noqa: E402
                                     read_photo_list)

DATA = ROOT / "data"
CATALOG = DATA / "catalog.json"
MAPPING = DATA / "dataset_mapping.csv"
RECIPE_IDS = DATA / "recipe_ids.csv"
COLUMNS = ["dataset", "dataset_class", "image_count", "recipe_id", "recipe_title", "role", "note"]
ROLES = ("dish", "unknown", "skip")
MAX_CANDIDATES = 4

# apply: where the imported photos go.
EXTERNAL = DATA / "external"           # index photos: data/external/<dataset>/<recipe_id>/<file>.webp
EVAL = ROOT / "eval_photos"            # test photos: eval_photos/<recipe_id>/ and eval_photos/_unknown/
WEB = ROOT / "web"                     # existing Wikimedia (and own) photos, compared when removing duplicates
REPORT = ROOT / "docs" / "import_report.md"
EXCLUDE = DATA / "photo_exclude.txt"   # one photo per line: dataset/<dataset>/<class>/<file> or wikimedia/<recipe>/<file>
EXTRA = DATA / "photo_extra.txt"       # more index photos (looked at one by one), same format as EXCLUDE
EVAL_LABELS = DATA / "eval_labels.txt" # test photos with a wrong label: the right recipe, or nothing to leave them out
UNKNOWN_FOLDER = "_unknown"
OWN_PREFIX = "own_"                    # own test photos in eval_photos/ are never touched
IMPORTED = "imported.json"             # list of the files apply wrote, so the next run removes them first
DATE_LINE = r"產生日期：\d{4}-\d{2}-\d{2}"
HASH_CACHE = "hash_cache.json"         # perceptual hashes of the raw photos, keyed by path, size and time
SEED = 2026
MAX_SIDE = 720
WEBP_QUALITY = 80
BAR_LEVEL = 28                         # a row or column with no pixel brighter than this belongs to a black bar
# Two photos whose 64-bit perceptual hashes differ in at most this many bits are the same photo
# (a resized, re-compressed or lightly edited copy).
DUPLICATE_BITS = 6
# A dish with fewer photos than index + test: from SHORT_MIN_TOTAL photos on, SHORT_INDEX go to the index and
# the rest to the test set; below that every photo goes to the index.
SHORT_MIN_TOTAL = 6
SHORT_INDEX = 5

# Chinese names of the Food-101 classes: shown in the note so the CSV can be checked in Chinese, and
# compared with our Chinese dish names. An exact match of this name counts like an exact dish name.
FOOD101_ZH = {
    "apple_pie": "蘋果派", "baby_back_ribs": "烤豬肋排", "baklava": "果仁蜜餅", "beef_carpaccio": "生牛肉薄片",
    "beef_tartare": "韃靼牛肉", "beet_salad": "甜菜沙拉", "beignets": "法式甜甜圈", "bibimbap": "韓式拌飯",
    "bread_pudding": "麵包布丁", "breakfast_burrito": "早餐墨西哥捲餅", "bruschetta": "義式烤麵包片",
    "caesar_salad": "凱薩沙拉", "cannoli": "西西里奶酪捲", "caprese_salad": "卡布里沙拉", "carrot_cake": "胡蘿蔔蛋糕",
    "ceviche": "檸汁醃生魚", "cheesecake": "起司蛋糕", "cheese_plate": "起司拼盤", "chicken_curry": "咖哩雞",
    "chicken_quesadilla": "雞肉起司薄餅", "chicken_wings": "烤雞翅", "chocolate_cake": "巧克力蛋糕",
    "chocolate_mousse": "巧克力慕斯", "churros": "吉拿棒", "clam_chowder": "蛤蜊巧達濃湯", "club_sandwich": "總匯三明治",
    "crab_cakes": "蟹肉餅", "creme_brulee": "烤布蕾", "croque_madame": "法式火腿起司吐司", "cup_cakes": "杯子蛋糕",
    "deviled_eggs": "魔鬼蛋", "donuts": "甜甜圈", "dumplings": "水餃", "edamame": "毛豆", "eggs_benedict": "班尼迪克蛋",
    "escargots": "法式田螺", "falafel": "鷹嘴豆泥球", "filet_mignon": "菲力牛排", "fish_and_chips": "炸魚薯條",
    "foie_gras": "鵝肝", "french_fries": "薯條", "french_onion_soup": "法式洋蔥湯", "french_toast": "法式吐司",
    "fried_calamari": "炸魷魚圈", "fried_rice": "炒飯", "frozen_yogurt": "優格冰淇淋", "garlic_bread": "蒜香麵包",
    "gnocchi": "義式麵疙瘩", "greek_salad": "希臘沙拉", "grilled_cheese_sandwich": "烤起司三明治",
    "grilled_salmon": "烤鮭魚", "guacamole": "酪梨醬", "gyoza": "日式煎餃", "hamburger": "漢堡",
    "hot_and_sour_soup": "酸辣湯", "hot_dog": "熱狗堡", "huevos_rancheros": "墨西哥牧場蛋", "hummus": "鷹嘴豆泥",
    "ice_cream": "冰淇淋", "lasagna": "千層麵", "lobster_bisque": "龍蝦濃湯", "lobster_roll_sandwich": "龍蝦堡",
    "macaroni_and_cheese": "起司通心粉", "macarons": "馬卡龍", "miso_soup": "味噌湯", "mussels": "淡菜",
    "nachos": "墨西哥玉米片", "omelette": "歐姆蛋", "onion_rings": "洋蔥圈", "oysters": "生蠔", "pad_thai": "泰式炒河粉",
    "paella": "西班牙海鮮燉飯", "pancakes": "美式鬆餅", "panna_cotta": "義式奶酪", "peking_duck": "北京烤鴨",
    "pho": "越南河粉", "pizza": "披薩", "pork_chop": "豬排", "poutine": "肉汁起司薯條", "prime_rib": "肋眼牛排",
    "pulled_pork_sandwich": "手撕豬肉堡", "ramen": "拉麵", "ravioli": "義大利方餃", "red_velvet_cake": "紅絲絨蛋糕",
    "risotto": "義式燉飯", "samosa": "印度咖哩角", "sashimi": "生魚片", "scallops": "干貝", "seaweed_salad": "海藻沙拉",
    "shrimp_and_grits": "鮮蝦玉米粥", "spaghetti_bolognese": "波隆那肉醬麵", "spaghetti_carbonara": "培根蛋黃麵",
    "spring_rolls": "春捲", "steak": "牛排", "strawberry_shortcake": "草莓蛋糕", "sushi": "壽司", "tacos": "墨西哥夾餅",
    "takoyaki": "章魚燒", "tiramisu": "提拉米蘇", "tuna_tartare": "鮪魚韃靼", "waffles": "鬆餅",
}
# Our dishes that look close to a Food-101 class: they are only offered as candidates (never filled in).
FOOD101_RELATED = {
    "gyoza": ("鍋貼", "水餃"),
    "chicken_curry": ("咖哩飯",),
    "pork_chop": ("炸排骨",),
    "peking_duck": ("烤鴨",),
}
# Words that make a class a place or a scene rather than one dish.
PLACE_WORDS = ("夜市", "市場", "老街", "商圈", "餐廳", "小吃店", "攤位", "market", "restaurant", "street")
EN_STOPWORDS = {"taiwanese", "taiwan", "tainan", "style", "with", "and", "the", "of", "in", "a"}
ZH_VARIANTS = str.maketrans({"臺": "台", "麪": "麵", "麫": "麵"})


# ---------- names ----------

def zh_key(text):
    text = unicodedata.normalize("NFKC", text).casefold().translate(ZH_VARIANTS)
    return re.sub(r"[\s\W_]+", "", text)


def singular(word):
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 4 and word.endswith("es") and word[:-2].endswith(("ch", "sh", "x")):
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word


def en_tokens(text):
    words = re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFKC", text).casefold()).split()
    return frozenset(singular(word) for word in words if word not in EN_STOPWORDS)


def is_chinese(text):
    return any(unicodedata.east_asian_width(char) in ("W", "F") for char in text)


def recipe_names(recipe):
    # (Chinese names, English names) of a recipe: title, English name (split at "/") and aliases.
    zh = [recipe["title"]] + [alias for alias in recipe.get("aliases", []) if is_chinese(alias)]
    en = [part for part in recipe.get("english", "").split("/") if part.strip()]
    en += [alias for alias in recipe.get("aliases", []) if not is_chinese(alias)]
    return zh, en


def one_char_apart(a, b):
    return len(a) == len(b) >= 2 and sum(x != y for x, y in zip(a, b)) == 1


# ---------- guessing ----------

def guess(dataset, class_name, recipes):
    # Guess (recipe_id, role, note) for one dataset class. recipe_id and role stay "" when not certain.
    label = class_name.replace("_", " ")
    zh_label = FOOD101_ZH.get(class_name) if dataset == "food101" else None
    prefix = f"Food-101「{class_name}」＝{zh_label}。" if zh_label else ""
    if any(word in class_name.casefold() for word in PLACE_WORDS):
        return "", "skip", prefix + "名稱看起來是地點或場景，不是單一道菜。"

    zh_queries = [text for text in (class_name if is_chinese(class_name) else None, zh_label) if text]
    zh_keys = [zh_key(text) for text in zh_queries]
    en_key = en_tokens(label) if not is_chinese(class_name) else frozenset()
    related = [zh_key(text) for text in FOOD101_RELATED.get(class_name, ())] if dataset == "food101" else []

    exact, candidates = {}, {}

    def add(store, recipe, reason):
        store.setdefault(recipe["id"], (recipe, []))[1].append(reason)

    for recipe in recipes:
        zh_names, en_names = recipe_names(recipe)
        for name in zh_names:
            key = zh_key(name)
            if not key:
                continue
            for query, query_key in zip(zh_queries, zh_keys):
                via = "中文對照" if query == zh_label else "菜名"
                kind = "菜名" if name == recipe["title"] else "別名"
                if query_key == key:
                    add(exact, recipe, f"{via}「{query}」和{kind}「{name}」相同")
                elif len(key) >= 2 and (key in query_key or query_key in key):
                    add(candidates, recipe, f"「{query}」和{kind}「{name}」互相包含")
                elif query != zh_label and one_char_apart(key, query_key):
                    # Only for the dataset's own Chinese names: our Food-101 translations are worded by us.
                    add(candidates, recipe, f"「{query}」和{kind}「{name}」只差一個字")
            if key in related:
                add(candidates, recipe, f"外觀相近的「{name}」")
        for name in en_names:
            tokens = en_tokens(name)
            if not tokens or not en_key:
                continue
            if tokens == en_key:
                add(exact, recipe, f"英文「{label}」和「{name.strip()}」相同")
            elif en_key < tokens or (len(tokens) >= 2 and tokens < en_key):
                add(candidates, recipe, f"英文「{label}」和「{name.strip()}」互相包含")
        if en_key and en_tokens(recipe["id"]) == en_key:
            add(candidates, recipe, f"和食譜 id「{recipe['id']}」相同")
        terms = {zh_key(term): term for term in recipe.get("search_terms", [])}
        for query, query_key in zip(zh_queries, zh_keys):
            if query != zh_label and query_key in terms and len(query_key) >= 2:
                add(candidates, recipe, f"描述詞「{terms[query_key]}」")

    def describe(store):
        items = list(store.values())[:MAX_CANDIDATES]
        text = "、".join(f"{recipe['title']} {recipe['id']}（{'；'.join(dict.fromkeys(reasons))}）"
                         for recipe, reasons in items)
        more = len(store) - len(items)
        return text + (f" 等 {len(store)} 道" if more > 0 else "")

    if len(exact) == 1:
        recipe, reasons = next(iter(exact.values()))
        others = {key: value for key, value in candidates.items() if key != recipe["id"]}
        note = prefix + "；".join(dict.fromkeys(reasons)) + "。"
        if others:
            note += "另有相近：" + describe(others) + "。"
        return recipe["id"], "dish", note
    if exact:
        return "", "", prefix + "不確定：同名的食譜不只一道：" + describe(exact) + "。請填其中一個 recipe_id，role 填 dish。"
    if candidates:
        return "", "", (prefix + "不確定，可能是：" + describe(candidates)
                        + "。是同一道菜就填 recipe_id 和 role=dish；資料庫沒有這道菜就填 role=unknown。")
    role = SOURCES[dataset]["unmatched_role"]
    if role == "unknown":
        return "", "unknown", prefix + "資料庫沒有相同或相近的菜名，判定為資料庫沒有的食物。"
    return "", "", (prefix + "資料庫沒有相同或相近的菜名。資料庫確定沒有這道菜就填 role=unknown；"
                    "其實是某道菜的別稱就填 recipe_id 和 role=dish。")


# ---------- CSV ----------

def load_recipes(path=CATALOG):
    return json.loads(path.read_text(encoding="utf-8"))["recipes"]


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def write_csv(path, rows, columns):
    # UTF-8 with BOM so Excel opens the Chinese text correctly.
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def build_mapping(recipes, counts, existing=None):
    # counts: {dataset: {class: photo count}}. existing: rows already in the CSV, kept as they are except for
    # image_count and recipe_title. Returns (rows, number of new rows).
    titles = {recipe["id"]: recipe["title"] for recipe in recipes}
    kept = {(row["dataset"], row["dataset_class"]): dict(row) for row in existing or []}
    rows, added = [], 0
    for dataset in SOURCES:
        for class_name, count in counts.get(dataset, {}).items():
            row = kept.pop((dataset, class_name), None)
            if row is None:
                recipe_id, role, note = guess(dataset, class_name, recipes)
                row = {"dataset": dataset, "dataset_class": class_name, "recipe_id": recipe_id, "role": role, "note": note}
                added += 1
            row["image_count"] = count
            rows.append(row)
    for row in kept.values():
        # Classes that are no longer on disk keep their row so no edit is lost.
        row["image_count"] = 0
        rows.append(row)
    for row in rows:
        row["recipe_id"] = (row.get("recipe_id") or "").strip()
        row["role"] = (row.get("role") or "").strip()
        row["recipe_title"] = titles.get(row["recipe_id"], "")
    return rows, added


def problems(rows, recipe_ids):
    # Rows that tools/import_dataset.py apply could not use: (row number in Excel, message).
    found = []
    for number, row in enumerate(rows, start=2):
        role, recipe_id = row["role"], row["recipe_id"]
        if not role:
            found.append((number, "role 還沒填"))
        elif role not in ROLES:
            found.append((number, f"role「{role}」不是 dish、unknown、skip"))
        elif role == "dish" and recipe_id not in recipe_ids:
            found.append((number, f"recipe_id「{recipe_id}」不在 data/recipe_ids.csv" if recipe_id else "role=dish 但 recipe_id 是空的"))
    return found


def run_map(reset=False, raw=RAW, mapping=MAPPING, recipe_ids_path=RECIPE_IDS, catalog=CATALOG, out=sys.stdout):
    recipes = load_recipes(catalog)
    counts = {dataset: class_counts(dataset, raw) for dataset in SOURCES if not SOURCES[dataset].get("picked")}
    missing = [dataset for dataset, value in counts.items() if not value]
    for dataset in missing:
        print(f"{dataset} 還沒下載（data/external/raw/ 沒有照片），先執行 py tools/download_datasets.py --only {dataset}", file=out)
    if not any(counts.values()):
        return None
    existing = read_csv(mapping) if mapping.is_file() and not reset else []
    rows, added = build_mapping(recipes, counts, existing)
    write_csv(mapping, rows, COLUMNS)
    write_csv(recipe_ids_path, [{"recipe_id": recipe["id"], "title": recipe["title"]} for recipe in recipes],
              ["recipe_id", "title"])
    print(f"已寫入 {mapping}（{len(rows)} 列，新猜測 {added} 列）與 {recipe_ids_path}", file=out)
    for dataset in SOURCES:
        own = [row for row in rows if row["dataset"] == dataset]
        if own:
            roles = {role: sum(1 for row in own if row["role"] == role) for role in (*ROLES, "")}
            print(f"  {dataset}：dish {roles['dish']}、unknown {roles['unknown']}、skip {roles['skip']}、待確認 {roles['']}", file=out)
    todo = problems(rows, {recipe["id"] for recipe in recipes})
    if todo:
        print(f"需要確認的列（Excel 列號）：{len(todo)} 列", file=out)
        for number, message in todo:
            row = rows[number - 2]
            print(f"  第 {number} 列 {row['dataset']}／{row['dataset_class']}：{message}。{row['note']}", file=out)
    return rows


# ---------- apply: perceptual hashes and duplicates ----------

BIT_COUNT = np.array([bin(value).count("1") for value in range(256)], dtype=np.uint8)
READ_ERRORS = (OSError, UnidentifiedImageError, Image.DecompressionBombError, ValueError, SyntaxError)


def phash(path):
    # 64-bit perceptual hash of a photo (imagehash.phash) as an int.
    import imagehash
    with Image.open(path) as image:
        image.draft("RGB", (128, 128))
        return int(str(imagehash.phash(ImageOps.exif_transpose(image).convert("RGB"))), 16)


def hash_photos(paths, hasher, cache_path=None, out=None):
    # {path: hash, or None when the file is not a readable image}. With cache_path, hashes of files whose
    # size and modification time did not change are read from there instead of being computed again.
    cache = {}
    if cache_path is not None and cache_path.is_file():
        try:
            cache = json.loads(cache_path.read_text(encoding="utf-8"))
        except ValueError:
            cache = {}
    result, changed = {}, False
    for number, path in enumerate(paths, start=1):
        stat = path.stat()
        entry = cache.get(str(path))
        if entry and entry[:2] == [stat.st_size, stat.st_mtime_ns]:
            result[path] = None if entry[2] is None else int(entry[2], 16)
            continue
        try:
            value = hasher(path)
        except READ_ERRORS:
            value = None
        result[path] = value
        cache[str(path)] = [stat.st_size, stat.st_mtime_ns, None if value is None else format(value, "016x")]
        changed = True
        if out is not None and number % 1000 == 0:
            print(f"  已計算 {number}/{len(paths)} 張照片的雜湊", file=out, flush=True)
    if cache_path is not None and changed:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(cache), encoding="utf-8")
    return result


def duplicate_groups(hashes, bits=DUPLICATE_BITS, block=512):
    # Group id (the smallest member position) of every 64-bit hash: hashes at most `bits` bits apart, directly
    # or through a chain of near copies, share a group.
    values = np.array(hashes, dtype=np.uint64)
    parent = list(range(len(values)))

    def find(item):
        while parent[item] != item:
            parent[item] = parent[parent[item]]
            item = parent[item]
        return item

    for start in range(0, len(values), block):
        chunk = values[start:start + block]
        xor = np.ascontiguousarray(chunk[:, None] ^ values[None, :])
        distance = BIT_COUNT[xor.view(np.uint8)].reshape(len(chunk), len(values), 8).sum(axis=2)
        for row, column in zip(*np.nonzero(distance <= bits)):
            first, second = find(start + int(row)), find(int(column))
            if first != second:
                parent[max(first, second)] = min(first, second)
    return [find(item) for item in range(len(values))]


def label_of(record):
    return record["recipe_id"] if record["role"] == "dish" else UNKNOWN_FOLDER


def remove_duplicates(records, existing_hashes, bits=DUPLICATE_BITS):
    # records carry "hash" (None when the file could not be read); existing_hashes are the photos already in
    # web/. Returns (kept records in their original order, [(record, reason), ...] for the dropped ones).
    # A group of copies is dropped as a whole when one copy is an existing photo or when the copies belong to
    # different recipes (the label is then unreliable); otherwise its first copy is kept.
    dropped = [(record, "無法讀取") for record in records if record["hash"] is None]
    readable = [record for record in records if record["hash"] is not None]
    existing_hashes = list(existing_hashes)
    groups = duplicate_groups(existing_hashes + [record["hash"] for record in readable], bits)
    existing_groups = set(groups[:len(existing_hashes)])
    members = {}
    for position, record in enumerate(readable):
        members.setdefault(groups[len(existing_hashes) + position], []).append(record)
    kept = []
    for group, items in members.items():
        if group in existing_groups:
            dropped += [(item, "和現有的照片重複") for item in items]
        elif len({label_of(item) for item in items}) > 1:
            dropped += [(item, "同一張照片出現在不同的類別") for item in items]
        else:
            kept.append(items[0])
            dropped += [(item, "重複的照片") for item in items[1:]]
    order = {id(record): position for position, record in enumerate(records)}
    kept.sort(key=lambda record: order[id(record)])
    return kept, dropped


# ---------- apply: choosing the photos ----------

def collect(rows, raw):
    # One record per photo of the dish and unknown rows, ordered by dataset, CSV row and file name.
    records = []
    for dataset in SOURCES:
        for row in rows:
            if row["dataset"] != dataset or row["role"] not in ("dish", "unknown"):
                continue
            folder = class_folder(dataset, raw) / row["dataset_class"]
            if not folder.is_dir():
                continue
            for path in image_files(folder):
                records.append({"dataset": dataset, "dataset_class": row["dataset_class"], "role": row["role"],
                                "recipe_id": row["recipe_id"] if row["role"] == "dish" else "", "path": path})
    return records


def collect_picked(extra, raw, recipe_ids):
    # Records of the photos in data/photo_extra.txt that name their recipe. Returns (records, photos not on disk).
    records, missing = [], []
    for photo, recipe_id in read_photo_list(extra).items():
        parts = photo.split("/")
        if recipe_id not in recipe_ids or len(parts) != 4 or parts[1] not in SOURCES:
            continue
        path = class_folder(parts[1], raw) / parts[2] / parts[3]
        if path.is_file():
            records.append({"dataset": parts[1], "dataset_class": parts[2], "role": "dish", "recipe_id": recipe_id, "path": path})
        else:
            missing.append(photo)
    return records, missing


def exclusion_key(record):
    # How a dataset photo is written in data/photo_exclude.txt.
    return f"dataset/{record['dataset']}/{record['dataset_class']}/{Path(record['path']).name}"


def read_exclusions(path=EXCLUDE):
    # The photos listed in data/photo_exclude.txt or data/photo_extra.txt.
    return set(read_photo_list(path))


def stable_order(items, seed):
    # Every photo gets a fixed random key from the seed and its own name, so excluding or removing one photo never
    # changes the order of the others.
    return sorted(items, key=lambda record: hashlib.sha256(f"{seed}:{exclusion_key(record)}".encode("utf-8")).hexdigest())


def interleave(lists):
    # Take one photo from every source in turn, so each source shows up in the index and in the test set.
    merged, position = [], 0
    while any(position < len(items) for items in lists):
        merged += [items[position] for items in lists if position < len(items)]
        position += 1
    return merged


def split_counts(total, index_per_dish, eval_per_dish):
    # (index photos, test photos, short) for a dish with `total` usable photos.
    if total >= index_per_dish + eval_per_dish:
        return index_per_dish, eval_per_dish, False
    if total >= SHORT_MIN_TOTAL:
        index = min(SHORT_INDEX, index_per_dish)
        return index, total - index, True
    return total, 0, True


def plan_import(records, index_per_dish, eval_per_dish, unknown_per_class, seed=SEED, excluded=frozenset(), extra=frozenset()):
    # Returns (dishes, unknown):
    #   dishes   {recipe_id: {"index": [...], "eval": [...], "short": bool, "total": int, "excluded": int}}
    #   unknown  {(dataset, class): {"eval": [...], "total": int, "excluded": int}}
    # total counts the usable photos (not excluded); excluded counts the photos left out by data/photo_exclude.txt.
    def usable(record):
        return exclusion_key(record) not in excluded

    by_class = {}
    for record in records:
        by_class.setdefault((record["dataset"], record["dataset_class"]), []).append(record)
    per_recipe, unknown = {}, {}
    for (dataset, name), items in by_class.items():
        items = stable_order(items, seed)
        if items[0]["role"] == "unknown":
            kept = [record for record in items if usable(record)]
            unknown[(dataset, name)] = {"eval": kept[:unknown_per_class], "total": len(kept),
                                        "excluded": len(items) - len(kept)}
        else:
            per_recipe.setdefault(items[0]["recipe_id"], []).append(items)
    dishes = {}
    for recipe_id, lists in per_recipe.items():
        merged = interleave(lists)
        kept = [record for record in merged if usable(record)]
        index, test, short = split_counts(len(kept), index_per_dish, eval_per_dish)
        if short:
            chosen_index, chosen_eval = kept[:index], kept[index:index + test]
        else:
            # Fixed slots: the first photos of the full order fill the index, the next ones the test set. An
            # excluded photo is replaced by the next unused photo, so the other set does not change.
            chosen_index = [record for record in merged[:index_per_dish] if usable(record)]
            chosen_eval = [record for record in merged[index_per_dish:index_per_dish + eval_per_dish] if usable(record)]
            reserve = [record for record in merged[index_per_dish + eval_per_dish:] if usable(record)]
            while len(chosen_index) < index_per_dish and reserve:
                chosen_index.append(reserve.pop(0))
            while len(chosen_eval) < eval_per_dish and reserve:
                chosen_eval.append(reserve.pop(0))
        chosen = {exclusion_key(record) for record in chosen_index + chosen_eval}
        chosen_index += [record for record in kept if exclusion_key(record) in extra - chosen]
        dishes[recipe_id] = {"index": chosen_index, "eval": chosen_eval, "short": short, "total": len(kept),
                             "excluded": len(merged) - len(kept)}
    return dishes, unknown


def correct_tests(dishes, labels):
    # Move the test photos of plan_import that data/eval_labels.txt names to their right dish, or drop them.
    moved = []
    for plan in dishes.values():
        moved += [record for record in plan["eval"] if exclusion_key(record) in labels]
        plan["eval"] = [record for record in plan["eval"] if exclusion_key(record) not in labels]
    for record in moved:
        recipe_id = labels[exclusion_key(record)]
        if recipe_id:
            plan = dishes.setdefault(recipe_id, {"index": [], "eval": [], "short": False, "total": 0, "excluded": 0})
            plan["eval"].append(dict(record, recipe_id=recipe_id))


def correct_test_files(written, eval_dir, labels):
    # The same for test photos an earlier apply already wrote. Returns (photos moved, photos deleted).
    moved = deleted = 0
    for relative in list(written["eval"]):
        line = written["sources"].get("eval/" + relative)
        if line not in labels or relative.split("/")[0] == labels[line]:
            continue
        source = eval_dir / relative
        written["eval"].remove(relative)
        del written["sources"]["eval/" + relative]
        if labels[line]:
            target = f"{labels[line]}/{source.name}"
            if source.is_file():
                (eval_dir / target).parent.mkdir(parents=True, exist_ok=True)
                source.replace(eval_dir / target)
            written["eval"].append(target)
            written["sources"]["eval/" + target] = line
            moved += 1
        else:
            source.unlink(missing_ok=True)
            deleted += 1
        if source.parent.is_dir() and not any(source.parent.iterdir()):
            source.parent.rmdir()
    return moved, deleted


# ---------- apply: writing the photos ----------

def output_name(record):
    stem = Path(record["path"]).stem
    name = stem if stem.startswith(record["dataset_class"]) else f"{record['dataset_class']}-{stem}"
    return re.sub(r'[\\/:*?"<>|\s]+', "_", name) + ".webp"


def cut_bars(photo):
    # Cut the black bars around a padded photo (and two more pixels, because JPEG blurs the edge of a bar).
    bright = np.asarray(photo.convert("L")) > BAR_LEVEL
    rows, columns = np.nonzero(bright.any(axis=1))[0], np.nonzero(bright.any(axis=0))[0]
    if not len(rows):
        return photo
    left, top, right, bottom = int(columns[0]), int(rows[0]), int(columns[-1]) + 1, int(rows[-1]) + 1
    return photo.crop((left + 2 * (left > 0), top + 2 * (top > 0),
                       right - 2 * (right < photo.width), bottom - 2 * (bottom < photo.height)))


def save_webp(source, target, bars=False):
    # Photo as WebP with the longest side at most MAX_SIDE pixels (never enlarged). bars: cut black bars first.
    with Image.open(source) as image:
        photo = ImageOps.exif_transpose(image).convert("RGB")
    if bars:
        photo = cut_bars(photo)
    photo.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    target.parent.mkdir(parents=True, exist_ok=True)
    photo.save(target, "WEBP", quality=WEBP_QUALITY, method=6)


def inside(path, root):
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def remove_previous(external, eval_dir, raw):
    # Delete the files the previous apply wrote (listed in external/imported.json) and the folders that are
    # empty afterwards. Raw downloads and own test photos (own_*) are never deleted.
    manifest = external / IMPORTED
    if not manifest.is_file():
        return 0
    listed = json.loads(manifest.read_text(encoding="utf-8"))
    removed, folders = 0, set()
    for root, key in ((external, "index"), (eval_dir, "eval")):
        for relative in listed.get(key, []):
            path = root / relative
            if (not inside(path, root) or inside(path, raw) or path.name.startswith(OWN_PREFIX)
                    or not path.is_file()):
                continue
            path.unlink()
            removed += 1
            folders.add((root, path.parent))
    for root, folder in sorted(folders, key=lambda item: len(item[1].parts), reverse=True):
        while folder != root and inside(folder, root) and folder.is_dir() and not any(folder.iterdir()):
            folder.rmdir()
            folder = folder.parent
    manifest.unlink()
    return removed


def dataset_photo(record, image):
    source = SOURCES[record["dataset"]]
    return {"image": image, "source_type": "dataset", "dataset": record["dataset"],
            "dataset_class": record["dataset_class"], "license": source["license"], "url": source["url"]}


def update_catalog(catalog_path, photos):
    # photos: {recipe_id: [dataset photo records]}. Replaces the dataset records of every recipe, keeps the other
    # photo records, and marks the existing Wikimedia credits with source_type. Keeps the file's line endings and the
    # order of the photos that were already listed, so an import that finds the same photos leaves the file unchanged.
    text = catalog_path.read_bytes().decode("utf-8")
    catalog = json.loads(text)
    for recipe in catalog["recipes"]:
        credit = recipe.get("photo_source")
        if credit:
            credit.setdefault("source_type", "wikimedia")
            credit.setdefault("dataset", None)
        records = [photo for photo in recipe.get("photos", []) if photo.get("source_type") != "dataset"]
        records += photos.get(recipe["id"], [])
        order = {photo["image"]: number for number, photo in enumerate(recipe.get("photos", []))}
        records.sort(key=lambda photo: order.get(photo["image"], len(order)))
        if records:
            recipe["photos"] = records
        else:
            recipe.pop("photos", None)
    write_catalog_json(catalog_path, catalog)


def existing_photos(web):
    return sorted(path for path in web.rglob("*")
                  if path.is_file() and path.suffix.lower() in (".webp", ".jpg", ".jpeg", ".png"))


def has_existing_photo(recipe, web):
    if recipe.get("image") and (web / recipe["image"]).is_file():
        return True
    return any(photo.get("source_type") != "dataset" and (web / photo["image"]).is_file()
               for photo in recipe.get("photos", []))


# ---------- apply: report ----------

def report_markdown(recipes, dishes, unknown, dropped, settings, web):
    datasets = list(SOURCES)
    titles = {recipe["id"]: recipe["title"] for recipe in recipes}
    index_total = sum(len(plan["index"]) for plan in dishes.values())
    eval_total = sum(len(plan["eval"]) for plan in dishes.values())
    unknown_total = sum(len(plan["eval"]) for plan in unknown.values())
    reasons = {}
    for _, reason in dropped:
        reasons[reason] = reasons.get(reason, 0) + 1
    read = settings["photos_read"]
    lines = [
        "# 資料集照片匯入報告", "",
        f"產生日期：{settings['date']}。指令：`{settings['command']}`（隨機種子 {settings['seed']}）。", "",
        "## 摘要", "",
        "- 讀取：" + "、".join(f"{dataset} {read.get(dataset, 0):,} 張" for dataset in datasets)
        + "（只算 dataset_mapping.csv 裡 role 是 dish 或 unknown 的類別）。",
        "- 去除：" + ("、".join(f"{reason} {count} 張" for reason, count in reasons.items()) or "無")
        + f"（感知雜湊 pHash 相差 ≤ {settings['bits']} 位元視為同一張；也和 web/images/ 現有的照片比對）。",
        f"- data/photo_exclude.txt 排除：{settings.get('excluded', 0)} 張（從同一道菜其他照片補足張數）。",
        f"- 進索引 {index_total} 張（{sum(1 for plan in dishes.values() if plan['index'])} 道菜），"
        f"進測試 eval_photos/<recipe_id>/ {eval_total} 張（{sum(1 for plan in dishes.values() if plan['eval'])} 道菜），"
        f"未知食物 eval_photos/{UNKNOWN_FOLDER}/ {unknown_total} 張（{len(unknown)} 類）。",
        f"- 索引照片存在 data/external/<資料集>/<recipe_id>/，WebP、最長邊 {MAX_SIDE} px；索引和測試照片不重複。", "",
        "## 每道菜的照片", "",
        "「既有」是 Wikimedia 或自己拍的照片（不會被取代）。",
        "", "| 食譜 | 菜名 | 既有 | " + " | ".join(f"{dataset} 索引 | {dataset} 測試" for dataset in datasets)
        + " | 索引合計 | 測試合計 | 備註 |",
        "| --- | --- | ---: | " + " | ".join("---: | ---:" for _ in datasets) + " | ---: | ---: | --- |",
    ]
    by_recipe = {recipe["id"]: recipe for recipe in recipes}
    for recipe_id in sorted(dishes, key=lambda key: titles.get(key, key)):
        plan = dishes[recipe_id]
        cells = []
        for dataset in datasets:
            cells.append(str(sum(1 for record in plan["index"] if record["dataset"] == dataset)))
            cells.append(str(sum(1 for record in plan["eval"] if record["dataset"] == dataset)))
        note = ""
        if plan["short"]:
            note = (f"只有 {plan['total']} 張可用，全部進索引" if not plan["eval"]
                    else f"只有 {plan['total']} 張可用，索引 {len(plan['index'])} 張、其餘進測試")
        existing = "1" if has_existing_photo(by_recipe[recipe_id], web) else "0"
        lines.append(f"| {recipe_id} | {titles.get(recipe_id, '')} | {existing} | " + " | ".join(cells)
                     + f" | {len(plan['index'])} | {len(plan['eval'])} | {note} |")
    few = [recipe_id for recipe_id, plan in dishes.items() if plan["short"] and not plan["eval"]]
    lines += ["", f"## 照片少於 {SHORT_MIN_TOTAL} 張、全部進索引的菜（{len(few)} 道）", ""]
    lines += [f"- {titles.get(recipe_id, '')}（{recipe_id}）：{dishes[recipe_id]['total']} 張" for recipe_id in few] or ["- 無"]
    lines += ["", f"## 未知食物（eval_photos/{UNKNOWN_FOLDER}/）", "",
              "| 資料集 | 類別 | 可用 | 取用 |", "| --- | --- | ---: | ---: |"]
    for (dataset, name), plan in unknown.items():
        lines.append(f"| {dataset} | {name} | {plan['total']} | {len(plan['eval'])} |")
    conflicts = {}
    for record, reason in dropped:
        if reason == "同一張照片出現在不同的類別":
            key = f"{record['dataset']}／{record['dataset_class']}"
            conflicts[key] = conflicts.get(key, 0) + 1
    if conflicts:
        lines += ["", "## 同一張照片出現在不同類別（全部不用）", ""]
        lines += [f"- {key}：{count} 張" for key, count in sorted(conflicts.items())]
    missing = [recipe for recipe in recipes
               if not has_existing_photo(recipe, web) and not dishes.get(recipe["id"], {}).get("index")]
    lines += ["", f"## 沒有任何照片的菜（{len(missing)} 道，共 {len(recipes)} 道）", "",
              "、".join(f"{recipe['title']}（{recipe['id']}）" for recipe in missing) or "無"]
    return "\n".join(lines) + "\n"


def usable_picked(extra, raw, recipe_ids, skip, known, hasher, cache, out):
    # The photos of data/photo_extra.txt that name their recipe, without the ones in `skip` and without copies of the
    # photos in known ({path: hash}, the website photos and the other dataset photos, test photos included).
    records, missing = collect_picked(extra, raw, recipe_ids)
    if missing:
        print(f"photo_extra.txt 有 {len(missing)} 張還沒下載，先執行 py tools/download_datasets.py", file=out)
    records = [record for record in records if exclusion_key(record) not in skip]
    hashes = hash_photos([record["path"] for record in records], hasher, cache, out)
    for record in records:
        record["hash"] = hashes[record["path"]]
    return remove_duplicates(records, [value for value in known.values() if value is not None])


def run_apply(index_per_dish=10, eval_per_dish=5, unknown_per_class=3, seed=SEED, raw=RAW, mapping=MAPPING,
              catalog=CATALOG, external=EXTERNAL, eval_dir=EVAL, web=WEB, report=REPORT, hasher=None,
              command=None, exclude=EXCLUDE, extra=EXTRA, labels=EVAL_LABELS, out=sys.stdout):
    # Import the photos as dataset_mapping.csv says. hasher(path) -> 64-bit int; imagehash.phash by default.
    recipes = load_recipes(catalog)
    excluded = read_exclusions(exclude)
    if not mapping.is_file():
        print(f"找不到 {mapping}，先執行 py tools/import_dataset.py map", file=out)
        return None
    rows = read_csv(mapping)
    todo = problems(rows, {recipe["id"] for recipe in recipes})
    todo += [(number, f"dataset「{row['dataset']}」不在 tools/download_datasets.py 的 SOURCES")
             for number, row in enumerate(rows, start=2) if row["dataset"] not in SOURCES]
    if todo:
        print("dataset_mapping.csv 還有需要確認的列，沒有匯入：", file=out)
        for number, message in sorted(todo):
            print(f"  第 {number} 列：{message}", file=out)
        return None
    if hasher is None:
        try:
            import imagehash  # noqa: F401
        except ModuleNotFoundError:
            print("缺少 imagehash，請先執行 py -m pip install -r requirements-datasets.txt", file=out)
            return None
        hasher, cache = phash, external / HASH_CACHE
    else:
        cache = None

    records = collect(rows, raw)
    if not records:
        print("data/external/raw/ 沒有 role 是 dish 或 unknown 的照片，先執行 py tools/download_datasets.py", file=out)
        return None
    existing = existing_photos(web)
    print(f"計算 {len(records)} 張資料集照片和 {len(existing)} 張現有照片的感知雜湊", file=out, flush=True)
    hashes = hash_photos([record["path"] for record in records] + existing, hasher, cache, out)
    for record in records:
        record["hash"] = hashes[record["path"]]
    kept, dropped = remove_duplicates(records, [hashes[path] for path in existing if hashes[path] is not None])
    listed = read_exclusions(extra)
    dishes, unknown = plan_import(kept, index_per_dish, eval_per_dish, unknown_per_class, seed, excluded, listed)
    # Photos of data/photo_extra.txt were checked by eye. One with a copy in another class or in web/images/ joins the
    # index all the same, as it does in run_extra.
    chosen = [(record, reason) for record, reason in dropped if record["hash"] is not None
              and exclusion_key(record) in listed - excluded and record["recipe_id"] in dishes]
    for record, _ in chosen:
        dishes[record["recipe_id"]]["index"].append(record)
    dropped = [item for item in dropped if item not in chosen]
    picked, picked_dropped = usable_picked(extra, raw, {recipe["id"] for recipe in recipes}, excluded, hashes, hasher,
                                           cache, out)
    dropped += picked_dropped
    correct_tests(dishes, read_photo_list(labels))
    for record in picked:
        plan = dishes.setdefault(record["recipe_id"], {"index": [], "eval": [], "short": False, "total": 0, "excluded": 0})
        plan["index"].append(record)
        plan["total"] += 1

    removed = remove_previous(external, eval_dir, raw)
    if removed:
        print(f"刪除上次匯入的 {removed} 個檔案", file=out)
    # sources: written file -> its line for data/photo_exclude.txt (read by tools/photo_review.py).
    written = {"index": [], "eval": [], "sources": {}}
    photos = {}
    for recipe_id, plan in dishes.items():
        for record in plan["index"]:
            photos.setdefault(recipe_id, []).append(write_index_photo(record, recipe_id, external, written))
        for record in plan["eval"]:
            relative = Path(recipe_id) / f"{record['dataset']}-{output_name(record)}"
            save_webp(record["path"], eval_dir / relative)
            written["eval"].append(relative.as_posix())
            written["sources"]["eval/" + relative.as_posix()] = exclusion_key(record)
    for plan in unknown.values():
        for record in plan["eval"]:
            relative = Path(UNKNOWN_FOLDER) / f"{record['dataset']}-{output_name(record)}"
            save_webp(record["path"], eval_dir / relative)
            written["eval"].append(relative.as_posix())
            written["sources"]["eval/" + relative.as_posix()] = exclusion_key(record)
    external.mkdir(parents=True, exist_ok=True)
    (external / IMPORTED).write_text(json.dumps(written, ensure_ascii=False, indent=1), encoding="utf-8")
    update_catalog(catalog, photos)

    read = {}
    for record in records:
        read[record["dataset"]] = read.get(record["dataset"], 0) + 1
    settings = {"date": datetime.date.today().isoformat(), "seed": seed, "bits": DUPLICATE_BITS, "photos_read": read,
                "excluded": sum(plan["excluded"] for plan in [*dishes.values(), *unknown.values()]),
                "command": command or (f"py tools/import_dataset.py apply --index-per-dish {index_per_dish} "
                                       f"--eval-per-dish {eval_per_dish} --unknown-per-class {unknown_per_class}")}
    report.parent.mkdir(parents=True, exist_ok=True)
    text = report_markdown(load_recipes(catalog), dishes, unknown, dropped, settings, web)
    # Leave a report alone that only differs in its date: the file is in the repository, and every teammate imports.
    old = report.read_text(encoding="utf-8") if report.is_file() else ""
    if re.sub(DATE_LINE, "", old, count=1) != re.sub(DATE_LINE, "", text, count=1):
        report.write_text(text, encoding="utf-8")
    print(f"索引 {len(written['index'])} 張、測試 {len(written['eval'])} 張（含未知食物）；去除 {len(dropped)} 張。"
          f"報告：{report}", file=out)
    return {"dishes": dishes, "unknown": unknown, "dropped": dropped, "written": written}


def write_index_photo(record, recipe_id, external, written):
    # Save one index photo, note it in `written` (imported.json) and return its catalog record.
    relative = Path(record["dataset"]) / recipe_id / output_name(record)
    save_webp(record["path"], external / relative, bars=SOURCES[record["dataset"]].get("bars", False))
    written["index"].append(relative.as_posix())
    written["sources"]["index/" + relative.as_posix()] = exclusion_key(record)
    return dataset_photo(record, "external/" + relative.as_posix())


def run_extra(raw=RAW, mapping=MAPPING, catalog=CATALOG, external=EXTERNAL, eval_dir=EVAL, web=WEB, exclude=EXCLUDE,
              extra=EXTRA, labels=EVAL_LABELS, hasher=None, out=sys.stdout):
    # Add the photos of data/photo_extra.txt to the photos of the last apply and correct its test photos
    # (data/eval_labels.txt). Returns the number of photos added.
    path = external / IMPORTED
    if not path.is_file():
        print("還沒有匯入過資料集照片，先執行 py tools/import_dataset.py apply（會一起加入 photo_extra.txt 的照片）", file=out)
        return None
    written = json.loads(path.read_text(encoding="utf-8"))
    corrected = read_photo_list(labels)
    moved, deleted = correct_test_files(written, eval_dir, corrected)
    if moved or deleted:
        path.write_text(json.dumps(written, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"測試照片：{moved} 張改到正確的菜，{deleted} 張標籤錯誤不再使用。", file=out)
    skip = read_exclusions(exclude) | set(written["sources"].values()) | set(corrected)
    wanted = read_exclusions(extra) - skip
    data = json.loads(catalog.read_text(encoding="utf-8"))
    recipes = {recipe["id"]: recipe for recipe in data["recipes"]}
    mapped = collect(read_csv(mapping), raw)
    records = [record for record in mapped if record["recipe_id"] in recipes and exclusion_key(record) in wanted]
    if any(read_photo_list(extra)[photo] for photo in wanted):
        cache = None if hasher else external / HASH_CACHE
        known = hash_photos([record["path"] for record in mapped] + existing_photos(web), hasher or phash, cache, out)
        picked, dropped = usable_picked(extra, raw, set(recipes), skip, known, hasher or phash, cache, out)
        records += picked
        for record, reason in dropped:
            print(f"沒有加入 {exclusion_key(record)}：{reason}", file=out)
    for record in records:
        photo = write_index_photo(record, record["recipe_id"], external, written)
        recipes[record["recipe_id"]].setdefault("photos", []).append(photo)
    if records:
        path.write_text(json.dumps(written, ensure_ascii=False, indent=1), encoding="utf-8")
        write_catalog_json(catalog, data)
    print(f"加入 {len(records)} 張照片，{len(wanted) - len(records)} 張沒有加入。", file=out)
    return len(records)


def rebuild_index(model=None, out=sys.stdout):
    # Build the vector index of the configured model now, so py app.py starts without rebuilding it.
    try:
        from catalog import load_catalog
        from retrieval import ClipIndex
        ClipIndex(load_catalog()["recipes"], model=model)
    except ModuleNotFoundError as error:
        print(f"缺少模型套件（{error.name}），請先執行 py -m pip install -r requirements.txt；"
              "照片已匯入，下次啟動 py app.py 時會自動重建索引。", file=out)
        return 1
    print("搜尋索引已重建。", file=out)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="把資料集的類別對應到食譜，再匯入照片")
    commands = parser.add_subparsers(dest="command", required=True)
    mapping = commands.add_parser("map", help="產生 data/dataset_mapping.csv 與 data/recipe_ids.csv")
    mapping.add_argument("--reset", action="store_true", help="全部重新猜測（會蓋掉已經改過的列）")
    apply = commands.add_parser("apply", help="依 data/dataset_mapping.csv 匯入照片")
    apply.add_argument("--index-per-dish", type=int, default=10, help="每道菜進索引的張數（預設 10）")
    apply.add_argument("--eval-per-dish", type=int, default=5, help="每道菜進 eval_photos/ 的張數（預設 5）")
    apply.add_argument("--unknown-per-class", type=int, default=3, help="每個 unknown 類別進 eval_photos/_unknown/ 的張數（預設 3）")
    apply.add_argument("--seed", type=int, default=SEED, help=f"隨機種子（預設 {SEED}）")
    apply.add_argument("--rebuild-index", action="store_true", help="匯入後重建搜尋索引（需要模型套件）")
    commands.add_parser("extra", help="加入 data/photo_extra.txt 裡還沒匯入的照片")
    apply.add_argument("--model", help="--rebuild-index 用的模型（預設讀 config.json）")
    args = parser.parse_args(argv)
    if args.command == "map":
        return 0 if run_map(reset=args.reset) is not None else 1
    if args.command == "extra":
        return 0 if run_extra() is not None else 1
    if args.command == "apply":
        if min(args.index_per_dish, args.eval_per_dish, args.unknown_per_class) < 0:
            parser.error("張數不能是負數")
        command = "py tools/import_dataset.py apply " + " ".join(argv if argv is not None else sys.argv[2:])
        result = run_apply(args.index_per_dish, args.eval_per_dish, args.unknown_per_class, args.seed,
                           command=command.strip())
        if result is None:
            return 1
        if args.rebuild_index:
            return rebuild_index(args.model)
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
