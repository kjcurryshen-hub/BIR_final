# Parse structured conditions from a natural-language query and apply them to ranked recipes.
#
# The same rules are mirrored in web/conditions.js for the preview engine. Both are checked
# against data/condition_cases.json by the tests, so keep the two files in step.

import re
import unicodedata

LOW_KCAL = 550          # 「熱量不要太高」: at most about one third of a 1,600 kcal day
QUICK_MINUTES = 40      # 「快速、簡單」
HIGH_PROTEIN = 25       # grams per serving for 「高蛋白」
STAPLE_HINTS = ("水", "油", "糖", "鹽", "太白粉", "地瓜粉", "胡椒", "醋", "米酒", "番茄醬", "甜辣醬", "味精", "雞粉", "五香粉", "八角",
                "高湯", "大骨湯")
# Foods whose name contains one of the words above (油條, 油豆腐, 水餃皮) still count as food.
STAPLE_EXCEPTIONS = re.compile("油(?:條|豆腐|炸豆腐皮|菜|麵)|水餃|棉花糖|豆漿|鮮奶油")

CN_DIGITS = {"零": 0, "一": 1, "二": 2, "兩": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}

# Category words that users type, mapped to the recipe tags in catalog.json.
CATEGORIES = {
    "海鮮": ("海鮮", "海產", "海味"),
    "豬肉": ("豬肉", "豬"),
    "牛肉": ("牛肉", "牛"),
    "雞肉": ("雞肉", "雞"),
    "飲料": ("飲料", "飲品", "手搖", "喝的"),
    "麵": ("麵食", "麵類", "麵條", "吃麵"),
    "飯": ("飯類", "米飯", "吃飯"),
    "湯": ("湯品", "有湯"),
    "點心": ("點心", "小吃"),
    "甜點": ("甜點", "甜品", "甜食"),
    "鴨肉": ("鴨肉", "鴨"),
    "羊肉": ("羊肉", "羊"),
    "炸": ("炸物", "油炸"),
}
# Words that begin with a one-character category word but mean something else (「不要雞蛋」 is not 「不要雞」).
CATEGORY_IGNORE = re.compile("雞蛋|鴨蛋|牛奶|牛油|牛軋|牛蒡|牛番茄|雞粉|鴨血|"
                             "麵包|麵粉|麵糊|麵團|麵糰|麵皮|麵衣|湯汁|湯匙|湯圓|湯包")
MEAT_TAGS = ("豬肉", "牛肉", "雞肉", "海鮮", "鴨肉", "羊肉")
KIND_TAGS = ("麵", "飯", "湯", "甜點", "飲料")
# Taste, cooking and occasion words (「辣的」、「早餐」、「天氣冷」). Every trait has the words people type and what a
# recipe needs to have it: one of these search words, one of these tags, or a dish name that fits the pattern.
# Recipes get their traits when the catalog is loaded (recipe["traits"]), so web/conditions.js only mirrors the words.
TRAITS = {
    "辣": ("辣|spicy", ("麻辣", "辣", "辣油", "乾辣椒", "川菜"), (), "辣|麻婆"),
    "烤": ("烤|grilled|roasted", ("炭烤", "烤"), (), "烤"),
    "炸": ("炸|deep.fried|fried snack", ("炸物", "炸"), ("炸",), "炸"),
    "蒸": ("蒸|steamed", ("蒸",), (), "蒸"),
    "滷": ("滷|魯味", ("滷", "滷汁", "滷味"), (), "滷"),
    "涼拌": ("涼拌|冷盤|冷菜", ("涼拌", "冷盤"), (), "涼拌"),
    "酥脆": ("酥脆|脆脆|香酥|crispy", ("外皮酥脆", "酥脆", "炸物", "炸", "酥皮"), ("炸",), "酥"),
    "甜": ("甜|dessert|sweet", ("甜湯", "甜", "甜點"), ("甜點",), ""),
    "湯": ("湯|soup", ("清湯", "羹湯", "甜湯"), ("湯",), "湯"),
    "冰涼": ("冰涼|冰的|涼的|涼涼|消暑|解渴|退火|夏天|天氣(?:很|好|太)?熱", ("消暑", "冰涼"), ("飲料",), "冰|愛玉|^仙草|涼麵"),
    "暖身": ("冬天|天氣(?:很|好|太)?冷|暖身|暖胃|熱熱的|熱湯|寒流|下雨|雨天|熱食|熱呼呼|熱騰騰|"
             "(?:想|要|來|吃|喝|點)(?:吃|喝|點|些|個|碗)*熱的", ("冬天", "進補"), (), "鍋$|燒仙草"),
    "早餐": ("早餐|早上|早點|breakfast", ("早餐", "早餐店"), (), ""),
    "宵夜": ("宵夜|消夜|半夜|深夜|晚上肚子", ("宵夜",), (), "粥|滷味|臭臭鍋|鹽酥雞"),
    "清淡": ("清淡|不油膩|不要太油|不油", ("清淡", "清湯", "燙青菜", "涼拌"), (), "清蒸|蒸蛋"),
    "進補": ("進補|補身|滋補|藥膳|坐月子|補冬", ("進補",), (), "四神|藥燉"),
    "伴手禮": ("伴手禮|送禮|禮盒|名產", ("伴手禮",), (), "月餅|蛋黃酥|鴨賞"),
    "蔬菜": ("蔬菜|青菜|吃菜|vegetable", ("燙青菜",), (),
             "花椰菜|高麗菜|空心菜|生菜|豆芽|茄子|小黃瓜|海帶|地瓜葉|香菇|杏鮑菇|苦瓜炒|絲瓜"),
}
# Somebody who asks for something warm does not want a cold drink, and the other way round.
OPPOSITES = {"暖身": "冰涼", "冰涼": "暖身"}
# 「不要辣」 leaves out the dishes that are known as hot. Other dishes with at least this much chili in a serving (as in
# many home recipes) stay, but move down.
CHILI = re.compile("辣椒|辣油|香辣醬|蒜蓉辣醬|朝天椒|小米椒")
CHILI_GRAMS = 1
# 「高蛋白」: every so many grams above HIGH_PROTEIN count like one preferred trait, at most PROTEIN_TRAITS of them.
PROTEIN_STEP, PROTEIN_TRAITS = 10, 2
# 「鹹的點心」 leaves out the sweet dishes, unless the sentence asks for something sweet as well.
SALTY = re.compile("鹹的|鹹點|鹹食|鹹味|鹹口味|吃鹹")
# Words that contain a trait word but mean something else.
TRAIT_IGNORE = re.compile("甜不辣|甜辣醬?|甜麵醬|辣椒醬|炸醬|酸甜|鮮甜|清甜|湯圓|湯包|湯種|湯汁|湯匙|鍋貼|sweet potato")
TRAIT_NEGATE = re.compile("(?:不要|不想吃|不能吃|不敢吃|不吃|不喝|沒有|避開|不會|不|(?<!特)別|(?<!不)怕)(太)?$")
# Category words that count only after a refusal (「不吃麵」); 「麵」 alone is in too many dish names.
REFUSED_KINDS = {"麵": ("麵",), "飯": ("飯",)}
# Phrases that ask for a kind of dish (「不吃牛肉的麵」、「清淡的湯」).
KIND_PHRASES = {"麵": ("的麵", "湯麵", "拌麵"), "飯": ("的飯", "有飯"), "湯": ("的湯", "喝湯", "湯的")}
# Ingredients people ask to leave out (「不要花生」、「對蝦過敏」): the words they type and the ingredient names that contain
# the food. The food is added to the excluded tags. Only the ingredients of the recipe are checked, so this is a help
# for choosing and no allergy advice.
AVOID = {
    "花生": ("花生", "花生"), "蛋": ("雞蛋|蛋", "蛋"), "奶": ("牛奶|鮮奶|奶製品|乳製品|乳糖|奶", "奶|煉乳|起司"),
    "芝麻": ("芝麻", "芝麻|麻油|香油|胡麻"), "香菜": ("香菜|芫荽", "香菜"), "洋蔥": ("洋蔥", "洋蔥"),
    "蔥": ("青蔥|蔥花|蔥", "^蔥|[^洋]蔥"), "蒜": ("大蒜|蒜頭|蒜", "蒜"), "薑": ("生薑|薑", "薑"),
    "九層塔": ("九層塔|羅勒", "九層塔|羅勒"), "韭菜": ("韭菜", "韭"), "芹菜": ("芹菜", "芹菜"),
    "菇": ("香菇|菇類|菇", "菇"), "紅蘿蔔": ("紅蘿蔔|胡蘿蔔", "紅蘿蔔"), "番茄": ("番茄|蕃茄", "番茄"),
    "苦瓜": ("苦瓜", "苦瓜"), "茄子": ("茄子", "茄子"), "青椒": ("青椒", "青椒"), "芋頭": ("芋頭", "芋[頭圓]"),
    "地瓜": ("地瓜|番薯", "地瓜$"), "豆腐": ("豆腐", "豆腐"), "蝦": ("蝦子|蝦仁|蝦", "蝦"),
    "蛤蜊": ("蛤蜊|蛤蠣", "蛤"), "蚵仔": ("蚵仔|牡蠣|蚵", "蚵"), "魷魚": ("魷魚", "魷魚"),
    "魚": ("魚", "^魚|[^魷]魚"), "內臟": ("內臟", "大腸|小腸|肥腸|肝|胗|鴨血"), "鴨血": ("鴨血", "鴨血"),
    "酒": ("酒精|酒", "酒"), "味精": ("味精", "味精|雞粉|鰹魚粉"),
    # Dried shrimp, bonito flakes and shacha sauce too, which do not make a dish a 海鮮 dish (no tag). Oyster sauce is left out.
    "海鮮": ("海鮮|海產|海味", "蝦|魚(?!膠)|沙茶|蛤|蚵|魷|花枝|[小中]卷|鎖管|透抽|章魚|干貝|瑤柱|蟹|海參"),
}
AVOID_START = re.compile("(?:不要|不想|不能|不敢|不愛|不吃|不喝|不含|不加|不放|沒有|避開|除了|別|去掉)(?:加|放|有|含|吃|喝|用|太多|任何)*|對")
AVOID_NEXT = re.compile("(?:、|和|跟|及|或|與|還有)")
AVOID_END = re.compile(r"$|[\s、,，。.!！?？;；的和跟及或與但且也類多要能有]|還有|料理|過敏|可以")
# 「有沒有雞肉料理」 asks for chicken: the 「沒有」 inside a question is no refusal.
QUESTION = re.compile("有沒有|要不要|能不能|會不會|可不可以")
REQUIRE_WORDS = ("含有", "要有", "包含", "需要有", "含")
PANTRY_PATTERN = re.compile(r"(?:冰箱(?:裡|里)?只?(?:有|剩下?)|我(?:手邊|家裡)?只?有|手邊只?有|家裡只?有|現有)([^。！？!?]*)")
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


def refused_foods(text):
    # Foods and categories named right after a refusal, with the part of the text: [(name, start, end), ...].
    # 「不要蛋和牛肉」 gives two, 「不要辣的牛肉料理」 none: only the taste is refused there.
    foods, kinds = [], CATEGORY_IGNORE.sub(lambda match: " " * len(match.group(0)), text)
    for start in AVOID_START.finditer(text):
        if start.group(0) == "對" and "過敏" not in text[start.end():start.end() + 14]:
            continue
        position = start.end()
        while True:
            hits = [(food, match.end()) for food, (typed, _) in AVOID.items() if (match := re.compile(typed).match(text, position))]
            hits = [hit for hit in hits if AVOID_END.match(text, hit[1])]
            hits += [(tag, position + len(word)) for tag, words in CATEGORIES.items()
                     for word in (*words, *REFUSED_KINDS.get(tag, ())) if kinds.startswith(word, position)
                     and (tag not in REFUSED_KINDS or AVOID_END.match(text, position + len(word)))]
            if not hits:
                break
            food, end = max(hits, key=lambda hit: hit[1])
            foods.append((food, start.start(), end + 2 * text.startswith("過敏", end)))
            following = AVOID_NEXT.match(text, end)
            if not following:
                break
            position = following.end()
    return foods


def has_food(recipe, food):
    return any(re.search(AVOID[food][1], item["name"]) for item in recipe["ingredients"])


# Foods the text names (「有蛋 有蚵仔」), for the fit of a dish (retrieval.fit_results). One character (蛋) counts only
# where a word begins and ends.
FOOD_START = re.compile(r"(?:^|[\s、,，有加含和跟與及或用包放配是吃想])$")
NOT_ONE_FOOD = ("海鮮", "內臟", "酒", "味精")
# In a sentence a food with one of these words after it is another food: 「花生粉」 and 「豆腐乳」 do not name 花生 and 豆腐.
PRODUCT = "(?:粉|乳|皮(?!蛋)|油(?![條炸麵菜飯豆])|醬|漿)"
OTHER_NAMES = {"蛤蜊": ("文蛤",), "蚵仔": ("鮮蚵",)}
FOOD_FILLER = re.compile(r"[\s、,，。.!！?？]|有|加|含|和|跟|與|及|或|用|包|想吃|想喝|我|要|的|做|料理|菜|小吃|食物|東西|點心|可以")


def food_words(recipes):
    # Every ingredient name of the recipes that is a food (no seasonings), longest first.
    words = {name for recipe in recipes for item in recipe["ingredients"] if not is_staple(item) for name in _names(item)}
    return sorted((word for word in words if re.fullmatch("[一-鿿]{2,}", word)), key=lambda word: (-len(word), word))


def named_foods(text, words, dish_names=()):
    # Foods in the text, in order: keys of AVOID or ingredient names. words: food_words. Foods inside a dish name
    # (「雞蛋糕」) do not count.
    text, foods, position = normalize(text), [], 0
    for name in sorted(dish_names, key=len, reverse=True):
        text = text.replace(name, "#" * len(name))
    while position < len(text):
        hits = [(match.end() - position, food) for food, (typed, _) in AVOID.items() if food not in NOT_ONE_FOOD
                and (match := re.compile(typed).match(text, position))
                and (match.end() - position >= 2 or (FOOD_START.search(text[:position]) and AVOID_END.match(text, match.end())))]
        hits += [(len(word), word) for word in words if text.startswith(word, position)]
        hits += [(length + 1, text[position:position + length + 1]) for length, _ in hits
                 if length >= 2 and re.compile(PRODUCT).match(text, position + length)]
        if hits:
            length, food = max(hits, key=lambda hit: hit[0])
            foods += [food] if food not in foods else []
            position += length
        else:
            position += 1
    return foods


def only_foods(text, foods):
    # The text is nothing but a list of foods (「有番茄和蛋」), no description of a dish.
    text = normalize(text)
    for food in foods:
        text = re.sub(AVOID[food][0] if food in AVOID else re.escape(food), "", text)
    return bool(foods) and not FOOD_FILLER.sub("", text)


# Different foods with similar names. A food in front of another word is usually something else (地瓜粉 is a flour, 豆腐乳 a
# sauce, 芋圓 no 芋頭), a food after another word is usually a kind of it (嫩豆腐, 小番茄). OTHER_FOODS are the exceptions
# to the second rule, CUTS the words after a food that only say how it is cut.
OTHER_FOODS = ("臭豆腐", "杏仁豆腐", "魷魚", "章魚", "墨魚", "玉米", "糯米粉", "在來米粉", "玉米粉", "紅蘿蔔", "胡蘿蔔", "鮮奶油", "小白菜")
CUTS = re.compile("(?:片|絲|丁|塊|粒|碎|末|泥|茸|糜|仁|段|節|卷|柳|肚|排|頭|子|籽|肉|茶葉|茶湯|罐頭)*")


def hide_other_foods(text, food):
    # The text without the OTHER_FOODS whose names contain the food.
    for other in OTHER_FOODS:
        if other != food and food in other:
            text = text.replace(other, "#" * len(other))
    return text


def same_food(food, name):
    # The ingredient `name` is the food or a kind or cut of it: 地瓜 and 地瓜塊, 豆腐 and 嫩豆腐, but not 地瓜粉 or 臭豆腐.
    name = hide_other_foods(name, food)
    at = name.find(food)
    return at >= 0 and bool(CUTS.fullmatch(name, at + len(food)))


def text_names_food(text, food):
    # A sentence or dish name contains the food and not only another food with a similar name.
    return bool(re.search(re.escape(food) + f"(?!{PRODUCT})", hide_other_foods(text, food)))


def has_named_food(recipe, food):
    # The dish has the food in its name, search words, meat tags or ingredients (「虱目魚」 counts for 「虱目魚肚」).
    texts = [recipe["title"], *recipe.get("search_terms", ())]
    names = [name for item in recipe["ingredients"] for name in _names(item)]
    if any(tag in food and tag in recipe.get("tags", ()) for tag in MEAT_TAGS):
        return True
    if len(food) == 1:
        return any(re.search(AVOID[food][1], text) for text in (*texts, *names))
    words = [word for word in AVOID[food][0].split("|") if len(word) >= 2] if food in AVOID else [food]
    words += OTHER_NAMES.get(food, ())
    return (any(text_names_food(text, word) for text in texts for word in words)
            or any(same_food(word, name) or (len(name) >= 2 and same_food(name, word)) for name in names for word in words))


NUMBER = r"(\d+|[一二兩三四五六七八九十]{1,3})"
# A time counts as a limit with 「以內」 (or 「不超過」 before it), or when it says how long the cooking takes.
WITHIN = re.compile("以內|之內|內|以下")
READY = re.compile(r"\s*就?(?:可以|可|能夠|能)?(?:做|煮|完成|上桌|搞定|解決)")
# 「30 分鐘內可以解決」: these words belong to the limit and say nothing about the food.
DONE = re.compile(r"\s*就?(?:可以|可|能夠|能)?(?:做好|煮好|完成|上桌|搞定|解決)")


def parse_conditions(query):
    text = QUESTION.sub(lambda match: ("有" if match.group(0) == "有沒有" else "").ljust(len(match.group(0))), normalize(query))
    found = {
        "max_minutes": None,
        "max_kcal": None,
        "min_protein": None,
        "people": None,
        "require_tags": [],
        "prefer_tags": [],
        "exclude_tags": [],
        "prefer_traits": [],
        "exclude_traits": [],
        "pantry": [],
        "spans": [],
    }

    def mark(match):
        found["spans"].append(match.span())

    for match in re.finditer(r"(?:不超過|不要超過|少於|低於|小於|在)?\s*(?:" + NUMBER + r"\s*分(?:鐘)?|(半|" + NUMBER[1:-1] + r")\s*個?(半)?\s*小時(半)?)"
                             r"\s*(?:以內|之內|內|以下)?", text):
        minutes, hours, *halves = match.groups()
        if hours:
            minutes = 30 if hours == "半" else 60 * (parse_number(hours) or 0) + 30 * any(halves)
        else:
            minutes = parse_number(minutes)
        if minutes and (match.group(0).strip()[0] in "不少低小在" or WITHIN.search(match.group(0)) or READY.match(text, match.end())):
            found["max_minutes"] = minutes
            done = DONE.match(text, match.end())
            found["spans"].append((match.start(), done.end() if done else match.end()))
    if found["max_minutes"] is None:
        match = re.search(r"快速|快手|簡單|省時", text)
        if match:
            found["max_minutes"] = QUICK_MINUTES
            mark(match)

    match = re.search(r"(?:不超過|不要超過|少於|低於|小於)?\s*" + NUMBER + r"\s*(?:大卡|kcal|卡)(?!\s*以上)\s*(?:以內|之內|內|以下)?", text)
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

    if re.search(r"素食|吃素|不吃肉|蔬食|全素|純素|素菜|素的|(?:沒有|不要|不含|無)肉(?![片絲燥羹圓排鬆末骨包粽丸醬桂])", text):
        # Recipes carry a 素食 tag when no ingredient is meat, seafood or an animal-based seasoning.
        found["require_tags"].append("素食")

    refused = refused_foods(text)
    kinds = CATEGORY_IGNORE.sub(lambda match: " " * len(match.group(0)), text)
    for tag, words in CATEGORIES.items():
        for word in (*words, *KIND_PHRASES.get(tag, ())):
            for match in re.finditer(re.escape(word), kinds):
                if any(start <= match.start() < end for _, start, end in refused):
                    continue
                before = kinds[max(0, match.start() - 4):match.start()]
                if any(before.endswith(req) for req in REQUIRE_WORDS):
                    bucket = "require_tags"
                elif len(word) >= 2:
                    bucket = "prefer_tags"
                else:
                    continue
                if tag not in found[bucket]:
                    found[bucket].append(tag)
    for food, start, end in refused:
        if food not in found["exclude_tags"]:
            found["exclude_tags"].append(food)
        if found["spans"] and found["spans"][-1][0] == start:
            found["spans"].pop()
        found["spans"].append((start, end))
    found["prefer_tags"] = [tag for tag in found["prefer_tags"]
                            if tag not in found["require_tags"] and tag not in found["exclude_tags"]]
    found["require_tags"] = [tag for tag in found["require_tags"] if tag not in found["exclude_tags"]]

    plain = TRAIT_IGNORE.sub(lambda match: " " * len(match.group(0)), text)
    for trait, (words, *_) in TRAITS.items():
        match = re.search(words, plain)
        # 「不要炸物」 is already covered by the tag of the same name.
        if match and trait not in found["exclude_tags"]:
            refused = TRAIT_NEGATE.search(plain[max(0, match.start() - 4):match.start()])
            # 「不要太甜」 still allows sweet dishes, and how sweet a dish is is not recorded; 「不要太辣」 means not hot.
            if refused and refused.group(1) and trait != "辣":
                continue
            if refused and not any(start <= match.start() < end for start, end in found["spans"]):
                # The models do not understand a refusal: 「不要辣」 would find the hot dishes.
                found["spans"].append((match.start() - len(refused.group(0)), match.end()))
            found["exclude_traits" if refused else "prefer_traits"].append(trait)
    match = SALTY.search(plain)
    if match and "甜" not in plain and not TRAIT_NEGATE.search(plain[max(0, match.start() - 4):match.start()]):
        found["exclude_traits"].append("甜")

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
    labels += [f"不要{trait}" for trait in found["exclude_traits"]]
    if found["pantry"]:
        labels.append("冰箱食材：" + "、".join(found["pantry"]))
    return labels


# One character that is a food of its own; other single characters left over (「我」) say nothing.
FOOD_CHARACTERS = "湯麵飯粥茶蛋魚蝦雞豬牛羊鴨冰"


def _without_conditions(query, found):
    text = normalize(query)
    for start, end in sorted(found["spans"], reverse=True):
        text = text[:start] + " " + text[end:]
    return text


def clean_query(query, found):
    # Drop condition phrases so the embedding focuses on the food itself.
    text = _without_conditions(query, found)
    text = re.sub(r"[，,、。\s]+", " ", text)
    text = re.sub(r"(?:^| )的(?=\S|$)", " ", text).strip()  # 「500 大卡以下的湯」 leaves 「的湯」
    return text if len(text) >= 2 or (text and text in FOOD_CHARACTERS) else normalize(query)


# What is left of a text that only says how a dish must be, once the conditions are taken out (「素食料理」, 「推薦不要辣的」).
CONDITION_FILLER = re.compile(FOOD_FILLER.pattern + "|吃|喝|想|找|推薦|適合|什麼|甚麼|台灣|一道|幾道|一些|午餐|晚餐|正餐|幫|請|給|嗎|呢|好|列出來|列出|列|顯示|告訴|介紹|查|搜尋|看看|看|所有|全部|哪些|哪|每一道|都|能|來|道|種|而且|並且|同時|也")
VEGETARIAN = re.compile("素食|吃素|不吃肉|蔬食|全素|純素|素菜|素的|(?:沒有|不要|不含|無)肉")
# What a text without a dish is compared with (「不要辣」, 「30 分鐘內」), so that typical dishes come first.
TYPICAL_DISH = "台灣小吃"


def only_conditions(query, found):
    # The text names no dish, food or taste, only what a dish must keep to (「素食」, 「不要辣」, 「30 分鐘內」): every dish that
    # meets the conditions fits equally well.
    # 「小吃」 is what the whole catalogue is about, not a kind of dish.
    kinds = set(found["prefer_tags"]) - ({"點心"} if "小吃" in query else set())
    if kinds or found["prefer_traits"] or found["pantry"] or set(found["require_tags"]) - {"素食"}:
        return False
    if not (found["spans"] or found["require_tags"] or found["exclude_traits"]):
        return False
    return not CONDITION_FILLER.sub("", SALTY.sub("", VEGETARIAN.sub("", _without_conditions(query, found))))


def embedded_text(query, found):
    # The text that is compared with the dishes.
    text = clean_query(query, found)
    if not only_conditions(query, found) or CONDITION_FILLER.sub("", _without_conditions(query, found)):
        return text
    # 「高蛋白」 and 「清爽」 alone say something about a dish, a time or a refusal does not.
    return text if text == normalize(query) and (found["min_protein"] or found["max_kcal"] == LOW_KCAL) else TYPICAL_DISH


def _names(item):
    return [normalize(item["name"])] + [normalize(alias) for alias in item.get("aliases", [])]


def is_staple(item):
    # Seasonings and water: most kitchens have them, so they are neither "have" nor "missing".
    if item["nutrient_id"] == "water":
        return True
    return any(hint in item["name"] for hint in STAPLE_HINTS) and not STAPLE_EXCEPTIONS.search(item["name"])


# 「雞」 in the fridge is chicken, not an egg.
POULTRY = {"雞": re.compile("雞(?!蛋)"), "鴨": re.compile("鴨(?!皮蛋)")}


def pantry_match(food, name):
    # Whether a food of the fridge can be used as the ingredient `name`: 雞腿 for 雞腿肉 and 蛋 for 蛋黃, but not 地瓜粉 for
    # 地瓜 or 豆腐 for 豆腐乳.
    if food == name:
        return True
    if food in POULTRY:
        return bool(POULTRY[food].search(name))
    if len(food) == 1 and food in AVOID:
        return bool(re.search(AVOID[food][1], name))
    # A one-character name (雞) must not match a longer pantry word (雞蛋).
    return (food in name and text_names_food(name, food)) or (len(name) >= 2 and name in food and text_names_food(food, name))


def pantry_coverage(recipe, pantry):
    # Return (have, missing) over the recipe's non-staple ingredients.
    have, missing = [], []
    for item in recipe["ingredients"]:
        if is_staple(item):
            continue
        names = _names(item)
        matched = any(pantry_match(food, name) for food in pantry for name in names)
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
        if tag in tags or (tag in AVOID and has_food(recipe, tag)):
            passes = False
            reasons.append(f"✗ 含{tag}")
    for tag in found["prefer_tags"]:
        if tag in tags:
            reasons.append(f"✓ {tag}")
    traits = recipe.get("traits", ())
    for trait in found["exclude_traits"]:
        if trait in traits:
            passes = False
            reasons.append(f"✗ {trait}")
    for trait in found["prefer_traits"]:
        if trait in traits and trait not in found["prefer_tags"] and trait not in found["require_tags"]:
            reasons.append(f"✓ {trait}")
    return passes, reasons


def recipe_traits(recipe):
    terms, tags = set(recipe.get("search_terms", [])), set(recipe.get("tags", []))
    title = TRAIT_IGNORE.sub(" ", recipe["title"])
    return [trait for trait, (_, has_terms, has_tags, name) in TRAITS.items()
            if terms & set(has_terms) or tags & set(has_tags) or (name and re.search(name, title))]


def preferences(recipe, found):
    # (preferred tags, preferred traits) of the query that the recipe has. Both only move a recipe up the list; a trait
    # that is the opposite of a preferred one moves it down. Chili (「不要辣」) and protein (「高蛋白」) count like traits.
    # 「湯」 alone means a savoury soup: a sweet one (紅豆湯) has the trait, but gets no point for it.
    traits = set(recipe.get("traits", []))
    if "湯" in found["prefer_traits"] and not {"甜", "冰涼"} & set(found["prefer_traits"]) and "甜" in traits:
        traits.discard("湯")
    score = sum((trait in traits) - (OPPOSITES.get(trait) in traits) for trait in found["prefer_traits"])
    if "辣" in found["exclude_traits"]:
        score -= any(CHILI.search(item["name"]) and item["grams"] / recipe["servings"] >= CHILI_GRAMS for item in recipe["ingredients"])
    if found["min_protein"]:
        extra = (recipe["nutrition"]["protein"] - found["min_protein"]) / PROTEIN_STEP
        score += min(PROTEIN_TRAITS, max(0, extra))
    return len(set(recipe.get("tags", [])) & set(found["prefer_tags"])), score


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
