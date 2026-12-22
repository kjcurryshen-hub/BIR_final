"""Load recipe records and calculate per-person nutrition from ingredient weights."""

import base64
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
DATA = ROOT / "data"
MACROS = ("kcal", "protein", "fat", "carbs")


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
        recipe["has_photo"] = bool(recipe.get("image")) and (WEB / recipe["image"]).is_file()
        if not recipe["has_photo"]:
            recipe["image"] = None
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


def photo_paths(catalog):
    return {
        item["image"] for item in [catalog["hero"], catalog["sample"], *catalog["recipes"]] if item.get("image")
    }


def render_page(catalog, engine, *, standalone=False):
    payload = copy.deepcopy(catalog)
    payload["engine"] = engine
    template = (WEB / "index.html").read_text(encoding="utf-8")
    if standalone:
        embedded = {}
        for filename in photo_paths(payload):
            raw = (WEB / filename).read_bytes()
            embedded[filename] = "data:image/webp;base64," + base64.b64encode(raw).decode("ascii")
        for item in [payload["hero"], payload["sample"], *payload["recipes"]]:
            if item.get("image"):
                item["image"] = embedded[item["image"]]

        css = (WEB / "styles.css").read_text(encoding="utf-8")
        template = template.replace('<link rel="stylesheet" href="styles.css">', f"<style>\n{css}\n</style>")
        for script in ("conditions.js", "preview-search.js", "app.js"):
            js = (WEB / script).read_text(encoding="utf-8")
            tag = f'<script src="{script}" defer></script>'
            template = template.replace(tag, f"<script>\n{js}\n</script>")

    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return template.replace('type="application/json"></script>', f'type="application/json">{data}</script>')
