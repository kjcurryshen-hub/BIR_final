# List the recipes that are not the plain, most common Taiwanese version of the dish.
#
#   py tools/flavor_review.py    # writes docs/recipe_flavor_review.md, data/catalog.json is not changed
#
# data/flavor_proposals.json holds the result of reading all recipes one by one. Per dish:
#   level          主要 (the main ingredients are of another version) or 次要 (one or two ingredients)
#   problem        what does not fit
#   remove         ingredients to take out
#   set            {ingredient: [grams per serving, nutrient id]}, new ones or a new amount
#   scale          optional, multiplies the grams of the ingredients that stay (one serving was too large)
#   tags, description, add_terms, remove_terms, remove_visual   optional changes of the text and tags
# Calories are computed here from data/nutrients.json, the same way as for the site.

import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from catalog import DATA, load_catalog  # noqa: E402

PROPOSALS = DATA / "flavor_proposals.json"
REPORT = ROOT / "docs" / "recipe_flavor_review.md"
SEAFOOD = re.compile(r"蝦|魚|蛤|蚵|魷|花枝|中卷|鎖管|干貝|瑤柱|蟹|海參|鮑(?!菇)|海鮮醬")
TRACE_PERCENT = 10
# Words in the keywords whose food is not in the recipe, for dishes that need no other change.
KEYWORD_GAPS = (
    ("沙茶牛肉", "空心菜"), ("佛跳牆", "芋頭"), ("鴨血", "凍豆腐"), ("魚丸湯", "芹菜"), ("炸排骨", "地瓜粉（食譜用太白粉）"),
    ("獅子頭", "大白菜（食譜寫青菜）"), ("月餅", "鹹蛋黃"), ("豬腳麵線", "滷蛋"), ("大腸包小腸", "小黃瓜"), ("油飯", "蝦米"),
    ("臭臭鍋", "鴨血、酸白菜"), ("甜不辣", "蘿蔔"), ("回鍋肉", "高麗菜"), ("炸醬麵", "小黃瓜"), ("芒果冰", "冰淇淋"),
    ("豆花", "粉圓"), ("蒜炒花椰菜", "綠色花椰菜（食譜用白花椰菜）"),
)


# ---------- calculation ----------

def per_serving(recipe):
    # [(name, grams per serving, nutrient id)] of the recipe as it is now.
    return [(item["name"], item["grams"] / recipe["servings"], item["nutrient_id"]) for item in recipe["ingredients"]]


def proposed(recipe, change):
    # The same list after the proposal. Unknown names in "remove" are an error, so a typing mistake cannot hide.
    now = per_serving(recipe)
    missing = set(change["remove"]) - {name for name, _, _ in now}
    if missing:
        raise ValueError(f"{recipe['title']}: {sorted(missing)} not in the recipe")
    scale = change.get("scale", 1)
    result = [(name, change["set"][name][0] if name in change["set"] else grams * scale, nutrient)
              for name, grams, nutrient in now if name not in change["remove"]]
    known = {name for name, _, _ in result}
    return result + [(name, grams, nutrient) for name, (grams, nutrient) in change["set"].items() if name not in known]


def kcal(items, nutrients):
    return sum(nutrients[nutrient]["per_100g"]["kcal"] * grams / 100 for _, grams, nutrient in items)


def trace_seafood(recipe):
    # Seafood ingredients of a dish tagged 海鮮, when together they are a small part of its weight.
    items = [item for item in per_serving(recipe) if item[2] != "water"]
    found = [(name, grams) for name, grams, _ in items if SEAFOOD.search(name)]
    share = 100 * sum(grams for _, grams in found) / (sum(grams for _, grams, _ in items) or 1)
    return (found, share) if "海鮮" in recipe["tags"] and found and share < TRACE_PERCENT else None


# ---------- report ----------

def grams_text(items):
    return "、".join(f"{name} {grams:.1f}".removesuffix(".0") if grams < 10 else f"{name} {grams:.0f}"
                    for name, grams, nutrient in items if nutrient != "water" and grams >= 0.05)


def calorie_text(recipe, before, after):
    if recipe.get("nutrition_reference"):
        return f"食材加總 {before:.0f} → {after:.0f} kcal；網站顯示 {recipe['nutrition']['kcal']:.0f} kcal 用食藥署成品樣本，不會變"
    return f"{before:.0f} → {after:.0f} kcal（{after - before:+.0f}）"


def changes_text(recipe, change):
    parts = []
    if "tags" in change:
        parts.append(f"標籤 {'、'.join(recipe['tags']) or '（無）'} → {'、'.join(change['tags']) or '（無）'}")
    for key, label in (("add_terms", "加搜尋詞"), ("remove_terms", "刪搜尋詞"), ("remove_visual", "刪外觀詞")):
        if change.get(key):
            parts.append(f"{label} {'、'.join(change[key])}")
    if "description" in change:
        parts.append(f"描述改成「{change['description']}」")
    return "；".join(parts)


def report(recipes, proposals, nutrients):
    by_id = {recipe["id"]: recipe for recipe in recipes}
    rows = []
    for number, (recipe_id, change) in enumerate(proposals.items(), 1):
        recipe = by_id[recipe_id]
        before, after = per_serving(recipe), proposed(recipe, change)
        rows.append((number, recipe, change, before, after, kcal(before, nutrients), kcal(after, nutrients)))
    main = [row for row in rows if row[2]["level"] == "主要"]
    minor = [row for row in rows if row[2]["level"] != "主要"]
    shown = [row for row in rows if not row[1].get("nutrition_reference")]
    big = [row for row in shown if abs(row[6] - row[5]) >= 100]
    fine = [recipe for recipe in recipes if recipe["id"] not in proposals]

    lines = [
        "# 食譜「原味」檢查", "",
        f"產生日期：{date.today():%Y-%m-%d}。指令：`py tools/flavor_review.py`。這份只是清單，**還沒有改任何食譜**，等確認後才改。", "",
        f"{len(recipes)} 道食譜逐道看過：**{len(main)} 道主要食材就不是原味**，{len(minor)} 道只有一兩樣配料或調味不合，"
        f"{len(fine)} 道不用改。", "",
        "## 怎麼回覆", "",
        "每道菜有編號。可以回「全部照建議改」，或「除了第 5、12 道，其他都改」，也可以直接寫某一道要改成什麼。", "",
        "- 克數都是**一份**的生重（不含水），是依台灣常見做法估的，不是來自某一份食譜，請用你們的經驗看合不合理。",
        "- 熱量用同一份食藥署資料、同一個算法重算，計算方式沒有改。",
        "- 改的時候份數、每 100 g、三大營養素會一起重算，並在 CHANGES.md 逐道寫「修改前 → 修改後」；做法步驟也要跟著改，"
        "不然會和食材對不上。",
        "- 原食譜的來源連結會保留，並註明「配料依台灣原味調整」。", "",
        "## 1. 總表", "",
        "| 編號 | 料理 | 程度 | 每份熱量 現在 → 建議 | 問題 |", "| ---: | --- | --- | --- | --- |",
    ]
    for number, recipe, change, _, _, before, after in rows:
        value = f"{before:.0f} → {after:.0f}"
        if recipe.get("nutrition_reference"):
            value = f"{recipe['nutrition']['kcal']:.0f}（不變，成品樣本）"
        lines.append(f"| {number} | {recipe['title']} | {change['level']} | {value} | {change['problem']} |")
    lines += ["", f"網站顯示的熱量會變動 100 kcal 以上的有 {len(big)} 道："
              + "、".join(f"{row[1]['title']} {row[6] - row[5]:+.0f}" for row in sorted(big, key=lambda row: row[6] - row[5])) + "。"]

    for title, group in (("## 2. 主要食材不是原味", main), ("## 3. 一兩樣配料或調味不是原味", minor)):
        lines += ["", title]
        for number, recipe, change, before_items, after_items, before, after in group:
            lines += ["", f"### {number}. {recipe['title']}", "",
                      f"- 問題：{change['problem']}。",
                      f"- 目前食材（每份 g）：{grams_text(before_items)}",
                      f"- 建議食材（每份 g）：{grams_text(after_items)}",
                      f"- 熱量：{calorie_text(recipe, before, after)}"]
            text = changes_text(recipe, change)
            if text:
                lines.append(f"- 文字和標籤：{text}")

    lines += ["", "## 4. 標籤和關鍵字", "",
              "### 4.1 「海鮮」標籤只來自少量調味", "",
              f"下面的菜有「海鮮」標籤，但海鮮食材不到重量的 {TRACE_PERCENT}%。搜尋「海鮮」時會多加 0.05 分，所以蒙古烤肉、碗粿會排到前面。", "",
              "| 料理 | 海鮮食材（每份 g） | 占重量 | 建議 |", "| --- | --- | ---: | --- |"]
    for recipe in recipes:
        trace = trace_seafood(recipe)
        if trace:
            if recipe["id"] in proposals and "海鮮" not in proposals[recipe["id"]].get("tags", recipe["tags"]):
                advice = "依第 2、3 節改食材後拿掉"
            else:
                advice = "改成「含海鮮調味」"
            found = "、".join(f"{name} {grams:.1f}" for name, grams in trace[0])
            lines.append(f"| {recipe['title']} | {found} | {trace[1]:.0f}% | {advice} |")
    lines += ["",
              "建議規則：「海鮮」標籤只給海鮮是主料的菜；只有蝦米、柴魚、沙茶醬的，另外記「含海鮮調味」。"
              "這樣搜尋「海鮮」不會出現它們，搜尋「不要海鮮」（過敏）時仍然會排除。豬肉、牛肉、雞肉也可以用同一個規則。", "",
              "### 4.2 其他標籤問題", "",
              "- 炸魚皮、炸香菇、炸蝦、炸豆腐的裹粉有蛋，陽春麵目前有荷包蛋，都沒有「蛋」標籤。標籤只看主料的話不用加，對蛋過敏的人則需要。",
              "- 鴨賞有「豬肉」標籤，但食材沒有豬肉；鴨血沒有任何肉類標籤；燒餅油條用豬油但沒有標示。",
              "- 蚵仔麵線的「雞肉」標籤只來自湯底的雞骨，佛跳牆的「牛肉」只來自少量牛筋。",
              "- 主要食材清單有兩道和食材對不上：豬腳麵線寫「乾麵條」、太陽餅寫「豆皮」。", "",
              "### 4.3 關鍵字有寫、食譜沒有的食材", "",
              "第 2、3 節的建議已經補上大部分（例如臭豆腐的泡菜、乾麵的肉燥）。下面這些菜的食譜本身沒問題，只有關鍵字對不上，"
              "可以刪關鍵字，也可以把食材補進食譜；**建議刪關鍵字**，不動食譜和熱量。", "",
              "| 料理 | 關鍵字提到、食譜沒有 |", "| --- | --- |"]
    lines += [f"| {title} | {words} |" for title, words in KEYWORD_GAPS]
    lines += ["", "### 4.4 米苔目和「海鮮」", "",
              "最早的版本（commit 01d2cb6）米苔目的食譜是錯的：去骨雞腿排 400 g、蛤蜊 300 g，標籤有「海鮮」，所以搜尋「海鮮」會排很前面。"
              "V3.1 已經換掉，現在的資料沒有海鮮詞；語意排名在「海鮮」是第 33 名，在「有海鮮的小吃」是第 25 名（共 211 道）。"
              "但現在的食譜仍有豬肉絲、鴻禧菇和雞蛋，不是肉燥、韭菜、豆芽，所以列在第 2 節。", "",
              "## 5. 另外要確認的一件事", "",
              "- 炒麵：油麵用的是食藥署「油麵條」（361 kcal/100 g，接近乾麵的數值），每份 200 g，算出 876 kcal。"
              "市售油麵是煮過的濕麵，熱量應該低很多，這道可能高估。這屬於營養樣品的選擇，不在這次「原味」的範圍，先不改。", "",
              f"## 6. 看過、不用改的 {len(fine)} 道", "", "、".join(recipe["title"] for recipe in fine) + "。", ""]
    return "\n".join(lines)


def main():
    proposals = json.loads(PROPOSALS.read_text(encoding="utf-8"))
    nutrients = json.loads((DATA / "nutrients.json").read_text(encoding="utf-8"))
    text = report(load_catalog()["recipes"], proposals, nutrients)
    REPORT.write_text(text, encoding="utf-8")
    print(f"{len(proposals)} recipes listed in {REPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
