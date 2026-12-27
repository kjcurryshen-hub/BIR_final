# Read-only calorie audit: why some per-serving calories may be too low. It reads the calories the site shows
# (catalog.load_catalog), data/nutrients.json and data/calorie_references.json and writes docs/calorie_audit.md.
# Nothing in the recipes, the nutrients or the calorie calculation is changed: every 「修正後」 number in the report
# is an estimate for deciding which fix to make. After a fix has been applied to the data, run it again: the report
# then lists what is left, and section 4 compares the dishes with their calories before the fix (「previous」 in
# data/calorie_references.json); the team's decisions (「decisions」 in the same file) are printed in section 5.
#
#   py tools/calorie_audit.py                  # writes docs/calorie_audit.md
#   py tools/calorie_audit.py --output x.md    # another file

import argparse
import datetime
import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import catalog  # noqa: E402

OUTPUT = ROOT / "docs" / "calorie_audit.md"
LOWEST = 20
OIL_FAT = 80           # a sample with at least this much fat per 100 g is a cooking fat
OIL_KCAL = 883         # 芥花油 (M1800101), the sample of 沙拉油 in data/nutrients.json
STEP_OIL = 10          # g per serving for a dish whose steps heat oil but whose ingredients list none (2 teaspoons)
SOUP_OIL = 5           # g per serving for a soup whose steps only fry the aromatics (「爆香」)
GREASE_OIL = 2         # g per serving for a mould or griddle brushed with oil
ABSORPTION = 0.12      # the project's own rule for deep-fried dishes (README: 油炸料理計入 12% 吸油)
# Weight after cooking / raw weight by TFDA food group (first letter of the 整合編號), for the scenario that the shop
# portion is a cooked weight. Assumed values in the range of published cooking yields (USDA Table of Cooking Yields
# for Meat and Poultry: braised or pan-fried meat about 0.65–0.75; Bognár 2002 for vegetables); other groups keep
# their weight.
YIELD = {"I": 0.70, "J": 0.80, "E": 0.85, "G": 0.80, "K": 0.95, "H": 0.95}
GROUP_NAMES = {"I": "肉類", "J": "魚貝類", "E": "蔬菜類", "G": "菇類", "K": "蛋類", "H": "豆類"}
RAW_WEIGHT_RULE = "不含湯水"
HEAT_OIL = re.compile(r"熱油|放油|下油|倒油|少許油|適量油|一點油|油熱|燒熱的油|淋熱油|起油鍋|油鍋|熱鍋放.{0,3}油")
AROMATICS = re.compile(r"爆香")
GREASE = re.compile(r"抹油|刷油")
# Steps that stir-fry or pan-fry without a word about oil are only listed to check: the pan may be dry (煸出油脂) or
# the spices roasted without oil.
IMPLIED_OIL = re.compile(r"炒|煎")
SOUPS = {"soup", "bowl-soup"}
# Part of the adjustment note of a recipe whose missing oil was added to data/catalog.json.
ADDED_OIL = "原食譜沒有寫油量"
DEEP_FRY = re.compile(r"油炸|下鍋炸|入鍋炸|炸至|炸到|炸成|炸熟|酥炸")
DRY_TEXT = re.compile(r"乾|生米|大米|米杯|糯米|乾重")
COOKED_TEXT = re.compile(r"熟|煮好|白飯|米飯|濕")
CATEGORY_LABELS = {"snack": "小吃", "main": "飯麵主食", "dish": "菜餚", "soup": "湯品", "bowl-soup": "湯麵",
                   "pastry": "糕餅點心", "sweet-soup": "甜湯", "drink": "飲料", "ice": "冰品"}
GAP = 0.30
# The source recipe states the weight (e.g. 「30克油蔥酥」, 「乾魷魚 100克」); otherwise the grams were estimated from a
# count and may already be the weight of the fresh or soaked form, so a changed sample is only listed to check.
STATED_WEIGHT = re.compile(r"\d\s*(?:克|公克|g|G)")
LIQUID = {"drink", "sweet-soup", "soup", "bowl-soup", "ice"}


def per_serving(recipe, item):
    return item["grams"] / recipe["servings"]


def ingredient_rows(recipe, nutrients):
    rows = []
    for item in recipe["ingredients"]:
        entry = nutrients[item["nutrient_id"]]
        grams = per_serving(recipe, item)
        rows.append({"name": item["name"], "grams": grams, "sample": entry["sample"], "id": item["nutrient_id"],
                     "kcal100": entry["per_100g"]["kcal"], "kcal": entry["per_100g"]["kcal"] * grams / 100,
                     "fat100": entry["per_100g"]["fat"], "carbs100": entry["per_100g"]["carbs"],
                     "text": item.get("source_text", "")})
    return rows


def solid_grams(recipe):
    # Weight of one serving without water (the 「不含湯水」 rule of the portions).
    return sum(per_serving(recipe, item) for item in recipe["ingredients"] if item["nutrient_id"] != "water")


def portion(recipe):
    reference = recipe.get("nutrition_reference")
    return (reference or {}).get("grams") or recipe["portion_rule"]["grams"]


def method(recipe):
    reference = recipe.get("nutrition_reference")
    if not reference:
        return "食材加總"
    parts = reference["items"]
    if len(parts) > 1 and sum(part["grams"] for part in parts) != reference["grams"]:
        # The parts do not add up to the portion (bubble tea: 700 g of tea plus uncooked pearls): write out each one.
        samples = reference["sample"].split("＋")
        return "成品樣本" + "＋".join(f"「{sample}」{part['grams']} g" for sample, part in zip(samples, parts))
    return f"成品樣本「{reference['sample']}」× {reference['grams']} g"


def uses_reference(recipe):
    return bool(recipe.get("nutrition_reference"))


# ---------- checks ----------

def zero_mappings(recipes, nutrients, substitutes):
    # Ingredients mapped to a 0 kcal stand-in (other than water) and what a real sample would add. The substitute is
    # looked up by the ingredient name, then by the stand-in (every wine mapped to 「米酒」).
    rows = []
    for recipe in recipes:
        for item in recipe["ingredients"]:
            entry = nutrients[item["nutrient_id"]]
            if item["nutrient_id"] == "water" or entry["per_100g"]["kcal"] > 0:
                continue
            substitute = substitutes.get(item["name"]) or substitutes.get(entry["sample"])
            grams = per_serving(recipe, item)
            rows.append({"recipe": recipe, "name": item["name"], "sample": entry["sample"], "grams": grams,
                         "substitute": substitute, "delta": substitute["kcal"] * grams / 100 if substitute else 0.0})
    return rows


def sample_changes(recipes, nutrients, substitutes):
    # Ingredients whose sample is fresh or raw while the ingredient is fried, oily or dried (substitutes with a
    # higher value than the current sample), per recipe.
    changes = {}
    for recipe in recipes:
        for row in ingredient_rows(recipe, nutrients):
            substitute = substitutes.get(row["name"])
            if not substitute or row["kcal100"] == 0 or substitute["kcal"] <= row["kcal100"]:
                continue
            delta = (substitute["kcal"] - row["kcal100"]) * row["grams"] / 100
            stated = bool(STATED_WEIGHT.search(row["text"]))
            changes.setdefault(recipe["id"], []).append(dict(row, substitute=substitute, delta=delta, stated=stated))
    return changes


def has_oil(rows):
    return any(row["fat100"] >= OIL_FAT for row in rows)


def step_text(recipe):
    # The steps without the ingredient names, so an ingredient such as 「油炸豆腐皮」 is not read as deep-frying.
    text = "".join(recipe.get("steps", []))
    for name in sorted({item["name"] for item in recipe["ingredients"]}, key=len, reverse=True):
        text = text.replace(name, "　")
    return text


def oil_changes(recipes, nutrients):
    # {recipe id: (kind, grams of oil per serving, kcal per serving, matched step text)} for oil that the steps use
    # but the ingredients do not list, and deep-fried dishes without the 12% absorption.
    changes = {}
    for recipe in recipes:
        rows = ingredient_rows(recipe, nutrients)
        steps = "".join(recipe.get("steps", []))
        oil = sum(row["grams"] for row in rows if row["fat100"] >= OIL_FAT)
        absorbed = any("吸油" in note or "煎油" in note for note in recipe.get("adjustments", []))
        match = DEEP_FRY.search(step_text(recipe))
        fried = match or ("炸" in recipe["title"] and "炸醬" not in recipe["title"])
        solid = solid_grams(recipe)
        if fried and not absorbed and oil < ABSORPTION * solid * 0.5:
            grams = ABSORPTION * solid - oil
            changes[recipe["id"]] = ("油炸沒算吸油", grams, grams * OIL_KCAL / 100, match.group(0) if match else recipe["title"])
        elif has_oil(rows):
            continue
        elif HEAT_OIL.search(steps):
            changes[recipe["id"]] = ("步驟有用油、食材沒有油", STEP_OIL, STEP_OIL * OIL_KCAL / 100, HEAT_OIL.search(steps).group(0))
        elif AROMATICS.search(steps):
            # Frying the aromatics takes oil too; a soup takes less of it than a stir-fry.
            grams = SOUP_OIL if recipe["portion_rule"]["category"] in SOUPS else STEP_OIL
            changes[recipe["id"]] = ("步驟有爆香、食材沒有油", grams, grams * OIL_KCAL / 100, AROMATICS.search(steps).group(0))
        elif GREASE.search(steps):
            changes[recipe["id"]] = ("模具或鍋子抹油", GREASE_OIL, GREASE_OIL * OIL_KCAL / 100, GREASE.search(steps).group(0))
    return changes


def implied_oil(recipes, nutrients, flagged=()):
    # Recipes without any oil, not in `flagged`, whose steps stir-fry or pan-fry: [(recipe, the sentence of the step)].
    found = []
    for recipe in recipes:
        if recipe["id"] in flagged or has_oil(ingredient_rows(recipe, nutrients)) or not IMPLIED_OIL.search(step_text(recipe)):
            continue
        sentences = [part for step in recipe.get("steps", []) for part in re.split(r"[。；]", step) if IMPLIED_OIL.search(part)]
        found.append((recipe, sentences[0] if sentences else ""))
    return found


def added_oil(recipes):
    # Recipes whose missing oil was already added to the data (the adjustment note says so).
    return [recipe for recipe in recipes if any(ADDED_OIL in note for note in recipe.get("adjustments", []))]


def dry_staple(row):
    return row["carbs100"] >= 60 and row["kcal100"] >= 300 and row["id"][:1] not in "NPOQz"


def cooked_weight_changes(recipes, nutrients):
    # Recipes whose servings are the raw ingredient weight divided by the shop portion (「不含湯水」 rule), without dry
    # staples (rice, noodles, flour grow when cooked): {recipe id: (raw g, cooked g, factor, kcal change)}.
    changes = {}
    for recipe in recipes:
        if uses_reference(recipe) or not any(RAW_WEIGHT_RULE in note for note in recipe.get("adjustments", [])):
            continue
        rows = [row for row in ingredient_rows(recipe, nutrients) if row["id"] != "water"]
        if not rows or any(dry_staple(row) for row in rows):
            continue
        raw = sum(row["grams"] for row in rows)
        cooked = sum(row["grams"] * YIELD.get(row["id"][:1], 1.0) for row in rows)
        if cooked <= 0 or cooked >= raw * 0.98:
            continue
        factor = raw / cooked
        changes[recipe["id"]] = (raw, cooked, factor, recipe["nutrition"]["kcal"] * (factor - 1))
    return changes


def serving_grams(recipe):
    # The weight a portion is compared with: without water for the 「不含湯水」 rule and for solid food, with the
    # water (soup, syrup, tea) for drinks and soups that were divided by a bowl or a cup.
    if RAW_WEIGHT_RULE in "".join(recipe.get("adjustments", [])) or recipe["portion_rule"]["category"] not in LIQUID:
        return solid_grams(recipe)
    return sum(per_serving(recipe, item) for item in recipe["ingredients"])


def small_servings(recipes, nutrients, limit=0.8):
    # Recipes whose weight per serving is well below the portion they were scaled to. Recipes with dry rice,
    # noodles or flour are left out: those grow when cooked, so a raw weight below the portion is expected.
    rows = []
    for recipe in recipes:
        if uses_reference(recipe) or any(dry_staple(row) for row in ingredient_rows(recipe, nutrients)):
            continue
        ratio = serving_grams(recipe) / portion(recipe)
        if ratio < limit:
            rows.append((recipe, serving_grams(recipe), ratio))
    return sorted(rows, key=lambda row: row[2])


def staple_mismatches(recipes, nutrients):
    # Rice, noodles and flour whose sample (dry or cooked) disagrees with how the source recipe wrote it.
    found, checked = [], 0
    for recipe in recipes:
        for row in ingredient_rows(recipe, nutrients):
            staple = dry_staple(row) or re.search(r"飯|麵|米粉|粄條|冬粉|米苔目", row["sample"])
            if not staple:
                continue
            checked += 1
            dry_sample = row["kcal100"] >= 250
            if dry_sample and COOKED_TEXT.search(row["text"]) and not DRY_TEXT.search(row["text"]):
                found.append((recipe, row, "原文是熟的，樣品是乾的"))
            elif not dry_sample and DRY_TEXT.search(row["text"]) and "濕" not in row["text"]:
                found.append((recipe, row, "原文是乾的，樣品是熟的"))
    return found, checked


def comparisons(recipes, references):
    # The dishes of the references next to the public numbers. 「previous」 of the references holds what the site
    # showed before the last fix ({"date": ..., "kcal": {recipe id: kcal}}), for the before and after columns.
    by_id = {recipe["id"]: recipe for recipe in recipes}
    previous = (references.get("previous") or {}).get("kcal", {})
    rows = []
    for entry in references["dishes"]:
        recipe = by_id.get(entry["id"])
        if recipe is None:
            continue
        shown = recipe["nutrition"]["kcal"]
        grams = portion(recipe)
        if "kcal" in entry:
            reference = before_reference = entry["kcal"]
        else:
            # A reference per 100 g follows the portion, which may have changed since the previous numbers.
            reference = entry["kcal_per_100g"] * grams / 100
            before_reference = entry["kcal_per_100g"] * (references.get("previous") or {}).get("grams", {}).get(entry["id"], grams) / 100
        before = previous.get(entry["id"])
        rows.append({"recipe": recipe, "grams": grams, "shown": shown, "ingredients": recipe["nutrition_ingredients"]["kcal"],
                     "reference": reference, "gap": (shown - reference) / reference, "entry": entry, "before": before,
                     "before_gap": (before - before_reference) / before_reference if before is not None else None})
    return rows


# ---------- report ----------

def number(value, digits=0):
    return f"{value:,.{digits}f}"


def signed(value):
    return f"{value:+.0f}"


def percent(value):
    return f"{value:+.0%}"


def change_summary(deltas):
    values = sorted(deltas)
    return (f"{len(values)} 道", f"中位數 {signed(statistics.median(values))} kcal",
            f"{signed(values[0])}～{signed(values[-1])} kcal") if values else ("0 道", "—", "—")


def render(recipes, nutrients, references, today=None):
    today = today or datetime.date.today().isoformat()
    substitutes = references.get("substitutes", {})
    sample_notes = references.get("tfda_sample_notes", {})
    by_id = {recipe["id"]: recipe for recipe in recipes}
    reference_count = sum(uses_reference(recipe) for recipe in recipes)
    kcal = [recipe["nutrition"]["kcal"] for recipe in recipes]

    zero = zero_mappings(recipes, nutrients, substitutes)
    samples = sample_changes(recipes, nutrients, substitutes)
    oil = oil_changes(recipes, nutrients)
    implied = implied_oil(recipes, nutrients, oil)
    fixed_oil = added_oil(recipes)
    previous = references.get("previous") or {}
    decisions = references.get("decisions") or []
    cooked = cooked_weight_changes(recipes, nutrients)
    small = small_servings(recipes, nutrients)
    mismatches, staples_checked = staple_mismatches(recipes, nutrients)
    compared = comparisons(recipes, references)

    # Change of the shown calories per fix (ingredient fixes do not change dishes shown with a finished-dish sample).
    zero_delta, sample_delta = {}, {}
    for row in zero:
        if row["delta"] and not uses_reference(row["recipe"]):
            zero_delta[row["recipe"]["id"]] = zero_delta.get(row["recipe"]["id"], 0) + row["delta"]
    for recipe_id, rows in samples.items():
        stated = [row for row in rows if row["stated"]]
        if stated and not uses_reference(by_id[recipe_id]):
            sample_delta[recipe_id] = sum(row["delta"] for row in stated)
    oil_delta = {recipe_id: value[2] for recipe_id, value in oil.items() if not uses_reference(by_id[recipe_id])}
    cooked_delta = {recipe_id: value[3] for recipe_id, value in cooked.items()}
    combined = {recipe["id"]: recipe["nutrition"]["kcal"] + sum(fix.get(recipe["id"], 0) for fix in
                                                                 (zero_delta, sample_delta, oil_delta, cooked_delta))
                for recipe in recipes}

    lowest = sorted(recipes, key=lambda recipe: recipe["nutrition"]["kcal"])[:LOWEST]
    big_gaps = [row for row in compared if abs(row["gap"]) > GAP]
    lines = [
        "# 熱量檢查報告", "",
        f"產生日期：{today}。指令：`py tools/calorie_audit.py`。這份報告只做分析，沒有修改任何熱量、營養資料或計算程式；"
        "表中「修正後」都是估計值，用來決定要改哪些。",
        f"營養資料：{references['tfda']['name']}，{references['tfda']['version']}（{references['tfda']['url']}）。", "",
        "## 重點", "",
        f"- {len(recipes)} 道菜每份熱量中位數 {number(statistics.median(kcal))} kcal；{sum(1 for value in kcal if value < 150)} 道低於 150 kcal，"
        f"多半是炒青菜、蛤蜊、清湯和無糖飲料。",
        f"- **漏掉油**：{len(fixed_oil)} 道菜已經補上步驟有用、原食譜沒寫用量的油；還有 {len(oil)} 道菜的步驟有用油，食材卻沒有油"
        + (f"（{'、'.join(by_id[key]['title'] for key in oil)}）" if 0 < len(oil) <= 5 else "")
        + f"。另有 {len(implied)} 道只寫「炒、煎」、沒有提到油，列在 3.3 供確認。",
        f"- **生重與熟重**：{len(cooked)} 道菜（多為菜餚、湯品）用生食材重量除以店家一份的重量來決定份數，"
        "但店家份量是煮好端上桌的重量；肉、菜煮過會縮水，所以份數偏多、每份熱量偏低。",
        f"- **樣品可能不對**：{'、'.join(sorted({row['name'] for rows in samples.values() for row in rows})) or '沒有'}，"
        f"{len(sample_delta)} 道菜的原食譜有寫重量、可以確定會變多，另 {len(samples) - len(sample_delta)} 道需要確認；"
        f"另有 {len({row['recipe']['id'] for row in zero})} 道菜用到熱量當成 0 的食材（多是米酒，還有吉利丁等），影響通常很小。",
        f"- 用食藥署成品樣本的 {reference_count} 道菜裡，有樣本本身就不含部分內容：蚵仔煎（不含醬料）、肉圓（未炸、不含醬料）；珍珠奶茶的樣本不含珍珠，"
        "是否另外加上粉圓見第 4 節的計算方式。",
        f"- 沒有發現乾米、乾麵用熟重計算的問題：{staples_checked} 筆主食食材的乾／熟樣品都和原食譜寫法一致"
        + (f"（只有 {len(mismatches)} 筆需要確認）。" if mismatches else "。"),
        f"- 10 道常見小吃和公開數字比較，差距 {number(min(row['gap'] for row in compared) * 100)}% 到 {percent(max(row['gap'] for row in compared))}，"
        f"並不是全部偏低：{'、'.join(row['recipe']['title'] for row in compared if row['gap'] < -GAP) or '沒有'}偏低超過 30%，"
        f"{'、'.join(row['recipe']['title'] for row in compared if row['gap'] > GAP) or '沒有'}偏高超過 30%。" if compared else "",
        "",
        "## 1. 目前熱量怎麼算", "",
        f"- 食材加總（{len(recipes) - reference_count} 道）：每樣食材的克數 × 食藥署樣品每 100 g 熱量 ÷ 100，全部加總後除以份數。",
        f"- 成品樣本（{reference_count} 道）：食藥署有市售成品的菜，用「成品樣本每 100 g 熱量 × 店家一份重量」，食材加總只在詳情頁參考。",
        "- 份數：依類別取店家常見一份（飲料 700 g、飯麵主食 450 g、湯麵 600 g、小吃 220 g、菜餚 250 g 等），"
        "多數食譜用食材重量（不含湯水）除以這個重量得到份數；油炸料理計入食材重量 12% 的吸油。",
        "",
        f"## 2. 每份熱量最低的 {LOWEST} 道菜", "",
        "| 排名 | 料理 | 類別 | 店家一份 | 每份食材重量（不含水） | 每份熱量 | 計算方式 | 份數 |",
        "| ---: | --- | --- | ---: | ---: | ---: | --- | ---: |",
    ]
    for rank, recipe in enumerate(lowest, start=1):
        category = CATEGORY_LABELS.get(recipe["portion_rule"]["category"], recipe["portion_rule"]["category"])
        lines.append(f"| {rank} | {recipe['title']} | {category} | {number(portion(recipe))} g | {number(solid_grams(recipe))} g | "
                     f"{number(recipe['nutrition']['kcal'])} kcal | {method(recipe)} | {recipe['servings']} |")
    lines += ["", "每道菜每一份的食材（克數已除以份數；「每份 kcal」= 克數 × 每 100 g 熱量 ÷ 100）：", ""]
    for rank, recipe in enumerate(lowest, start=1):
        lines += [f"### 2.{rank} {recipe['title']}（{number(recipe['nutrition']['kcal'])} kcal，{method(recipe)}）", "",
                  "| 食材 | 每份克數 | 食藥署樣品 | 整合編號 | 每 100 g 熱量 | 每份 kcal |", "| --- | ---: | --- | --- | ---: | ---: |"]
        rows = ingredient_rows(recipe, nutrients)
        for row in rows:
            identifier = "—" if row["id"].startswith("zero:") or row["id"] == "water" else row["id"]
            lines.append(f"| {row['name']} | {number(row['grams'], 1)} | {row['sample']} | {identifier} | {number(row['kcal100'])} | "
                         f"{number(row['kcal'], 1)} |")
        lines.append(f"| **合計** | **{number(sum(row['grams'] for row in rows), 1)}** | | | | **{number(sum(row['kcal'] for row in rows), 1)}** |")
        notes = []
        if recipe["id"] in oil:
            kind, grams, delta, text = oil[recipe["id"]]
            notes.append(f"{kind}（步驟：「{text}」）；每份補 {number(grams)} g 油約 {signed(delta)} kcal")
        if recipe["id"] in cooked:
            raw, done, factor, delta = cooked[recipe["id"]]
            notes.append(f"份數用生重計算：每份生重 {number(raw)} g，煮熟約 {number(done)} g；改用熟重換算約 {signed(delta)} kcal")
        for row in samples.get(recipe["id"], []):
            notes.append(f"{row['name']} 的樣品可能不對（{row['substitute']['why']}），約 {signed(row['delta'])} kcal"
                         + ("" if row["stated"] else "（原文沒有寫重量，需要確認）"))
        for row in zero:
            if row["recipe"] is recipe and row["substitute"]:
                notes.append(f"{row['name']} 目前算 0 kcal；改用 {row['substitute']['sample']} 約 {signed(row['delta'])} kcal")
        if notes:
            lines += [""] + [f"- {note}" for note in notes]
        lines.append("")

    lines += ["## 3. 問題檢查", "", "### 3.1 營養對應不到、當成 0 kcal 的食材", "",
              "每樣食材都有對應的營養資料（沒有缺漏，否則網站無法載入）。下列食材對應到 0 kcal 的替代項目（不含水）：", "",
              "| 食材 | 目前對應 | 用到的菜（每份克數） | 建議樣品 | 每份熱量會增加 |", "| --- | --- | --- | --- | ---: |"]
    uncertain = references.get("uncertain_zero", {})
    grouped = {}
    for row in zero:
        grouped.setdefault((row["name"], row["sample"]), []).append(row)
    for (name, sample), rows in sorted(grouped.items(), key=lambda pair: -max(row["delta"] for row in pair[1])):
        dishes = "、".join(f"{row['recipe']['title']} {number(row['grams'], 1)} g" for row in rows[:6]) + ("…" if len(rows) > 6 else "")
        substitute = rows[0]["substitute"]
        if substitute:
            low, high = min(row["delta"] for row in rows), max(row["delta"] for row in rows)
            increase = f"{number(low, 1)} kcal" if abs(high - low) < 0.05 else f"{number(low, 1)}～{number(high, 1)} kcal"
            advice = f"{substitute['sample']}：{substitute['why']}"
        elif name in uncertain:
            increase, advice = "不確定", uncertain[name]
        else:
            increase, advice = "0（合理）", "不吃進去或熱量極低（茶葉、冰塊、香料、膨鬆劑、中藥材）"
        lines.append(f"| {name} | {sample} | {dishes} | {advice} | {increase} |")

    lines += ["", "### 3.2 生重和熟重", "",
              f"- 主食：檢查 {staples_checked} 筆米、麵、米粉、粉類食材，乾的原料（白米、乾麵條、麵粉）都對應乾樣品，"
              "原文寫「熟白飯、煮好的米飯」的都對應熟白飯，"
              + ("沒有發現乾熟搞混。" if not mismatches else f"有 {len(mismatches)} 筆需要確認："), ""]
    for recipe, row, reason in mismatches[:20]:
        lines.append(f"  - {recipe['title']}：{row['name']}「{row['text']}」→ {row['sample']}（{reason}）")
    lines += [f"- 份數：{len(cooked)} 道菜的份數是「生食材重量（不含湯水）÷ 店家一份重量」，但店家一份是煮好的重量。"
              "以下用假設的熟成率估計改用熟重換算的影響（"
              + "、".join(f"{GROUP_NAMES[key]} ×{value}" for key, value in YIELD.items()) + "，其他食材不變；含乾米、乾麵、麵粉的菜不估）：", "",
              "| 料理 | 類別 | 每份生重 | 煮熟約 | 份數會變成原本的 | 目前每份 | 改用熟重後約 |", "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    for recipe_id, (raw, done, factor, delta) in sorted(cooked.items(), key=lambda pair: -pair[1][3])[:25]:
        recipe = by_id[recipe_id]
        lines.append(f"| {recipe['title']} | {CATEGORY_LABELS.get(recipe['portion_rule']['category'])} | {number(raw)} g | {number(done)} g | "
                     f"{1 / factor:.2f} | {number(recipe['nutrition']['kcal'])} | {number(recipe['nutrition']['kcal'] + delta)} |")
    if len(cooked) > 25:
        lines.append(f"| …另有 {len(cooked) - 25} 道 | | | | | | |")

    lines += ["", "### 3.3 漏掉油和醬汁", "",
              f"已經補上油的有 {len(fixed_oil)} 道（詳情頁的「份量調整」有註明）。"
              f"步驟寫了「熱油、放油、爆香」或是油炸，食材卻還沒有油（或油炸沒算 12% 吸油）的菜，共 {len(oil)} 道。"
              f"估計：炒、煎每份補 {STEP_OIL} g 油（約 2 茶匙，{number(STEP_OIL * OIL_KCAL / 100)} kcal）；湯類爆香 {SOUP_OIL} g；油炸補到食材重量的 12%；"
              f"抹油的模具每份 {GREASE_OIL} g。", "",
              "| 料理 | 問題 | 步驟原文 | 每份補油 | 目前每份 | 補油後約 |", "| --- | --- | --- | ---: | ---: | ---: |"]
    for recipe_id, (kind, grams, delta, text) in sorted(oil.items(), key=lambda pair: by_id[pair[0]]["nutrition"]["kcal"]):
        recipe = by_id[recipe_id]
        after = "不變（顯示值用成品樣本）" if uses_reference(recipe) else number(recipe["nutrition"]["kcal"] + delta)
        lines.append(f"| {recipe['title']} | {kind} | 「{text}」 | {number(grams, 1)} g | {number(recipe['nutrition']['kcal'])} | {after} |")
    if implied:
        lines += ["", f"步驟只寫「炒、煎」、沒有提到油，食材也沒有油的菜（{len(implied)} 道，可能是乾鍋或用食材本身的油脂，沒有補油，供確認）：", ""]
        lines += [f"- {recipe['title']}（{number(recipe['nutrition']['kcal'])} kcal）：「{sentence}」" for recipe, sentence in implied]
    lines += ["", "醬汁：食材加總的菜大多有列醬料；用成品樣本的菜裡，下列樣本本身不含醬料或部分內容（食藥署樣品說明）：", ""]
    for recipe in recipes:
        reference = recipe.get("nutrition_reference")
        if reference:
            for part in reference["items"]:
                if part["nutrient_id"] in sample_notes:
                    lines.append(f"- {recipe['title']}（{method(recipe)} = {number(recipe['nutrition']['kcal'])} kcal）："
                                 f"{sample_notes[part['nutrient_id']]}；食材加總為 {number(recipe['nutrition_ingredients']['kcal'])} kcal。")

    lines += ["", "### 3.4 份數除太多", "",
              "店家一份是決定份數的基準，所以多數菜每份食材重量就等於一份重量。下列菜每份食材不到一份重量的 80%"
              "（固體食物不算水，飲料和湯品連水一起算；含乾米、乾麵、麵粉的菜煮過會變重，不列入）。"
              "飲料、甜湯多半是原食譜沒有寫加多少水，熱量不受影響；其他菜是份數換算偏多，每份熱量可能偏低：", "",
              "| 料理 | 類別 | 店家一份 | 每份食材 | 比例 | 份數 | 每份熱量 |", "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    for recipe, grams, ratio in small[:25]:
        lines.append(f"| {recipe['title']} | {CATEGORY_LABELS.get(recipe['portion_rule']['category'])} | {number(portion(recipe))} g | "
                     f"{number(grams)} g | {ratio:.0%} | {recipe['servings']} | {number(recipe['nutrition']['kcal'])} |")
    if "fried-chicken-cutlet" in by_id:
        chicken = by_id["fried-chicken-cutlet"]
        meat = next((row for row in ingredient_rows(chicken, nutrients) if "雞" in row["name"]), None)
        if meat:
            lines += ["", f"另外，雞排的份數依小吃 {number(portion(chicken))} g 換算成 {chicken['servings']} 份，每份雞肉只有 "
                          f"{number(meat['grams'])} g（原食譜一塊雞胸分成兩份），比夜市一片雞排小。"]

    lines += ["", "### 3.5 對應到錯的樣品", "",
              "食材名稱是炸過、含油或乾貨，對應的卻是生鮮或泡過水的樣品：", "",
              "| 料理 | 食材 | 原食譜寫法 | 每份克數 | 目前樣品（每 100 g） | 建議樣品（每 100 g） | 每份熱量會增加 |",
              "| --- | --- | --- | ---: | --- | --- | ---: |"]
    for recipe_id, rows in sorted(samples.items(), key=lambda pair: -sum(row["delta"] for row in pair[1])):
        for row in rows:
            note = "（顯示值用成品樣本，不變）" if uses_reference(by_id[recipe_id]) else ""
            if not row["stated"]:
                note += "（原文沒有寫重量：克數可能已是泡發或新鮮的重量，需要確認）"
            lines.append(f"| {by_id[recipe_id]['title']} | {row['name']} | 「{row['text']}」 | {number(row['grams'], 1)} | "
                         f"{row['sample']} {number(row['kcal100'])} kcal | {row['substitute']['sample']} {number(row['substitute']['kcal'])} kcal | "
                         f"{signed(row['delta'])} kcal{note} |")
    lines += ["", "說明：" + "；".join(sorted({f"{name}：{value['why']}" for name, value in substitutes.items()
                                             if any(row['name'] == name for rows in samples.values() for row in rows)}))]

    lines += ["", "## 4. 10 道常見小吃與公開資料比較", "",
              "差距 = （本專案每份熱量 − 參考值）÷ 參考值。參考值除了小籠包是食藥署成品樣本以外，都是營養師估算的公開數字（媒體報導），"
              "份量定義不完全相同，只能看大致方向。", "",
              "| 料理 | 本專案一份重量 | 修正前每份 | 本專案每份熱量 | 計算方式 | 食材加總 | 參考值 | 參考份量 | 參考來源 | 修正前差距 | 差距 |",
              "| --- | ---: | ---: | ---: | --- | ---: | ---: | --- | --- | ---: | ---: |"]
    for row in compared:
        entry = row["entry"]
        source = f"[{entry['source']}，{entry['publisher']} {entry['date']}]({entry['url']})"
        lines.append(f"| {row['recipe']['title']} | {number(row['grams'])} g | "
                     f"{'—' if row['before'] is None else number(row['before']) + ' kcal'} | {number(row['shown'])} kcal | {method(row['recipe'])} | "
                     f"{number(row['ingredients'])} kcal | {number(row['reference'])} kcal | {entry['portion']} | {source} | "
                     f"{'—' if row['before_gap'] is None else percent(row['before_gap'])} | {percent(row['gap'])} |")
    paired = [row for row in compared if row["before_gap"] is not None]
    if paired:
        old = statistics.mean(abs(row["before_gap"]) for row in paired)
        new = statistics.mean(abs(row["gap"]) for row in paired)
        lines += ["", f"「修正前」是 {previous.get('date', '')} 修正以前網站顯示的數字。{len(paired)} 道的平均差距（絕對值）：修正前 {old:.1%}，現在 {new:.1%}。"]
    notes = [row for row in compared if row["entry"].get("note")]
    if notes:
        lines += ["", "差距的可能原因：", ""]
        lines += [f"- **{row['recipe']['title']}（{percent(row['gap'])}）**：{row['entry']['note']}" for row in notes]
    if big_gaps:
        lines += ["", f"差距超過 30% 的有：{'、'.join(row['recipe']['title'] for row in big_gaps)}。"]
    if any(row["entry"].get("derived") for row in compared):
        lines.append("豆花的參考值是同一篇文章分項熱量相加（純豆花 200 g＋一碗糖水＋一份花生仁），不是文章直接給的一碗數字。")

    def category_rows(values):
        table = {}
        for recipe in recipes:
            table.setdefault(recipe["portion_rule"]["category"], []).append(values[recipe["id"]])
        return {key: statistics.median(value) for key, value in table.items()}

    before = category_rows({recipe["id"]: recipe["nutrition"]["kcal"] for recipe in recipes})
    after = category_rows(combined)
    fixes = [
        ("A. 補上步驟有用的油（炒、煎每份 10 g；油炸補到 12% 吸油）", oil_delta,
         "原食譜的「適量油」沒有換算。"),
        ("B. 份數改用熟重換算（假設的熟成率）", cooked_delta,
         "熟成率是假設值；也可以改成把店家一份定義為「生食材重量」，就不用改數字，只改說明。"),
        ("C. 換成正確的樣品（只算原食譜有寫重量的）", sample_delta,
         "乾魷魚、乾辣椒是由生鮮樣品換算的估計值。"),
        ("D. 熱量當成 0 的食材改用真實樣品（米酒等酒類、吉利丁）", zero_delta,
         "米酒等酒類是上限（煮過酒精會揮發），可以維持 0 並在說明寫清楚；吉利丁可以直接換。"),
    ]
    lines += ["", "## 5. 修正方式與決定", "",
              *([f"- **{entry['fix']}**：{entry['decision']}" for entry in decisions] + ([""] if decisions else [])),
              "下表是以目前資料再算一次、還沒有套用的部分。",
              "下表只計算網站顯示值會變的菜（用成品樣本的菜，食材修正只影響食材加總）。", "",
              "| 修正 | 影響 | 每份熱量變化 | 範圍 | 例子（目前 → 修正後） | 說明 |", "| --- | ---: | ---: | --- | --- | --- |"]
    for name, deltas, note in fixes:
        count, median, spread = change_summary(deltas.values())
        examples = "、".join(f"{by_id[key]['title']} {number(by_id[key]['nutrition']['kcal'])}→{number(by_id[key]['nutrition']['kcal'] + value)}"
                            for key, value in sorted(deltas.items(), key=lambda pair: -pair[1])[:3])
        lines.append(f"| {name} | {count} | {median} | {spread} | {examples or '—'} | {note} |")
    lines += [
        "| E. 成品樣本缺的部分另外加（蚵仔煎和肉圓加醬料） | 2 道 | 依份量而定 | — | — | 要先決定醬料的份量。 |",
        "| F. 檢查份量偏大的菜（大腸包小腸一份 400 g、滷肉飯一碗白飯 200 g） | 2 道 | 會變少 | — | — | "
        "和公開數字比偏高 30% 以上，主要是份量比一般小份大。 |",
        "",
        "A～D 全部採用時，各類別每份熱量中位數的變化（估計）：", "",
        "| 類別 | 道數 | 目前中位數 | A～D 都改後 |", "| --- | ---: | ---: | ---: |"]
    counts = {}
    for recipe in recipes:
        counts[recipe["portion_rule"]["category"]] = counts.get(recipe["portion_rule"]["category"], 0) + 1
    for key in sorted(before, key=lambda key: -counts[key]):
        lines.append(f"| {CATEGORY_LABELS.get(key, key)} | {counts[key]} | {number(before[key])} kcal | {number(after[key])} kcal |")
    lines += ["", "## 附註", "",
              "- 熟成率（煮熟重量 ÷ 生重）是假設值：肉類約 0.65～0.75 參考 USDA Table of Cooking Yields for Meat and Poultry；"
              "蔬菜、菇類參考 Bognár (2002) Tables on weight yield of food and retention factors of food constituents。",
              "- 補油的克數（每份 10 g，湯類 5 g）是假設值，每多或少 5 g 約差 44 kcal。",
              "- 公開數字多為營養師估算，各來源份量不同；正式報告引用時請註明來源與日期。",
              "- 這份報告由 `py tools/calorie_audit.py` 產生，修正資料後重新執行即可更新。", ""]
    return "\n".join(line for line in lines if line is not None)


def main(argv=None):
    parser = argparse.ArgumentParser(description="熱量檢查（只分析，不修改資料）")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--references", type=Path, default=None, help="參考資料（預設 data/calorie_references.json）")
    args = parser.parse_args(argv)
    recipes = catalog.load_catalog()["recipes"]
    nutrients = json.loads((catalog.DATA / "nutrients.json").read_text(encoding="utf-8"))
    references = json.loads((args.references or catalog.DATA / "calorie_references.json").read_text(encoding="utf-8"))
    text = render(recipes, nutrients, references)
    args.output.write_text(text, encoding="utf-8")
    print(f"已寫入 {args.output.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
