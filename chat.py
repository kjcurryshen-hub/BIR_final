# Rule-based chat for the 「聊天問答」 page; no language model is used. Every sentence comes from a fixed template
# and every number comes from the recipe database (catalog.json, TFDA nutrients) or from a retrieval score.
#
#   respond(message, photo, context, recipes, search, recognize)
#     -> {"intent", "interpreted", "reply", "cards", "suggestions", "context"}
#   search(query, conditions) -> ranked results, like ClipIndex.search("text", "recipe", ...)["results"]
#   recognize(photo)          -> ClipIndex.recognize(photo), or None when photos cannot be recognised (preview)
#
# web/chat-engine.js mirrors these rules for the preview mode (browser only). Both are checked against
# data/chat_cases.json (py evaluate.py --chat).
#
# Intents, checked in this order:
#   photo       a photo is attached: the Top-5 dishes, 「無法確定」 below the similarity threshold, or 「這看起來像…，
#               不是資料庫裡的台灣小吃」 when it looks more like a food of data/unknown_labels.json than any dish
#   meal_add    我吃了滷肉飯和兩碗貢丸湯／加到這一餐 (adds dishes to the meal kept in the context)
#   meal_remove 拿掉貢丸湯 (a dish of the meal)
#   meal_clear  清空這一餐
#   meal        這一餐總共多少 (sum of the meal, share of the daily reference values, what is missing)
#   correct     不是貢丸湯，是魚丸湯 (the photo was recognised wrongly)
#   portion     改成大份／小份／中份 (the current dish)
#   why         為什麼是這道 (score breakdown of the current dish)
#   nearby      附近哪裡吃 (Google Maps search link)
#   ordinal     第二個呢 (another dish of the last list)
#   people      兩人份 (ingredient amounts of the current dish for that many people)
#   refine      只要 30 分鐘內／不要炸的／熱量再低一點／不限時間 (changes the conditions of the last search)
#   fridge      冰箱有… (ingredients on hand, with any other conditions)
#   dish        a question about one dish: nutrition, steps, ingredients or a short summary
#   conditions  conditions or ingredient names
#   search      anything else: semantic text search
#
# The reply is plain text with <b>…</b> around dish names; "{條件}" marks where the page shows the condition chips.

import re
import unicodedata
from urllib.parse import quote

from conditions import LOW_KCAL, PANTRY_PATTERN, check_recipe, condition_labels, parse_conditions, parse_number

PORTIONS = {"small": ("小份", 0.7), "medium": ("中份", 1.0), "large": ("大份", 1.3)}
PORTION_WORDS = {"大份": "large", "大碗": "large", "小份": "small", "小碗": "small", "中份": "medium", "正常": "medium"}
CATEGORY_LABELS = {"snack": "台灣特色小吃", "main": "主食", "dish": "台灣菜餚", "soup": "湯品", "bowl-soup": "湯麵",
                   "pastry": "糕餅點心", "sweet-soup": "甜湯", "drink": "飲料", "ice": "冰品"}
CITIES = ("台北", "新北", "基隆", "桃園", "新竹", "苗栗", "台中", "彰化", "南投", "雲林", "嘉義", "台南", "高雄",
          "屏東", "宜蘭", "花蓮", "台東", "澎湖", "金門", "馬祖")
DEFAULT_CITY = "台南"
CLEAR_GAP = 0.05        # photo similarities further apart than this are a clear winner
LOWER_KCAL = 0.8        # 「熱量再低一點」: the calorie limit times this, rounded to 10 kcal
RESULT_CARDS = 3
REFERENCE_CARDS = 3     # closest dishes shown for a photo of food the database does not have
REMEMBER = 5            # results kept in the context for 「第二個呢」
DAILY = {"kcal": 2000, "protein": 60, "fat": 65, "carbs": 300}   # as in web/app.js
MEAL_ITEMS = 12         # different dishes in one meal
MEAL_COUNT = 20         # servings of one dish
MEAL_PROTEIN = 20       # a meal below this many grams of protein gets a suggestion
MEAL_KCAL = 800         # a meal above this gets a lighter suggestion
NAME_BONUS, INGREDIENT_BONUS = 0.22, 0.09   # as in retrieval.py, for the score breakdown

MEAL_ADD_RE = re.compile(r"吃了|喝了|點了|再加|再來|還有|還吃|還喝|加入|加到|加進|加上|記錄|加(?=[半一二兩三四五六七八九十\d])")
MEAL_THIS_RE = re.compile(r"(?:加入|加到|加進|記錄)(?:這|到|進|我)?.*餐|加進去|加入餐點")
MEAL_REMOVE_RE = re.compile(r"移除|刪掉|刪除|拿掉|取消|去掉|不要|沒有?吃|沒有?喝")
MEAL_CLEAR_RE = re.compile(r"清空|重新算|重算|從頭算")
MEAL_SHOW_RE = re.compile(r"[這整]一?餐|總共|一共|加起來|總熱量|合計")
CORRECT_RE = re.compile(r"(?:其實是|應該是|不是.*?(?:而是|是))(.+)$")
COUNT = r"([半一二兩三四五六七八九十]|\d{1,2})\s*(?:份|碗|個|盤|杯|串|支|籠)"
# Pieces are not servings (「水餃五顆」): counted as one serving, and the reply says so.
PIECE_RE = re.compile(r"([一二兩三四五六七八九十]|\d{1,3})\s*(?:顆|粒|片|塊|隻|條)")
PIECE_NOTE = "以顆、片計的先當成店家一份，不對的話可以改小份或說「半份」。"
COUNT_BEFORE_RE = re.compile(COUNT + r"(?:大份|大碗|小份|小碗|中份|的|\s)*$")
COUNT_AFTER_RE = re.compile(r"^\s*" + COUNT + r"(?=$|[，,、。.!！?？和跟與加\s])")
PORTION_RE = re.compile("|".join(PORTION_WORDS))
WHY_RE = re.compile(r"為什麼|為何|怎麼會是|理由|依據|根據什麼")
NEARBY_RE = re.compile(r"附近|哪裡(?:可以)?(?:吃|買)|哪裡有|哪邊(?:吃|買|有)|店家|餐廳|吃得到")
ORDINAL_RE = re.compile(r"第\s*([一二三四五六七八九十\d]+)\s*(?:個|道|名|家|項)?")
LOWER_KCAL_RE = re.compile(r"熱量(?:再|更)?(?:低|少)一?(?:點|些)|再(?:低|少)一?(?:點|些)|卡路里(?:再|更)?(?:低|少)|更低卡|更清爽")
FRIED_RE = re.compile(r"(?:不要|不吃|不想吃|不含|別|沒有)(?:油)?炸")
RELAX_RE = {"max_minutes": re.compile(r"不限(?:時間|分鐘)|時間不限|不用(?:那麼|這麼)?快"),
            "max_kcal": re.compile(r"不限熱量|熱量不限|不管熱量"),
            "min_protein": re.compile(r"不限蛋白質|蛋白質不限")}
REMOVE_RE = re.compile(r"(?:拿掉|取消|去掉|不要限制)「?([^」]+?)」?$")
CUE_RE = re.compile(r"只要|只想要|只想|那|改成|換成|要|再|更|不要|不吃|不想吃|不含|別|不限|拿掉|取消|去掉|一點|一些|"
                    r"的|呢|吧|嗎|啊|喔|好了|可以|有沒有|有|呀|[，,。.!！?？、\s]")
TOPICS = (("nutrition", re.compile(r"熱量|卡路里|大卡|營養|蛋白質|脂肪|碳水|多少卡|會胖")),
          ("steps", re.compile(r"怎麼做|怎麼煮|做法|步驟|食譜|如何做|教我")),
          ("ingredients", re.compile(r"食材|材料|需要什麼|要準備|用什麼做")))
ABOUT_RE = re.compile(r"是什麼|介紹|好吃嗎|是哪裡|特色")
TOPIC_LABELS = {"nutrition": "熱量與營養", "steps": "做法", "ingredients": "食材", "summary": "介紹"}


def normalize(text):
    return unicodedata.normalize("NFKC", text or "").casefold().replace("臺", "台")


# ---------- reading the message ----------

def recipe_names(recipe):
    names = [recipe["title"], *recipe.get("aliases", []), *recipe.get("english", "").split("/")]
    return [name for name in (normalize(name).strip() for name in names) if name]


def has_name(text, name):
    if name.isascii():
        return re.search(r"(?<![a-z])" + re.escape(name) + r"(?![a-z])", text) is not None
    return name in text


def find_dish(text, recipes):
    # The recipe whose dish name (or alias) appears in the text; the longest name wins, so 「滷肉飯」 is not 滷肉.
    best, best_name = None, ""
    for recipe in recipes:
        for name in recipe_names(recipe):
            if len(name) >= 2 and len(name) > len(best_name) and has_name(text, name):
                best, best_name = recipe, name
    return best


def find_dishes(text, recipes):
    # Every dish named in the text, in order: [(start, end, recipe)]. Longer names win where names overlap.
    spans = []
    for recipe in recipes:
        for name in recipe_names(recipe):
            if len(name) >= 2 and has_name(text, name):
                spans += [(match.start(), match.end(), recipe) for match in re.finditer(re.escape(name), text)]
    chosen = []
    for span in sorted(spans, key=lambda item: (item[0] - item[1], item[0])):
        if all(span[1] <= start or span[0] >= end for start, end, _ in chosen):
            chosen.append(span)
    return sorted(chosen, key=lambda item: item[0])


def count_value(word):
    return 0.5 if word == "半" else float(parse_number(word) or 1)


def meal_items(text, recipes):
    # Dishes to add with their portion and count: 「兩碗大份滷肉飯、貢丸湯一碗」.
    dishes = find_dishes(text, recipes)
    items = []
    for number, (start, end, recipe) in enumerate(dishes):
        before = text[dishes[number - 1][1] if number else 0:start]
        after = text[end:dishes[number + 1][0] if number + 1 < len(dishes) else len(text)]
        count = COUNT_BEFORE_RE.search(before) or COUNT_AFTER_RE.search(after)
        size = PORTION_RE.search(re.split(r"[，,、。和跟與]", before)[-1]) or PORTION_RE.match(after.strip())
        items.append({"id": recipe["id"], "portion": PORTION_WORDS[size.group(0)] if size else "medium",
                      "count": count_value(count.group(1)) if count else 1.0})
    return items


def merge_meal(meal, items):
    # The meal with more servings; the same dish in the same portion is counted up.
    meal = [dict(item) for item in meal]
    for item in items:
        same = next((old for old in meal if (old["id"], old["portion"]) == (item["id"], item["portion"])), None)
        if same:
            same["count"] = min(MEAL_COUNT, same["count"] + item["count"])
        elif len(meal) < MEAL_ITEMS:
            meal.append(dict(item))
    return meal


def ingredient_words(text, recipes):
    # Ingredient names (2 characters or more) from the recipes that appear in the text, in order of appearance.
    found = {}
    for recipe in recipes:
        for item in recipe["ingredients"]:
            for name in [item["name"], *item.get("aliases", [])]:
                name = normalize(name)
                if len(name) >= 2 and name in text and not any(name in other for other in found if other != name):
                    found[name] = text.index(name)
    words = [name for name in found if not any(name != other and name in other for other in found)]
    return sorted(words, key=found.get)


def city_of(text, context):
    for city in CITIES:
        if city in text:
            return city
    return context.get("city") or DEFAULT_CITY


def leftover(text, found):
    # What is left of the message after removing the condition phrases and the follow-up words.
    for start, end in sorted(found["spans"], reverse=True):
        text = text[:start] + text[end:]
    text = REMOVE_RE.sub("", LOWER_KCAL_RE.sub("", FRIED_RE.sub("", text)))
    for pattern in RELAX_RE.values():
        text = pattern.sub("", text)
    return CUE_RE.sub("", text)


def merge_conditions(query, extra):
    # Conditions of the last search query with the follow-up changes applied.
    found = parse_conditions(query or "")
    for key in ("max_minutes", "max_kcal", "min_protein", "people"):
        if extra.get(key):
            found[key] = extra[key]
    for key in extra.get("remove", []):
        found[key] = None
    for tag in extra.get("exclude_tags", []):
        if tag not in found["exclude_tags"]:
            found["exclude_tags"].append(tag)
    for tag in extra.get("require_tags", []):
        if tag not in found["require_tags"] and tag not in found["exclude_tags"]:
            found["require_tags"].append(tag)
    for tag in extra.get("remove_tags", []):
        found["require_tags"] = [item for item in found["require_tags"] if item != tag]
        found["exclude_tags"] = [item for item in found["exclude_tags"] if item != tag]
    found["prefer_tags"] = [tag for tag in found["prefer_tags"] if tag not in found["exclude_tags"]]
    return found


def refine_changes(text, found, current, context, by_id):
    # Changes a follow-up message makes to the current conditions ({} when it makes none).
    changes = {}
    for key in ("max_minutes", "max_kcal", "min_protein", "people"):
        if found[key]:
            changes[key] = found[key]
    if found["exclude_tags"]:
        changes["exclude_tags"] = list(found["exclude_tags"])
    if found["require_tags"]:
        changes["require_tags"] = list(found["require_tags"])
    if FRIED_RE.search(text):
        changes.setdefault("exclude_tags", []).append("炸")
    if LOWER_KCAL_RE.search(text):
        kcal = [by_id[recipe_id]["nutrition"]["kcal"] for recipe_id in context.get("results", []) if recipe_id in by_id]
        cap = current["max_kcal"] or (max(kcal) if kcal else LOW_KCAL)
        changes["max_kcal"] = max(100, int(round(cap * LOWER_KCAL / 10)) * 10)
    remove = [key for key, pattern in RELAX_RE.items() if pattern.search(text)]
    match = REMOVE_RE.search(text)
    if match:
        label = match.group(1).strip()
        for key, words in (("max_minutes", "分鐘"), ("max_kcal", "kcal"), ("min_protein", "蛋白質")):
            if words in label:
                remove.append(key)
        for tag in current["require_tags"] + current["exclude_tags"]:
            if tag in label:
                changes.setdefault("remove_tags", []).append(tag)
    if remove:
        changes["remove"] = sorted(set(remove))
    return changes


def combine(extra, changes):
    merged = {key: list(value) if isinstance(value, list) else value for key, value in (extra or {}).items()}
    for key in ("max_minutes", "max_kcal", "min_protein", "people"):
        if changes.get(key):
            merged[key] = changes[key]
            merged["remove"] = [item for item in merged.get("remove", []) if item != key]
    for key in ("exclude_tags", "require_tags", "remove_tags"):
        for tag in changes.get(key, []):
            merged.setdefault(key, [])
            if tag not in merged[key]:
                merged[key].append(tag)
    for tag in changes.get("remove_tags", []):
        merged["exclude_tags"] = [item for item in merged.get("exclude_tags", []) if item != tag]
        merged["require_tags"] = [item for item in merged.get("require_tags", []) if item != tag]
    for key in changes.get("remove", []):
        merged.pop(key, None)
        merged.setdefault("remove", [])
        if key not in merged["remove"]:
            merged["remove"].append(key)
    return {key: value for key, value in merged.items() if value not in (None, [], "")}


def search_labels(found, words=()):
    labels = [("有：" + label.removeprefix("冰箱食材：")) if label.startswith("冰箱食材：") else label
              for label in condition_labels(found)]
    # A preferred category (「海鮮」) gets its own chip unless an ingredient chip already names it (「雞肉」).
    named = list(found["pantry"]) + list(words)
    labels += [f"偏好：{tag}" for tag in found["prefer_tags"] if not any(tag in word or word in tag for word in named)]
    if words and not found["pantry"]:
        labels.append("食材：" + "、".join(words))
    return labels


def interpret(message, has_photo, context, recipes):
    # What the message asks for, without searching: {"intent", "labels", ...}. Used by respond() and evaluate.py.
    by_id = {recipe["id"]: recipe for recipe in recipes}
    text = normalize(message)
    found = parse_conditions(message or "")
    dish = find_dish(text, recipes)
    current_id = dish["id"] if dish else context.get("selected")
    plan = {"intent": "search", "labels": [], "dish": current_id, "topic": None, "portion": None, "people": None,
            "ordinal": None, "query": message, "extra": {}, "found": found, "words": []}
    if has_photo:
        plan.update(intent="photo", dish=None)
        return plan
    meal = context.get("meal", [])
    if MEAL_CLEAR_RE.search(text):
        plan.update(intent="meal_clear", labels=["清空這一餐"])
        return plan
    correct = CORRECT_RE.search(text)
    right = find_dish(correct.group(1), recipes) if correct else None
    if right:
        plan.update(intent="correct", dish=right["id"], labels=[f"更正：{right['title']}"])
        return plan
    if not found["pantry"] and not PANTRY_PATTERN.search(text):
        removed = [recipe["id"] for _, _, recipe in find_dishes(text, recipes)
                   if any(item["id"] == recipe["id"] for item in meal)] if MEAL_REMOVE_RE.search(text) else []
        if removed:
            plan.update(intent="meal_remove", items=removed, labels=["拿掉：" + "、".join(by_id[item]["title"] for item in removed)])
            return plan
        items = meal_items(text, recipes)
        # 「滷肉飯和貢丸湯熱量多少」 asks for the sum of several dishes.
        several = len(items) > 1 and (TOPICS[0][1].search(text) or MEAL_SHOW_RE.search(text))
        asks = NEARBY_RE.search(text) or WHY_RE.search(text) or TOPICS[1][1].search(text) or TOPICS[2][1].search(text)
        if items and not asks and (MEAL_ADD_RE.search(text) or several):
            plan.update(intent="meal_add", items=items, dish=items[-1]["id"],
                        labels=["加入：" + "、".join(by_id[item["id"]]["title"] for item in items)])
            return plan
        if MEAL_THIS_RE.search(text):
            number = ORDINAL_RE.search(text)
            results = context.get("results", [])
            number = parse_number(number.group(1)) if number else None
            chosen = results[number - 1] if number and number <= len(results) else context.get("selected")
            if chosen in by_id:
                item = {"id": chosen, "portion": context.get("portion", "medium"), "count": 1.0}
                plan.update(intent="meal_add", items=[item], dish=chosen, labels=[f"加入：{by_id[chosen]['title']}"])
                return plan
        if MEAL_SHOW_RE.search(text) and not dish:
            plan.update(intent="meal", labels=["這一餐的總和"])
            return plan
    portion = PORTION_RE.search(text)
    if portion:
        key = PORTION_WORDS[portion.group(0)]
        plan.update(intent="portion", portion=key, labels=[f"{PORTIONS[key][0]} ×{PORTIONS[key][1]}"])
        return plan
    if WHY_RE.search(text):
        plan.update(intent="why", labels=["排名依據"])
        return plan
    if NEARBY_RE.search(text):
        city = city_of(text, context)
        plan.update(intent="nearby", labels=[f"城市：{city}"], city=city)
        return plan
    ordinal = ORDINAL_RE.search(text)
    if ordinal and context.get("results") and parse_number(ordinal.group(1)):
        number = parse_number(ordinal.group(1))
        plan.update(intent="ordinal", ordinal=number, labels=[f"第 {number} 個"])
        plan["topic"] = next((topic for topic, pattern in TOPICS if pattern.search(text)), "summary")
        return plan
    others = [label for label in condition_labels(found) if not label.startswith("換算")]
    if found["people"] and not others and not found["pantry"] and current_id:
        plan.update(intent="people", people=found["people"], dish=current_id, labels=[f"{found['people']} 人份"])
        return plan
    if context.get("query") is not None and not dish and not found["pantry"]:
        current = merge_conditions(context.get("query"), context.get("extra", {}))
        changes = refine_changes(text, found, current, context, by_id)
        if changes and len(leftover(text, found)) <= 1:
            extra = combine(context.get("extra", {}), changes)
            merged = merge_conditions(context.get("query"), extra)
            words = ingredient_words(normalize(context.get("query")), recipes)
            plan.update(intent="refine", query=context.get("query"), extra=extra, found=merged,
                        labels=search_labels(merged, words), words=words)
            return plan
    if found["pantry"] or PANTRY_PATTERN.search(text):
        plan.update(intent="fridge", labels=search_labels(found))
        return plan
    topic = next((topic for topic, pattern in TOPICS if pattern.search(text)), None)
    if dish and not others:
        plan.update(intent="dish", topic=topic or "summary", people=found["people"],
                    labels=[f"菜名：{dish['title']}", f"問：{TOPIC_LABELS[topic or 'summary']}"])
        return plan
    if topic and not dish and context.get("selected") in by_id and not others:
        selected = by_id[context["selected"]]
        plan.update(intent="dish", topic=topic, labels=[f"菜名：{selected['title']}", f"問：{TOPIC_LABELS[topic]}"])
        return plan
    # Ingredients the message excludes (「不吃牛肉」) are conditions, not ingredients to look for.
    blanked = text
    for start, end in found["spans"]:
        blanked = blanked[:start] + " " * (end - start) + blanked[end:]
    words = [word for word in ingredient_words(blanked, recipes)
             if not any(word in tag or tag in word for tag in found["exclude_tags"])]
    if others or found["people"] or words:
        plan.update(intent="conditions", labels=search_labels(found, words), words=words)
        return plan
    plan.update(dish=None)
    return plan


# ---------- cards ----------

def photo_info(recipe):
    source = recipe.get("photo_source") or {}
    return {"source_type": source.get("source_type"), "dataset": source.get("dataset")} if recipe.get("image") else None


def portion_grams(recipe):
    reference = recipe.get("nutrition_reference")
    if reference and reference.get("grams"):
        return reference["grams"]
    return (recipe.get("portion_rule") or {}).get("grams")


def dish_card(recipe, portion="medium"):
    label, factor = PORTIONS[portion]
    nutrition = recipe["nutrition"]
    grams = portion_grams(recipe)
    return {"type": "dish", "id": recipe["id"], "title": recipe["title"], "image": recipe.get("image"),
            "photo": photo_info(recipe), "portion": portion,
            "portion_label": "店家一份" if portion == "medium" else f"{label}（店家一份 ×{factor}）",
            "grams": round(grams * factor) if grams else None, "minutes": recipe["minutes"],
            "kcal": round(nutrition["kcal"] * factor), "protein": round(nutrition["protein"] * factor, 1),
            "fat": round(nutrition["fat"] * factor, 1), "carbs": round(nutrition["carbs"] * factor, 1),
            "category": CATEGORY_LABELS.get((recipe.get("portion_rule") or {}).get("category"), "台灣料理")}


def small_card(recipe, result=None):
    result = result or {}
    pantry = result.get("pantry")
    card = {"type": "small", "id": recipe["id"], "title": recipe["title"], "image": recipe.get("image"),
            "photo": photo_info(recipe), "kcal": round(recipe["nutrition"]["kcal"]), "minutes": recipe["minutes"]}
    if pantry:
        card.update(have=pantry["have"], missing=pantry["missing"])
    elif result.get("signals", {}).get("matched_ingredients"):
        card["matched"] = result["signals"]["matched_ingredients"]
    return card


def recipe_card(recipe, people=None, portion="medium", steps=True):
    factor = PORTIONS[portion][1]
    count = people or 1
    amount = factor * count / recipe["servings"]
    return {"type": "recipe", "id": recipe["id"], "title": recipe["title"], "minutes": recipe["minutes"],
            "people": count, "ingredients": [{"name": item["name"], "grams": round(item["grams"] * amount, 1)}
                                             for item in recipe["ingredients"] if item["nutrient_id"] != "water"],
            "steps": recipe["steps"] if steps else None}


def meal_card(meal, by_id):
    # The dishes of the meal and their sum. Every number is the recipe's nutrition × portion × count.
    items, total = [], dict.fromkeys(DAILY, 0.0)
    for item in meal:
        recipe = by_id[item["id"]]
        label, factor = PORTIONS[item["portion"]]
        values = {key: recipe["nutrition"][key] * factor * item["count"] for key in DAILY}
        for key in DAILY:
            total[key] += values[key]
        items.append({"id": recipe["id"], "title": recipe["title"], "image": recipe.get("image"),
                      "portion": item["portion"], "portion_label": label, "count": item["count"], "kcal": round(values["kcal"]),
                      **{key: round(values[key], 1) for key in ("protein", "fat", "carbs")}})
    return {"type": "meal", "items": items,
            "total": {"kcal": round(total["kcal"]), **{key: round(total[key], 1) for key in ("protein", "fat", "carbs")}},
            "daily": {key: round(100 * total[key] / DAILY[key]) for key in DAILY}}


def protein_side(meal, recipes):
    # The dish with the most protein per kcal that can be added as a side (at least 8 g protein, at most 250 kcal).
    eaten = {item["id"] for item in meal}
    sides = [recipe for recipe in recipes if recipe["id"] not in eaten and recipe["nutrition"]["protein"] >= 8
             and 0 < recipe["nutrition"]["kcal"] <= 250]
    return max(sides, key=lambda recipe: recipe["nutrition"]["protein"] / recipe["nutrition"]["kcal"], default=None)


def meal_advice(card, meal, recipes):
    # One or two sentences about the sum, and the dish it suggests to add (or None).
    total, daily = card["total"], card["daily"]
    text = f"約是每日參考值的 {daily['kcal']}% 熱量、{daily['protein']}% 蛋白質。"
    side = None
    if total["protein"] < MEAL_PROTEIN:
        side = protein_side(meal, recipes)
        if side:
            text += (f"蛋白質偏少，可以加一份{side['title']}"
                     f"（{round(side['nutrition']['kcal'])} kcal、蛋白質 {round(side['nutrition']['protein'], 1):g} g）。")
    elif total["kcal"] > MEAL_KCAL:
        most = max(card["items"], key=lambda item: item["kcal"])
        text += f"熱量偏高，最多的是{most['title']}（{most['kcal']} kcal），可以改小份或和朋友分。"
    return text, side


def map_card(recipe, city):
    query = f"{city} {recipe['title']}"
    return {"type": "map", "dish": recipe["id"], "city": city, "url": "https://www.google.com/maps/search/?api=1&query=" + quote(query),
            "label": f"在 Google 地圖搜尋「{query}」"}


# ---------- replies ----------

def bold(text):
    return f"<b>{text}</b>"


def nutrition_sentence(recipe, portion="medium"):
    card = dish_card(recipe, portion)
    grams = f"（約 {card['grams']} g）" if card["grams"] else ""
    return (f"{card['portion_label']}{grams}約 {card['kcal']} kcal，蛋白質 {card['protein']:g} g、"
            f"脂肪 {card['fat']:g} g、碳水 {card['carbs']:g} g。")


def diagnose(found, recipes):
    # When nothing passes all conditions: the condition whose removal lets the most dishes through.
    options = []
    for key, label in (("max_minutes", f"{found['max_minutes']} 分鐘內"), ("max_kcal", f"每份 ≤ {found['max_kcal']} kcal"),
                       ("min_protein", f"蛋白質 ≥ {found['min_protein']} g")):
        if found[key]:
            options.append((label, dict(found, **{key: None})))
    for bucket, prefix in (("require_tags", "含"), ("exclude_tags", "不含")):
        for tag in found[bucket]:
            options.append(("素食" if tag == "素食" else prefix + tag,
                            dict(found, **{bucket: [item for item in found[bucket] if item != tag]})))
    best = None
    for label, relaxed in options:
        count = sum(1 for recipe in recipes if check_recipe(recipe, relaxed)[0])
        if count and (best is None or count > best[1]):
            best = (label, count)
    return best


RELAX_PHRASES = {"分鐘內": "不限時間", "kcal": "不限熱量", "蛋白質": "不限蛋白質"}


def relax_phrase(label):
    for word, phrase in RELAX_PHRASES.items():
        if word in label:
            return phrase
    return f"拿掉「{label}」"


def search_suggestions(found):
    options = []
    if not found["max_minutes"]:
        options.append("只要 30 分鐘內")
    options.append("熱量再低一點")
    if "炸" not in found["exclude_tags"]:
        options.append("不要炸的")
    options += ["為什麼是這道？", "第二個呢"]
    return options[:4]


def explain_result(result, found):
    signals = result.get("signals", {})
    entry = {"kind": "fridge" if found["pantry"] else "text", "score": round(result["score"], 4),
             "name": bool(signals.get("name_match")), "ingredients": signals.get("matched_ingredients", []),
             "terms": signals.get("matched_terms", []), "conditions": result.get("conditions", [])}
    if "text_similarity" in signals:
        entry["text"] = round(signals["text_similarity"], 4)
    if result.get("pantry"):
        entry["pantry"] = {"have": result["pantry"]["have"], "missing": result["pantry"]["missing"],
                           "ratio": round(result["pantry"]["ratio"], 4), "size": len(found["pantry"])}
    return entry


def why_sentence(recipe, entry, by_id):
    title = bold(recipe["title"])
    unknown = entry.get("unknown")
    if (entry["kind"] == "photo" and isinstance(unknown, dict) and isinstance(unknown.get("name"), str)
            and all(isinstance(unknown.get(key), (int, float)) for key in ("score", "dish_score", "candidates"))):
        dish = by_id.get(unknown.get("dish"), recipe)["title"]
        return (f"我把照片和 {unknown['candidates']} 句「一張某某的照片」比對（資料庫的每道菜，加上資料庫沒有的食物）："
                f"最像的是「{unknown['name']}」{unknown['score']:.2f}，最像的台灣菜「{dish}」是 {unknown['dish_score']:.2f}，"
                f"所以判斷這不是資料庫裡的菜。資料庫裡{title}最接近（綜合照片和菜名的分數 {entry['score']:.2f}，"
                f"排第 {entry.get('rank', 1)} 名），只當參考。")
    if entry["kind"] == "photo":
        rank = entry.get("rank", 1)
        parts = [f"我比對了資料庫裡每道菜的照片和菜名：{title}的分數 {entry['score']:.2f}"
                 + (f"（{entry['source']}）" if entry.get("source") else "")
                 + (f"，排第 {rank} 名" if rank > 1 else "")]
        if entry.get("second") in by_id:
            other = by_id[entry["second"]]["title"]
            if rank == 1:
                parts.append(f"第二名{other} {entry['second_score']:.2f}，相差 {entry['score'] - entry['second_score']:.2f}")
            else:
                parts.append(f"第一名{other} {entry['second_score']:.2f}，比它低 {entry['second_score'] - entry['score']:.2f}")
        best_photo = entry.get("best_photo")
        best_photo = best_photo if isinstance(best_photo, (int, float)) else entry["score"]
        verdict = "高於" if best_photo >= entry["threshold"] else "低於"
        action = "所以直接回答" if verdict == "高於" else "所以只列出候選"
        parts.append(f"「無法確定」的門檻是 {entry['threshold']:.2f}，最像的照片相似度 {best_photo:.2f} {verdict}門檻，{action}。")
        return "，".join(parts[:-1]) + "。" + parts[-1]
    if entry["kind"] == "fridge" and entry.get("pantry"):
        pantry = entry["pantry"]
        total = len(pantry["have"]) + len(pantry["missing"])
        used = min(len(pantry["have"]), pantry["size"]) / pantry["size"] if pantry["size"] else 0
        retrieval = (entry["score"] - 0.45 * pantry["ratio"] - 0.25 * used) / 0.3
        text = (f"{title}的冰箱模式分數 {entry['score']:.2f} = 0.45 × 食材覆蓋 {len(pantry['have'])}/{total}"
                f"（{pantry['ratio']:.2f}）＋ 0.25 × 用到你冰箱食材的比例 {used:.2f} ＋ 0.3 × 檢索分數 {retrieval:.2f}。")
    elif entry["kind"] == "preview":
        parts = []
        if entry["name"]:
            parts.append("菜名命中 +9")
        if entry["terms"]:
            parts.append(f"關鍵字 {len(entry['terms'])} 個 ×2.5（{'、'.join(entry['terms'][:3])}）")
        if entry["ingredients"]:
            parts.append(f"食材 {len(entry['ingredients'])} 樣 ×2（{'、'.join(entry['ingredients'][:3])}）")
        text = f"{title}的文字比對分數 {entry['score']:.1f}：" + ("、".join(parts) or "沒有直接命中的字詞") + "。"
    else:
        parts = [f"語意相似 {entry['text']:.2f}"] if "text" in entry else []
        if entry["name"]:
            parts.append(f"菜名命中 {NAME_BONUS:.2f}")
        if entry["ingredients"]:
            count = min(3, len(entry["ingredients"]))
            parts.append(f"食材命中 {count} 樣 × {INGREDIENT_BONUS:.2f}（{'、'.join(entry['ingredients'][:3])}）")
        text = f"{title}的排名分數 {entry['score']:.2f} = " + " ＋ ".join(parts or ["語意相似"]) + "。"
    if entry.get("conditions"):
        text += "條件檢查：" + "、".join(entry["conditions"]) + "。"
    return text


def photo_source_label(recipe, image):
    for photo in recipe.get("photos", []):
        if photo.get("image") == image:
            if photo.get("source_type") == "dataset":
                return f"來源 {photo.get('dataset')} 資料集"
            return "來源 Wikimedia Commons" if photo.get("source_type") == "wikimedia" else "來源 自己拍的照片"
    return ""


# ---------- answering ----------

def clean_context(context, recipes):
    # Keep only the expected fields of a context sent back by the page.
    ids = {recipe["id"] for recipe in recipes}
    context = context if isinstance(context, dict) else {}
    clean = {}
    if isinstance(context.get("query"), str):
        clean["query"] = context["query"][:400]
    if isinstance(context.get("extra"), dict):
        extra = context["extra"]
        clean["extra"] = {key: extra[key] for key in ("max_minutes", "max_kcal", "min_protein", "people")
                          if isinstance(extra.get(key), int) and 0 < extra[key] < 10000}
        for key in ("exclude_tags", "require_tags", "remove_tags", "remove"):
            if isinstance(extra.get(key), list):
                clean["extra"][key] = [item for item in extra[key] if isinstance(item, str)][:10]
    if isinstance(context.get("results"), list):
        clean["results"] = [item for item in context["results"] if item in ids][:REMEMBER]
    if context.get("selected") in ids:
        clean["selected"] = context["selected"]
    if context.get("portion") in PORTIONS:
        clean["portion"] = context["portion"]
    if isinstance(context.get("meal"), list):
        meal = [{"id": item["id"], "portion": item["portion"], "count": float(item["count"])} for item in context["meal"]
                if isinstance(item, dict) and item.get("id") in ids and item.get("portion") in PORTIONS
                and isinstance(item.get("count"), (int, float)) and 0 < item["count"] <= MEAL_COUNT]
        clean["meal"] = merge_meal([], meal)
    if context.get("city") in CITIES:
        clean["city"] = context["city"]
    if isinstance(context.get("explain"), dict):
        clean["explain"] = {key: value for key, value in context["explain"].items() if key in ids and isinstance(value, dict)}
    return clean


def answer_meal(answer, meal, by_id, recipes, lead):
    # Fill in an answer that shows the meal.
    answer["context"]["meal"] = meal
    if not meal:
        answer["reply"] = lead + "這一餐還沒有東西，可以上傳照片，或輸入「我吃了滷肉飯和貢丸湯」。"
        answer["suggestions"] = ["我吃了滷肉飯和貢丸湯"]
        return answer
    card = meal_card(meal, by_id)
    advice, side = meal_advice(card, meal, recipes)
    total = card["total"]
    answer["reply"] = (f"{lead}這一餐共 {bold(str(total['kcal']) + ' kcal')}，蛋白質 {total['protein']:g} g、脂肪 {total['fat']:g} g、"
                       f"碳水 {total['carbs']:g} g，{advice}")
    answer["cards"] = [card]
    answer["suggestions"] = ([f"再加一份{side['title']}"] if side else []) + [f"拿掉{card['items'][-1]['title']}", "清空這一餐"]
    return answer


def respond(message, photo, context, recipes, search, recognize):
    by_id = {recipe["id"]: recipe for recipe in recipes}
    context = clean_context(context, recipes)
    plan = interpret(message, bool(photo), context, recipes)
    intent = plan["intent"]
    answer = {"intent": intent, "interpreted": plan["labels"], "reply": "", "cards": [], "suggestions": [],
              "context": dict(context)}
    new = answer["context"]
    selected = by_id.get(plan["dish"]) if plan["dish"] else None
    portion = plan["portion"] or context.get("portion", "medium")

    if intent == "photo":
        recognition = recognize(photo) if recognize else None
        if recognition is None:
            answer["reply"] = "需要啟動完整版（py app.py）才能辨識照片。也可以直接輸入菜名或食材。"
            answer["suggestions"] = ["雞肉、白飯、醬油", "冰箱有雞肉和高麗菜，熱量不要太高"]
            return answer
        results = [item for item in recognition["results"] if item["id"] in by_id]
        if not results:
            answer["reply"] = "資料庫裡還沒有可以比對的照片。"
            return answer
        top = by_id[results[0]["id"]]
        explain = {}
        for rank, item in enumerate(results[:REMEMBER], start=1):
            entry = {"kind": "photo", "rank": rank, "score": round(item["score"], 4), "threshold": recognition["threshold"],
                     "best_photo": round(recognition.get("best_photo", results[0]["score"]), 4),
                     "source": photo_source_label(by_id[item["id"]], item.get("photo"))}
            other = results[1] if rank == 1 else results[0]
            if len(results) > 1:
                entry.update(second=other["id"], second_score=round(other["score"], 4))
            explain[item["id"]] = entry
        unknown = recognition.get("unknown")
        if unknown:
            results = results[:REFERENCE_CARDS]
            note = {key: (round(unknown[key], 4) if isinstance(unknown[key], float) else unknown[key])
                    for key in ("name", "score", "dish", "dish_score", "candidates")}
            explain = {key: dict(value, unknown=note) for key, value in explain.items() if key in {item["id"] for item in results}}
        new.update(results=[item["id"] for item in results][:REMEMBER], selected=top["id"], portion="medium",
                   explain=explain)
        new.pop("query", None)
        new.pop("extra", None)
        # Not sure enough to add it: offer the closest dishes instead.
        adding = ([f"把{by_id[item['id']]['title']}加到這一餐" for item in results[:REFERENCE_CARDS]]
                  if MEAL_ADD_RE.search(normalize(message)) else None)
        if unknown:
            answer["reply"] = (f"這看起來像{bold(unknown['name'])}，不是資料庫裡的台灣小吃。"
                               f"以下是照片最接近的 {len(results)} 道台灣菜，只當參考：")
            answer["cards"] = [dict(small_card(by_id[item["id"]]), similarity=round(item["score"], 3)) for item in results]
            answer["suggestions"] = ["為什麼這樣判斷？", "第一個的熱量", "第二個呢"]
            answer["suggestions"] = adding or answer["suggestions"]
            answer["interpreted"] = [f"資料庫沒有：{unknown['name']}"]
            return answer
        if recognition["uncertain"]:
            answer["reply"] = "我不太確定這是哪道菜，以下是最接近的候選："
            answer["cards"] = [dict(small_card(by_id[item["id"]]), similarity=round(item["score"], 3)) for item in results]
            answer["suggestions"] = ["為什麼不確定？", "第一個的熱量", "第二個呢"]
            answer["suggestions"] = adding or answer["suggestions"]
            answer["interpreted"] = ["無法確定"]
            return answer
        card = dish_card(top)
        sentence = f"這看起來是{bold(top['title'])}（{card['category']}）。"
        if len(results) > 1:
            second = by_id[results[1]["id"]]["title"]
            gap = results[0]["score"] - results[1]["score"]
            sentence += (f"第二可能是{second}，但分數差距明顯。" if gap >= CLEAR_GAP
                         else f"第二可能是{second}，兩者分數很接近（{results[0]['score']:.2f}／{results[1]['score']:.2f}）。")
        if MEAL_ADD_RE.search(normalize(message)):
            meal = merge_meal(context.get("meal", []), [{"id": top["id"], "portion": "medium", "count": 1.0}])
            answer_meal(answer, meal, by_id, recipes, sentence + f"已加入{bold(top['title'])}。")
        else:
            answer["reply"] = sentence + nutrition_sentence(top)
            answer["cards"] = [card]
            answer["suggestions"] = ["加到這一餐", "改成大份", "附近哪裡吃"]
        if len(results) > 1:
            answer["suggestions"] = [*answer["suggestions"][:3], f"不是{top['title']}，是{by_id[results[1]['id']]['title']}"]
        return answer

    if intent == "meal_clear":
        answer["context"]["meal"] = []
        answer["reply"] = "已清空這一餐。"
        answer["suggestions"] = ["我吃了滷肉飯和貢丸湯"]
        return answer

    if intent == "meal_add":
        items = plan["items"]
        new.update(selected=items[-1]["id"], portion=items[-1]["portion"])
        names = "、".join(bold(by_id[item["id"]]["title"]) for item in items)
        return answer_meal(answer, merge_meal(context.get("meal", []), items), by_id, recipes,
                           f"已加入{names}。" + (PIECE_NOTE if PIECE_RE.search(normalize(message)) else ""))

    if intent == "meal_remove":
        names = "、".join(bold(by_id[item]["title"]) for item in plan["items"])
        meal = [item for item in context.get("meal", []) if item["id"] not in plan["items"]]
        return answer_meal(answer, meal, by_id, recipes, f"已拿掉{names}。")

    if intent == "meal":
        return answer_meal(answer, context.get("meal", []), by_id, recipes, "")

    if intent == "correct":
        old = context.get("selected")
        meal = context.get("meal", [])
        new.update(selected=selected["id"], portion="medium")
        if any(item["id"] == old for item in meal) and old != selected["id"]:
            changed = [dict(item, id=selected["id"]) if item["id"] == old else item for item in meal]
            return answer_meal(answer, merge_meal([], changed), by_id, recipes, f"已把{by_id[old]['title']}改成{bold(selected['title'])}。")
        answer["reply"] = f"好，這是{bold(selected['title'])}。" + nutrition_sentence(selected)
        answer["cards"] = [dish_card(selected)]
        answer["suggestions"] = ["加到這一餐", "改成大份", "附近哪裡吃"]
        return answer

    if intent in ("portion", "why", "nearby", "people") and selected is None:
        answer["reply"] = "請先上傳照片或問一道菜，我才知道你指的是哪一道。"
        answer["suggestions"] = ["上傳一張照片問這是什麼", "滷肉飯熱量多少？"]
        return answer

    if intent == "portion":
        new.update(selected=selected["id"], portion=portion)
        answer["reply"] = f"{bold(selected['title'])}改成{PORTIONS[portion][0]}：" + nutrition_sentence(selected, portion)
        answer["cards"] = [dish_card(selected, portion)]
        others = [f"改成{PORTIONS[key][0]}" for key in PORTIONS if key != portion]
        answer["suggestions"] = others[:2] + ["兩人份", "附近哪裡吃"]
        return answer

    if intent == "why":
        entry = context.get("explain", {}).get(selected["id"])
        if entry is None:
            answer["reply"] = (f"{bold(selected['title'])}是你直接問的菜，不是搜尋排出來的；"
                               "上傳照片或用條件搜尋後，我可以說明排名的依據。")
        else:
            answer["reply"] = why_sentence(selected, entry, by_id)
        answer["suggestions"] = ["附近哪裡吃", "怎麼做？", "第二個呢"]
        return answer

    if intent == "nearby":
        city = plan.get("city") or DEFAULT_CITY
        new.update(selected=selected["id"], city=city)
        answer["reply"] = f"可以在 Google 地圖找{city}賣{bold(selected['title'])}的店："
        answer["cards"] = [map_card(selected, city)]
        answer["suggestions"] = ["怎麼做？", "熱量多少？", "改成大份"]
        return answer

    if intent == "people":
        new.update(selected=selected["id"])
        answer["reply"] = (f"{bold(selected['title'])}做 {plan['people']} 人份（每人{PORTIONS[portion][0]}）需要這些食材，"
                           f"每人約 {dish_card(selected, portion)['kcal']} kcal：")
        answer["cards"] = [recipe_card(selected, plan["people"], portion, steps=False)]
        answer["suggestions"] = ["怎麼做？", "改成大份", "附近哪裡吃"]
        return answer

    if intent == "ordinal":
        results = context.get("results", [])
        number = plan["ordinal"]
        if number > len(results):
            answer["reply"] = f"上一個清單只有 {len(results)} 道菜。"
            return answer
        chosen = by_id[results[number - 1]]
        new.update(selected=chosen["id"], portion="medium")
        if plan["topic"] == "nutrition":
            answer["reply"] = f"第 {number} 個是{bold(chosen['title'])}：" + nutrition_sentence(chosen)
        else:
            answer["reply"] = f"第 {number} 個是{bold(chosen['title'])}：{chosen['description']}"
        answer["cards"] = [dish_card(chosen)]
        answer["suggestions"] = ["為什麼是這道？", "怎麼做？", "附近哪裡吃"]
        return answer

    if intent == "dish":
        new.update(selected=selected["id"])
        topic = plan["topic"]
        if topic == "nutrition":
            answer["reply"] = f"{bold(selected['title'])}" + nutrition_sentence(selected, portion)
            answer["cards"] = [dish_card(selected, portion)]
        elif topic == "steps":
            answer["reply"] = f"{bold(selected['title'])}的做法（約 {selected['minutes']} 分鐘，一人份食材）："
            answer["cards"] = [recipe_card(selected, plan["people"], portion)]
        elif topic == "ingredients":
            count = plan["people"] or 1
            answer["reply"] = f"{bold(selected['title'])} {count} 人份的食材："
            answer["cards"] = [recipe_card(selected, count, portion, steps=False)]
        elif plan["people"]:
            answer["reply"] = f"{bold(selected['title'])}做 {plan['people']} 人份需要這些食材："
            answer["cards"] = [recipe_card(selected, plan["people"], portion, steps=False)]
        else:
            card = dish_card(selected, portion)
            answer["reply"] = (f"{bold(selected['title'])}：{selected['description']}"
                               f"店家一份約 {card['kcal']} kcal、約 {selected['minutes']} 分鐘。")
            answer["cards"] = [card]
        answer["suggestions"] = (["改成大份" if portion != "large" else "改成小份", "兩人份"]
                                 + (["熱量多少？"] if topic == "steps" else ["怎麼做？"]) + ["附近哪裡吃"])
        return answer

    # Searches: conditions, fridge, refine and the plain semantic search.
    query = plan["query"] if intent != "refine" else context.get("query")
    found = plan["found"]
    results = search(query, found)
    results = [result for result in results if result["id"] in by_id]
    new.update(query=query, extra=plan["extra"], results=[result["id"] for result in results][:REMEMBER],
               explain={result["id"]: explain_result(result, found) for result in results[:REMEMBER]},
               portion="medium")
    new.pop("selected", None)
    if results:
        new["selected"] = results[0]["id"]
    answer["cards"] = [small_card(by_id[result["id"]], result) for result in results[:RESULT_CARDS]]
    if intent == "search":
        answer["reply"] = ("我用語意比對找到這幾道最接近的料理：" if results
                           else "找不到相關的料理，可以換個菜名或食材試試。")
        answer["suggestions"] = ["為什麼是這道？", "第二個呢", "熱量再低一點"] if results else ["雞肉、白飯、醬油"]
        return answer
    if results:
        answer["reply"] = "我把條件解讀成：{條件}，符合的有這幾道："
        answer["suggestions"] = search_suggestions(found)
        return answer
    best = diagnose(found, recipes)
    if best:
        label, count = best
        answer["reply"] = (f"我把條件解讀成：{{條件}}，但沒有料理同時符合。「{label}」最嚴格，拿掉它就有 {count} 道；"
                           f"可以說「{relax_phrase(label)}」放寬。")
        answer["suggestions"] = [relax_phrase(label)] + [relax_phrase(other) for other in plan["labels"]
                                                         if other != label and not other.startswith(("有：", "食材：", "換算"))][:2]
    else:
        answer["reply"] = "我把條件解讀成：{條件}，但沒有料理符合，試試少一點條件。"
        answer["suggestions"] = ["不限時間", "不限熱量"]
    return answer


# ---------- evaluation ----------

def evaluate_cases(cases, recipes):
    # Intent accuracy on data/chat_cases.json, plus how often the conditions (labels), the dish and the other
    # details match where a case lists them.
    correct = slots_total = slots_correct = followups = 0
    errors = []
    for case in cases:
        context = clean_context(case.get("context"), recipes)
        followups += bool(context)
        plan = interpret(case["message"], case.get("photo", False), context, recipes)
        if plan["intent"] == case["intent"]:
            correct += 1
        else:
            errors.append(f"「{case['message']}」→ {plan['intent']}（應為 {case['intent']}）")
        checks = []
        if "labels" in case:
            checks.append(("條件", sorted(plan["labels"]), sorted(case["labels"])))
        for key in ("dish", "portion", "people", "ordinal", "topic"):
            if key in case:
                checks.append((key, plan.get(key), case[key]))
        if checks:
            slots_total += 1
            wrong = [f"{name} {got!r}（應為 {want!r}）" for name, got, want in checks if got != want]
            if wrong:
                errors.append(f"「{case['message']}」：" + "；".join(wrong))
            else:
                slots_correct += 1
    total = len(cases)
    return {"total": total, "followups": followups, "correct": correct, "accuracy": correct / total if total else 0.0,
            "conditions_total": slots_total, "conditions_correct": slots_correct, "errors": errors}
