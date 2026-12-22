# Load recipe records and calculate per-person nutrition from ingredient weights.

import base64
import copy
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
DATA = ROOT / "data"
MACROS = ("kcal", "protein", "fat", "carbs")
# Photos of a recipe, by source_type:
#   wikimedia  the main photo from tools/fetch_photos.py (recipe "image" + "photo_source")
#   own        photos the team took: web/images/own/<recipe id>/*.webp|jpg|png, or records in "photos"
#   dataset    photos imported by tools/import_dataset.py apply into data/external/ (records in "photos")
# A photo's "image" is the path the page loads; dataset photos are served from data/external/.
OWN_PHOTOS = WEB / "images" / "own"
PHOTO_SUFFIXES = (".webp", ".jpg", ".jpeg", ".png")
SOURCE_TYPES = ("wikimedia", "own", "dataset")
MAIN_PHOTO_ORDER = {"wikimedia": 0, "own": 0, "dataset": 1}


def write_catalog_json(path, catalog):
    # Save data/catalog.json in its usual format (indent 1, UTF-8), keeping the file's line endings.
    raw = path.read_bytes().decode("utf-8") if path.is_file() else ""
    newline = "\r\n" if "\r\n" in raw else "\n"
    ending = "\n" if not raw or raw.endswith(("\n", "\r\n")) else ""
    # Write a temporary file first so an interrupted run never leaves half a catalog behind.
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(catalog, ensure_ascii=False, indent=1) + ending, encoding="utf-8", newline=newline)
    temporary.replace(path)


def photo_file(image):
    # Disk path of a photo path from the catalog.
    return DATA / image if image.startswith("external/") else WEB / image


def recipe_photos(recipe, own_root=None):
    # Photo records of a recipe whose files exist, main-photo candidates first (Wikimedia or own before dataset).
    own_root = OWN_PHOTOS if own_root is None else own_root
    records = []
    credit = recipe.get("photo_source")
    if recipe.get("image") and photo_file(recipe["image"]).is_file():
        record = dict(credit or {}, image=recipe["image"])
        record.setdefault("source_type", "wikimedia")
        record.setdefault("dataset", None)
        records.append(record)
    for photo in recipe.get("photos", []):
        if photo.get("image") and photo_file(photo["image"]).is_file():
            records.append(dict(photo, dataset=photo.get("dataset"), source_type=photo.get("source_type", "own")))
    folder = own_root / recipe["id"]
    if folder.is_dir():
        listed = {record["image"] for record in records}
        for file in sorted(folder.iterdir()):
            image = file.relative_to(WEB).as_posix() if own_root == OWN_PHOTOS else str(file)
            if file.suffix.lower() in PHOTO_SUFFIXES and image not in listed:
                records.append({"image": image, "source_type": "own", "dataset": None, "license": "本專案自行拍攝"})
    records.sort(key=lambda record: MAIN_PHOTO_ORDER.get(record["source_type"], 1))
    return records


def load_catalog():
    catalog = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
    nutrients = json.loads((DATA / "nutrients.json").read_text(encoding="utf-8"))
    # Photos downloaded with tools/fetch_photos.py keep their credits in photo_state.json,
    # so they still show up after catalog.json is replaced by a newer version.
    state = DATA / "photo_state.json"
    credits = json.loads(state.read_text(encoding="utf-8")).get("credits", {}) if state.is_file() else {}
    ids = set()
    for recipe in catalog["recipes"]:
        if recipe["id"] in ids:
            raise ValueError(f"重複的食譜 ID：{recipe['id']}")
        ids.add(recipe["id"])
        for item in recipe["ingredients"]:
            entry = nutrients[item["nutrient_id"]]
            item["nutrient_sample"] = entry["sample"]
            if entry.get("note"):
                item["nutrient_note"] = entry["note"]
        recipe["nutrition_ingredients"] = estimate_nutrition(recipe, nutrients)
        reference = recipe.get("nutrition_reference")
        if reference:
            # Finished-dish samples from the TFDA table, times a typical shop portion.
            totals = dict.fromkeys(MACROS, 0.0)
            for part in reference["items"]:
                entry = nutrients[part["nutrient_id"]]
                for key in MACROS:
                    totals[key] += entry["per_100g"][key] * part["grams"] / 100
            reference["sample"] = "＋".join(nutrients[part["nutrient_id"]]["sample"] for part in reference["items"])
            recipe["nutrition"] = {key: round(value, 0 if key == "kcal" else 1) for key, value in totals.items()}
        else:
            recipe["nutrition"] = recipe["nutrition_ingredients"]
        downloaded = f"images/dishes/{recipe['id']}.webp"
        if recipe["id"] in credits and (WEB / downloaded).is_file():
            recipe["image"] = downloaded
            recipe["photo_source"] = {key: credits[recipe["id"]][key] for key in ("url", "credit", "license", "license_url")}
        # The main photo prefers Wikimedia or own photos; a dataset photo is used only when there is no other.
        recipe["photos"] = recipe_photos(recipe)
        set_main_photo(recipe, 0)
    if not ids or catalog["hero"]["id"] not in ids:
        raise ValueError("請在食譜資料中設定有效的首頁料理。")
    return catalog


def estimate_nutrition(recipe, nutrients):
    totals = dict.fromkeys(MACROS, 0.0)
    for item in recipe["ingredients"]:
        reference = nutrients[item["nutrient_id"]]["per_100g"]
        for key in MACROS:
            totals[key] += reference[key] * item["grams"] / 100

    servings = recipe["servings"]
    return {key: round(value / servings, 0 if key == "kcal" else 1) for key, value in totals.items()}


def set_main_photo(recipe, position):
    # Move photo `position` to the front when every photo of the recipe is a dataset photo (Wikimedia and own
    # photos always stay first), then refresh the main photo fields.
    photos = recipe.get("photos") or []
    if 0 < position < len(photos) and all(photo["source_type"] == "dataset" for photo in photos):
        photos.insert(0, photos.pop(position))
    main = photos[0] if photos else None
    recipe["image"] = main["image"] if main else None
    recipe["photo_source"] = {key: value for key, value in main.items() if key != "image"} if main else None
    recipe["has_photo"] = main is not None


def photo_paths(catalog):
    # Every photo the page may load: hero, sample, the main photos and all other photos of each recipe.
    paths = {item["image"] for item in [catalog["hero"], catalog["sample"], *catalog["recipes"]] if item.get("image")}
    paths.update(photo["image"] for recipe in catalog["recipes"] for photo in recipe.get("photos", []))
    return paths


# Single-file previews embed the recipe photos at this size (the hero and sample photos stay as they are), so the
# files stay small now that almost every dish has a photo.
EMBED_SIDE = 480
EMBED_QUALITY = 68


def embedded_photo(filename, resize=True):
    from PIL import Image
    if not resize:
        mime = "image/jpeg" if filename.lower().endswith((".jpg", ".jpeg")) else (
            "image/png" if filename.lower().endswith(".png") else "image/webp")
        return f"data:{mime};base64," + base64.b64encode(photo_file(filename).read_bytes()).decode("ascii")
    with Image.open(photo_file(filename)) as image:
        photo = image.convert("RGB")
    photo.thumbnail((EMBED_SIDE, EMBED_SIDE))
    buffer = io.BytesIO()
    photo.save(buffer, "WEBP", quality=EMBED_QUALITY)
    return "data:image/webp;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def standalone_payload(payload, with_dataset_photos=False):
    # The single-file preview embeds only the main photo of each recipe. Dataset photos are left out unless asked
    # for, because the datasets are for academic use and data/external/ is not committed (see docs/TODO.md).
    for recipe in payload["recipes"]:
        main = recipe["photos"][0] if recipe.get("photos") else None
        if main and main["source_type"] == "dataset" and not with_dataset_photos:
            main = next((photo for photo in recipe["photos"] if photo["source_type"] != "dataset"), None)
        recipe["photos"] = [main] if main else []
        recipe["image"] = main["image"] if main else None
        recipe["photo_source"] = {key: value for key, value in main.items() if key != "image"} if main else None
        recipe["has_photo"] = main is not None
    embedded = {}
    for item in [payload["hero"], payload["sample"]]:
        if item.get("image"):
            embedded[item["image"]] = embedded_photo(item["image"], resize=False)
    for recipe in payload["recipes"]:
        if recipe.get("image") and recipe["image"] not in embedded:
            embedded[recipe["image"]] = embedded_photo(recipe["image"])
    for item in [payload["hero"], payload["sample"], *payload["recipes"]]:
        if item.get("image"):
            item["image"] = embedded[item["image"]]
    for recipe in payload["recipes"]:
        for photo in recipe["photos"]:
            photo["image"] = embedded[photo["image"]]
    return payload


def inline_assets(template, styles, scripts):
    for name in styles:
        css = (WEB / name).read_text(encoding="utf-8")
        template = template.replace(f'<link rel="stylesheet" href="{name}">', f"<style>\n{css}\n</style>")
    for name in scripts:
        js = (WEB / name).read_text(encoding="utf-8")
        template = template.replace(f'<script src="{name}" defer></script>', f"<script>\n{js}\n</script>")
    return template


def with_data(template, payload):
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return template.replace('type="application/json"></script>', f'type="application/json">{data}</script>')


def render_page(catalog, engine, *, standalone=False, with_dataset_photos=False, chat_href="BIR_Final_Chat.html"):
    # chat_href: where the 「聊天問答」 link of the single-file preview points (the chat page is a second file).
    payload = copy.deepcopy(catalog)
    payload["engine"] = engine
    template = (WEB / "index.html").read_text(encoding="utf-8")
    if standalone:
        payload = standalone_payload(payload, with_dataset_photos)
        template = inline_assets(template, ["styles.css"], ["conditions.js", "preview-search.js", "app.js"])
        template = template.replace('href="chat.html"', f'href="{chat_href}"')
    return with_data(template, payload)


def render_chat_page(catalog, engine, *, standalone=False, with_dataset_photos=False, home_href="BIR_Final_Preview.html"):
    # The 「聊天問答」 page. home_href: the main page of the single-file preview, for 「看食譜」 and the brand link.
    payload = copy.deepcopy(catalog)
    payload["engine"] = engine
    payload["links"] = {"home": home_href if standalone else "./"}
    template = (WEB / "chat.html").read_text(encoding="utf-8")
    if standalone:
        payload = standalone_payload(payload, with_dataset_photos)
        template = inline_assets(template, ["styles.css", "chat.css"],
                                 ["conditions.js", "preview-search.js", "chat-engine.js", "chat.js"])
    return with_data(template, payload)
