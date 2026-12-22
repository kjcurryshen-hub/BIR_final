# Parse structured conditions from a natural-language query and apply them to ranked recipes.
#
# The same rules are mirrored in web/conditions.js for the preview engine. Both are checked
# against data/condition_cases.json by the tests, so keep the two files in step.

import re
import unicodedata

LOW_KCAL = 550          # 「熱量不要太高」: at most about one third of a 1,600 kcal day
QUICK_MINUTES = 40      # 「快速、簡單」
HIGH_PROTEIN = 25       # grams per serving for 「高蛋白」
STAPLE_HINTS = ("水", "油", "糖", "鹽", "太白粉", "胡椒", "醋", "米酒", "番茄醬", "甜辣醬", "味精", "雞粉", "五香粉", "八角")

CN_DIGITS = {"零": 0, "一": 1, "二": 2, "兩": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}

# Category words that users type, mapped to the recipe tags in catalog.json.
CATEGORIES = {
    "海鮮": ("海鮮", "海產", "海味"),
    "豬肉": ("豬肉", "豬"),
    "牛肉": ("牛肉", "牛"),
    "雞肉": ("雞肉", "雞"),
    "飲料": ("飲料", "飲品", "手搖", "喝的"),
    "麵": ("麵食", "麵類", "吃麵"),
    "飯": ("飯類", "米飯", "吃飯"),
    "湯": ("湯品", "有湯"),
    "點心": ("點心", "小吃"),
    "甜點": ("甜點", "甜品", "甜食"),
    "鴨肉": ("鴨肉", "鴨"),
    "羊肉": ("羊肉", "羊"),
    "炸": ("炸物", "油炸"),
}
MEAT_TAGS = ("豬肉", "牛肉", "雞肉", "海鮮")
REQUIRE_WORDS = ("含有", "要有", "包含", "需要有", "含")
NEGATE_WORDS = ("不要", "不吃", "不含", "沒有", "不能吃", "避開", "除了")
PANTRY_PATTERN = re.compile(r"(?:冰箱(?:裡|里)?(?:有|剩下?)|我(?:手邊|家裡)?有|手邊有|家裡有|現有)([^。！？!?]*)")
PANTRY_SPLIT = re.compile(r"[、,，/和跟及與還有\s]+")
PANTRY_STOP = re.compile(r"(?:可以|能|想|要|請|幫我|推薦|做什麼|做甚麼|煮什麼|煮甚麼|的料理|料理).*$")


def normalize(text):
    return unicodedata.normalize("NFKC", text).casefold()


def parse_number(text):
    # Parse 30、三十、二十五、十 and similar small numbers.
    if text.isdigit():
        return int(text)
    if "十" in text:
        tens, _, ones = text.partition("十")
        return CN_DIGITS.get(tens, 1) * 10 + CN_DIGITS.get(ones, 0) if tens or ones else 10
    return CN_DIGITS.get(text)


NUMBER = r"(\d+|[一二兩三四五六七八九十]{1,3})"


def parse_conditions(query):
    text = normalize(query)
    found = {
        "max_minutes": None,
        "max_kcal": None,
        "min_protein": None,
        "people": None,
        "require_tags": [],
        "prefer_tags": [],
        "exclude_tags": [],
        "pantry": [],
        "spans": [],
    }

    def mark(match):
        found["spans"].append(match.span())

    for match in re.finditer(r"(?:不超過|不要超過|少於|低於|小於|在)?\s*" + NUMBER + r"\s*分(?:鐘)?\s*(?:以內|之內|內|以下)?", text):
        minutes = parse_number(match.group(1))
        if minutes and (match.group(0).strip()[0] in "不少低小在" or re.search(r"(以內|之內|內|以下)$", match.group(0))):
            found["max_minutes"] = minutes
            mark(match)
    if found["max_minutes"] is None:
        match = re.search(r"快速|快手|簡單|省時", text)
        if match:
            found["max_minutes"] = QUICK_MINUTES
            mark(match)

    match = re.search(NUMBER + r"\s*(?:大卡|kcal|卡)\s*(?:以內|之內|內|以下)?", text)
    if match and parse_number(match.group(1)):
        found["max_kcal"] = parse_number(match.group(1))
        mark(match)
    else:
        match = re.search(r"熱量(?:不要|不會|別)?太高|熱量低|低熱量|低卡|清爽|減肥|減脂|健康一點", text)
        if match:
            found["max_kcal"] = LOW_KCAL
            mark(match)

    match = re.search(r"高蛋白|蛋白質(?:多|高)", text)
    if match:
        found["min_protein"] = HIGH_PROTEIN
        mark(match)

    match = re.search(NUMBER + r"\s*(?:個)?人(?:份|吃|用)?", text)
    if match and parse_number(match.group(1)):
        found["people"] = min(12, parse_number(match.group(1)))
        mark(match)

    if re.search(r"素食|吃素|不吃肉|蔬食", text):
        # Recipes carry a 素食 tag when no ingredient is meat, seafood or an animal-based seasoning.
        found["require_tags"].append("素食")

    for tag, words in CATEGORIES.items():
        for word in words:
            for match in re.finditer(re.escape(word), text):
                before = text[max(0, match.start() - 4):match.start()]
                if any(before.endswith(neg) or neg in before for neg in NEGATE_WORDS):
                    bucket = "exclude_tags"
                elif any(before.endswith(req) for req in REQUIRE_WORDS):
                    bucket = "require_tags"
                elif len(word) >= 2:
                    bucket = "prefer_tags"
                else:
                    continue
                if tag not in found[bucket]:
                    found[bucket].append(tag)
    found["prefer_tags"] = [tag for tag in found["prefer_tags"]
                            if tag not in found["require_tags"] and tag not in found["exclude_tags"]]
    found["require_tags"] = [tag for tag in found["require_tags"] if tag not in found["exclude_tags"]]

    # Read the ingredients on hand with the other condition phrases blanked out, so 「冰箱有雞肉，熱量不要太高」
    # does not list 「熱量不」 as an ingredient.
    blanked = text
    for start, end in found["spans"]:
        blanked = blanked[:start] + " " * (end - start) + blanked[end:]
    match = PANTRY_PATTERN.search(blanked)
    if match:
        items = PANTRY_STOP.sub("", match.group(1))
        found["pantry"] = [item for item in PANTRY_SPLIT.split(items) if item and item not in ("等", "一些")]
        # Only drop the trigger words: the ingredients themselves stay in the embedded query.
        found["spans"].append((match.start(), match.start(1)))
    return found


def condition_labels(found):
    labels = []
    if found["max_minutes"]:
        labels.append(f"{found['max_minutes']} 分鐘內")
    if found["max_kcal"]:
        labels.append(f"每份 ≤ {found['max_kcal']} kcal")
    if found["min_protein"]:
        labels.append(f"蛋白質 ≥ {found['min_protein']} g")
    if found["people"]:
        labels.append(f"換算 {found['people']} 人份")
    labels += ["素食" if tag == "素食" else f"含{tag}" for tag in found["require_tags"]]
    labels += [f"不含{tag}" for tag in found["exclude_tags"]]
    if found["pantry"]:
        labels.append("冰箱食材：" + "、".join(found["pantry"]))
    return labels


def clean_query(query, found):
    # Drop condition phrases so the embedding focuses on the food itself.
    text = normalize(query)
    for start, end in sorted(found["spans"], reverse=True):
        text = text[:start] + " " + text[end:]
    text = re.sub(r"[，,、。\s]+", " ", text).strip()
    return text if len(text) >= 2 else normalize(query)


def _names(item):
    return [normalize(item["name"])] + [normalize(alias) for alias in item.get("aliases", [])]


def pantry_coverage(recipe, pantry):
    # Return (have, missing) over the recipe's non-staple ingredients.
    have, missing = [], []
    for item in recipe["ingredients"]:
        if item["nutrient_id"] == "water" or any(hint in item["name"] for hint in STAPLE_HINTS):
            continue
        names = _names(item)
        # A one-character name (雞) must not match a longer pantry word (雞蛋).
        matched = any(p in name or (len(name) >= 2 and name in p) for p in pantry for name in names)
        (have if matched else missing).append(item["name"])
    return have, missing


def check_recipe(recipe, found):
    # Return (passes, reasons) where reasons are short explanation strings.
    passes, reasons = True, []
    nutrition = recipe["nutrition"]
    if found["max_minutes"]:
        ok = recipe["minutes"] <= found["max_minutes"]
        passes &= ok
        reasons.append(("✓ " if ok else "✗ ") + f"約 {recipe['minutes']} 分鐘")
    if found["max_kcal"]:
        ok = nutrition["kcal"] <= found["max_kcal"]
        passes &= ok
        reasons.append(("✓ " if ok else "✗ ") + f"每份 {nutrition['kcal']:.0f} kcal")
    if found["min_protein"]:
        ok = nutrition["protein"] >= found["min_protein"]
        passes &= ok
        reasons.append(("✓ " if ok else "✗ ") + f"蛋白質 {nutrition['protein']:.0f} g")
    tags = set(recipe.get("tags", []))
    for tag in found["require_tags"]:
        ok = tag in tags
        passes &= ok
        reasons.append(("✓ " if ok else "✗ 非") + "素食" if tag == "素食" else ("✓ 含" if ok else "✗ 不含") + tag)
    for tag in found["exclude_tags"]:
        if tag in tags:
            passes = False
            reasons.append(f"✗ 含{tag}")
    for tag in found["prefer_tags"]:
        if tag in tags:
            reasons.append(f"✓ {tag}")
    return passes, reasons


def apply_conditions(results, recipes, found):
    # Filter and re-rank explained results in place of the plain similarity order.
    # results: list of dicts with at least "id" and "score", best first.
    by_id = {recipe["id"]: recipe for recipe in recipes}
    kept = []
    for result in results:
        recipe = by_id[result["id"]]
        passes, reasons = check_recipe(recipe, found)
        if not passes:
            continue
        result = dict(result, conditions=reasons)
        if found["pantry"]:
            have, missing = pantry_coverage(recipe, found["pantry"])
            total = len(have) + len(missing)
            result["pantry"] = {"have": have, "missing": missing, "ratio": len(have) / total if total else 0}
        if found["prefer_tags"]:
            result["score"] += 0.05 * len(set(recipe.get("tags", [])) & set(found["prefer_tags"]))
        kept.append(result)

    if found["pantry"]:
        top = max((r["score"] for r in kept), default=1) or 1
        for result in kept:
            # Ingredient coverage leads; retrieval score breaks ties between similar coverage.
            # Coverage first; each matched pantry item adds a little, so 3 of 6 beats 1 of 2.
            have = min(len(result["pantry"]["have"]), len(found["pantry"]))
            result["score"] = 0.45 * result["pantry"]["ratio"] + 0.25 * have / len(found["pantry"]) + 0.3 * result["score"] / top
        kept = [r for r in kept if r["pantry"]["have"]] or kept
    kept.sort(key=lambda r: r["score"], reverse=True)
    return kept
