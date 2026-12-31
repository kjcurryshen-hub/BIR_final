# Load recipe records and calculate per-person nutrition from ingredient weights.

import base64
import copy
import io
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

import places
from conditions import recipe_traits

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
DATA = ROOT / "data"
MACROS = ("kcal", "protein", "fat", "carbs")
# Photos of a recipe, by source_type:
#   wikimedia  the main photo from tools/fetch_photos.py (recipe "image" + "photo_source")
#   openverse, openimages, opendata
#              freely licensed photos found with Openverse or in Open Images, and government open data; added with
#              tools/add_photos.py after a person looked at them (records in "photos", with author and license)
#   own        photos the team took: web/images/own/<recipe id>/*.webp|jpg|png, or records in "photos"
#   dataset    photos imported by tools/import_dataset.py apply into data/external/ (records in "photos")
# A photo's "image" is the path the page loads; dataset photos are served from data/external/.
OWN_PHOTOS = WEB / "images" / "own"
PHOTO_SUFFIXES = (".webp", ".jpg", ".jpeg", ".png")
# The plates on the round table of the homepage, in this order. tools/make_wheel_plates.py cuts them out of the main photos.
WHEEL = ("beef-noodles", "douhua", "mian-xian-pig-intestine", "stinky-tofu", "mango-shaved-ice", "chiayi-turkey-rice",
         "beef-soup-tainan", "sweet-potato-balls", "drunken-chicken", "milkfish-belly-congee", "shuijiao", "tomato-egg",
         "mixed-noodles-oil", "mi-tai-mu", "hakka-stir-fry", "century-egg-tofu")
SOURCE_TYPES = ("wikimedia", "openverse", "openimages", "opendata", "own", "dataset")
MAIN_PHOTO_ORDER = {kind: int(kind == "dataset") for kind in SOURCE_TYPES}


def write_catalog_json(path, catalog):
    # Save data/catalog.json in its usual format (indent 1, UTF-8), keeping the file's line endings.
    raw = path.read_bytes().decode("utf-8") if path.is_file() else ""
    newline = "\r\n" if "\r\n" in raw else "\n"
    ending = "\n" if not raw or raw.endswith(("\n", "\r\n")) else ""
    # Write a temporary file first so an interrupted run never leaves half a catalog behind.
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(catalog, ensure_ascii=False, indent=1) + ending, encoding="utf-8", newline=newline)
    temporary.replace(path)


def wheel_plates(catalog):
    ids = {recipe["id"] for recipe in catalog["recipes"]}
    plates = [{"id": recipe_id, "image": f"images/wheel/{recipe_id}.webp"} for recipe_id in WHEEL if recipe_id in ids]
    return [plate for plate in plates if photo_file(plate["image"]).is_file()]


def load_stories(path=DATA / "stories.json"):
    # {recipe id: {"text": background of the dish, "source": title, "url": page it was checked against}}
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def photo_file(image):
    # Disk path of a photo path from the catalog.
    return DATA / image if image.startswith("external/") else WEB / image


# Photos that are switched off: one per line, 「<photo><Tab><reason>」, with the photo written as in
# data/photo_exclude.txt. The files stay on disk and in data/catalog.json, but the site, the previews and the CLIP
# index skip them. Deleting a line (or unticking 「停用」 in the review page) brings the photo back.
QUARANTINE = "photo_quarantine.txt"
RESTORED = "# 加回："


def commons_file(url):
    # Commons file name from a https://commons.wikimedia.org/wiki/File:... page address.
    name = unquote(urlsplit(url or "").path.rsplit("/", 1)[-1])
    return name.removeprefix("File:").replace("_", " ") if name.startswith("File:") else ""


def read_quarantine(path=None):
    # {photo line: reason} of the photos that are switched off.
    path = path or DATA / QUARANTINE
    if not path.is_file():
        return {}
    lines = [line.partition("\t") for line in path.read_text(encoding="utf-8").splitlines()
             if line.strip() and not line.startswith("#")]
    return {line.strip(): reason.strip() for line, _, reason in lines}


def dataset_photo_lines(path=None):
    # {photo path in the catalog: its line in the photo lists}, from the record the dataset import writes.
    path = path or DATA / "external" / "imported.json"
    if not path.is_file():
        return {}
    sources = json.loads(path.read_text(encoding="utf-8")).get("sources", {})
    return {"external/" + key.removeprefix("index/"): line for key, line in sources.items() if key.startswith("index/")}


def photo_line(recipe_id, photo, dataset_lines):
    # How a photo is written in data/photo_quarantine.txt (None for the team's own photos).
    if photo["source_type"] == "dataset":
        return dataset_lines.get(photo["image"])
    if photo["source_type"] == "wikimedia":
        name = photo.get("file") or commons_file(photo.get("url"))
        return f"wikimedia/{recipe_id}/{name}" if name else None
    if photo["source_type"] in ("openverse", "openimages", "opendata") and photo.get("file"):
        return f"{photo['source_type']}/{recipe_id}/{photo['file']}"
    return None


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


def load_catalog(with_quarantined=False):
    # with_quarantined: keep the photos of data/photo_quarantine.txt (only for tools/photo_quality.py).
    catalog = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
    nutrients = json.loads((DATA / "nutrients.json").read_text(encoding="utf-8"))
    # Photos downloaded with tools/fetch_photos.py keep their credits in photo_state.json,
    # so they still show up after catalog.json is replaced by a newer version.
    state = DATA / "photo_state.json"
    credits = json.loads(state.read_text(encoding="utf-8")).get("credits", {}) if state.is_file() else {}
    quarantined = {} if with_quarantined else read_quarantine()
    dataset_lines = dataset_photo_lines() if quarantined else {}
    ids = set()
    for recipe in catalog["recipes"]:
        if recipe["id"] in ids:
            raise ValueError(f"重複的食譜 ID：{recipe['id']}")
        ids.add(recipe["id"])
        recipe["traits"] = recipe_traits(recipe)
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
        recipe["photos"] = [photo for photo in recipe_photos(recipe)
                            if photo_line(recipe["id"], photo, dataset_lines) not in quarantined]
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
    paths.update(plate["image"] for plate in wheel_plates(catalog))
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
    for plate in payload.get("wheel", []):
        plate["image"] = embedded_photo(plate["image"], resize=False)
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


# The scripts and styles of each page, in load order. app.py serves them, the single-file previews embed them.
PAGE_ASSETS = {
    "index.html": (["styles.css"], ["nav.js", "conditions.js", "preview-search.js", "dish-art.js", "app.js"]),
    "chat.html": (["styles.css", "chat.css"], ["nav.js", "conditions.js", "preview-search.js", "chat-engine.js", "dish-art.js", "day.js", "chat.js"]),
    "places.html": (["styles.css", "places.css"], ["nav.js", "places.js"]),
}
# Addresses of the pages on the server, and the file names of the single-file previews (keep them in one folder).
SERVER_LINKS = {"home": "./", "chat": "chat.html", "places": "places.html"}
PREVIEW_LINKS = {"home": "BIR_Final_Preview.html", "chat": "BIR_Final_Chat.html", "places": "BIR_Final_Places.html"}
PAGE_KEYS = {"index.html": "home", "chat.html": "chat", "places.html": "places"}


def page_template(name, engine, links=SERVER_LINKS):
    # A page of web/ with the navigation bar all pages share (web/nav.html), the current page marked.
    live = engine == "clip"
    marks = {key + "_current": ' aria-current="page"' if PAGE_KEYS[name] == key else "" for key in links}
    nav = (WEB / "nav.html").read_text(encoding="utf-8").format(
        **links, **marks, engine_class=" is-live" if live else "", engine_text="CLIP 已啟動" if live else "互動預覽",
        engine_title="使用 Chinese-CLIP 向量搜尋" if live else "以文字比對和照片外觀特徵試用介面")
    return (WEB / name).read_text(encoding="utf-8").replace("  <!-- nav.html -->\n", nav)


def render_site_page(name, catalog, engine, extra=None, *, standalone=False, with_dataset_photos=False, links=None):
    # links: other file names for the single-file previews, e.g. {"home": "Preview.html"}.
    links = {**(PREVIEW_LINKS if standalone else SERVER_LINKS), **(links or {})}
    payload = {**copy.deepcopy(catalog), "engine": engine, "links": links, **(extra or {})}
    template = page_template(name, engine, links)
    if not standalone:
        return with_data(template, payload)
    return with_data(inline_assets(template, *PAGE_ASSETS[name]), standalone_payload(payload, with_dataset_photos))


def render_page(catalog, engine, **options):
    return render_site_page("index.html", catalog, engine, {"wheel": wheel_plates(catalog), "stories": load_stories(),
                                                             "eat": places.dish_shops()}, **options)


def load_side_dishes(recipes, path=None):
    # The foods of a bento (plates.py, the chat page): {"sides": [...], "background": [...]}. Every side gets the nutrition of
    # one portion, where it comes from and the recipe it belongs to ("recipe_id", or None).
    path = path or DATA / "side_dishes.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    by_id = {recipe["id"]: recipe for recipe in recipes}
    nutrients = {**json.loads((DATA / "nutrients.json").read_text(encoding="utf-8")), **data["nutrients"]}
    sides = []
    for item in data["sides"]:
        if item.get("recipe") and item["recipe"] not in by_id:   # only with a part of the recipes (tests)
            continue
        side = {"id": item["id"], "side": True, "title": item["title"], "aliases": item["aliases"], "group": item["group"],
                "grams": item["grams"], "cover": item["cover"], "count": bool(item.get("count")), "names": item["names"],
                "recipe_id": item.get("recipe") or item.get("link")}
        if item.get("recipe"):
            # The share of a shop portion of that recipe.
            recipe = by_id[item["recipe"]]
            portion = recipe_grams(recipe)
            side["nutrition"] = {key: round(recipe["nutrition"][key] * item["grams"] / portion, 0 if key == "kcal" else 1)
                                 for key in MACROS}
            side["source"] = f"食譜「{recipe['title']}」的 {item['grams']} g"
        else:
            side["ingredients"] = item["ingredients"]
            side["nutrition"] = estimate_nutrition({"ingredients": item["ingredients"], "servings": 1}, nutrients)
            side["source"] = "食藥署樣本：" + "、".join(f"{nutrients[part['nutrient_id']]['sample']} {part['grams']} g" for part in item["ingredients"])
        sides.append(side)
    return {"sides": sides, "background": data["background"]}


def recipe_grams(recipe):
    # Weight of a shop portion of a recipe.
    reference = recipe.get("nutrition_reference") or {}
    return reference.get("grams") or (recipe.get("portion_rule") or {})["grams"]


def render_chat_page(catalog, engine, gemini=False, **options):
    # The 「算這一餐」 page (chat and the meal). The foods of a bento go with it: they are only used for the meal.
    # gemini: photos are sent to Gemini, which the page says.
    keys = ("id", "side", "title", "aliases", "group", "grams", "count", "nutrition", "recipe_id", "source")
    sides = [{key: side[key] for key in keys} for side in load_side_dishes(catalog["recipes"])["sides"]]
    return render_site_page("chat.html", catalog, engine, {"sides": sides, "gemini": gemini}, **options)


def render_places_page(catalog, engine, google=False, **options):
    # The 「找店家」 page needs only the names and the main photo of the dishes. google: ratings are available.
    keys = ("id", "title", "aliases", "image", "photo_position", "nutrition", "photos", "photo_source")
    light = {**catalog, "recipes": [{key: recipe.get(key) for key in keys} for recipe in catalog["recipes"]]}
    cities = places.REGIONS[places.PAGE_REGION]
    extra = {"open_data": places.region_shops(), "google": google, "area": places.PAGE_REGION, "area_cities": cities, "map": places.load_map()}
    return render_site_page("places.html", light, engine, extra, **options)
