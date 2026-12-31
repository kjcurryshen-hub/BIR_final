# Reading a meal photo with Gemini (Google's API, a pre-trained model): which foods are on it and how much of each.
#
#   GeminiReader(recipes, sides, key).read(photo, message) -> {"items": [...], "by": "Gemini", "reference": "筷子"}
#
# The items look like those of plates.PlateReader, so the chat page shows both the same way. Gemini only names the foods and
# says whether a portion is small, medium or large: the nutrition comes from the project's own data. For a food that is not
# in the data, Gemini's own estimate is used; the item then carries it as "food", and the page marks it 「Gemini 估計」.
#
# Only used when the environment variable GEMINI_API_KEY is set. The photo is sent to Google. Without the key, or when
# Gemini cannot be reached (VisionError), the chat uses SAM 2.1 and CLIP on this computer instead (plates.py).

import json
import logging
import os
import re
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from chat import PORTIONS, clean_food, normalize

KEY_NAME = "GEMINI_API_KEY"
MODEL_KEY = "GEMINI_MODEL"
MODEL = "gemini-3.5-flash-lite"   # the small fast one; it has a free tier
URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
TIMEOUT = 25
BUSY = (500, 503)           # worth one more try
MOST_FOODS = 12
SIDE = "配菜/"              # in front of the foods of a bento in the list: 炒飯 is a dish and also a food of a bento
PHOTO_RE = re.compile(r"data:(image/(?:jpeg|png|webp));base64,(.+)", re.DOTALL)
NUMBERS = ("grams", "kcal", "protein", "fat", "carbs")

# Things of a known size that can be next to the food.
REFERENCES = ("筷子", "湯匙", "叉子", "硬幣", "卡片")
NO_REFERENCE = "無"

SCHEMA = {"type": "OBJECT", "required": ["reference", "foods"], "propertyOrdering": ["reference", "foods"], "properties": {
    "reference": {"type": "STRING", "enum": [NO_REFERENCE, *REFERENCES]}, "foods": {"type": "ARRAY", "items": {
    "type": "OBJECT",
    "required": ["name", "listed", "portion", "count", "sure", "box", *NUMBERS],
    "propertyOrdering": ["name", "listed", "portion", "count", "sure", "box", *NUMBERS],
    "properties": {
        "name": {"type": "STRING", "description": "台灣常用的繁體中文菜名"},
        "listed": {"type": "STRING", "description": "清單裡同一種食物的名稱，照抄；清單裡沒有就留空字串"},
        "portion": {"type": "STRING", "enum": list(PORTIONS)},
        "count": {"type": "NUMBER"},
        "sure": {"type": "BOOLEAN"},
        "box": {"type": "ARRAY", "items": {"type": "INTEGER"}, "description": "[ymin, xmin, ymax, xmax]，0 到 1000"},
        **{key: {"type": "NUMBER"} for key in NUMBERS}}}}}}

PROMPT = """你要幫使用者記錄這一餐。看照片，列出每一樣看得到的食物和飲料。

規則：
- 每種食物只列一次，最多 {most} 樣。餐具、包裝、裝飾、桌上的調味料不要列。照片裡沒有食物就回傳空的清單。
- 一整碗或一整盤的料理（例如牛肉麵、滷肉飯）算一樣，不要拆成食材。便當、自助餐盤要把每一格的菜分開列，白飯也算一樣。
- 同一塊肉切開或分成幾處時算一樣，box 和份量要包含全部。看得到腿骨或棒棒腿的是雞腿（清單裡選「滷雞腿」或「炸雞腿」），去骨、切成片的才是雞腿排。
- 列完再看一次整張照片，補上漏掉的：壓在肉或飯下面的、顏色深的、只有一點點的配菜。黑色或墨綠色的細絲多半是海帶，筍絲是淺黃到淺褐色。
- listed：食物和下面清單裡的某一項是同一種時，照抄那個名稱。「{side}」開頭的是便當或餐盤裡的一小份配菜，其他是店家的一整份。只是有點像、其實是別的食物時留空字串，不要硬選。
- reference：先找照片裡完整拍到、可以比大小的東西（{references}），選最清楚的一種；都沒有就填「{nothing}」。
- 有 reference 時，先用它估碗盤的實際寬度（筷子大約 20 到 23 公分，湯匙大約 13 到 18 公分），再判斷 portion。菜在照片裡看起來大或小，可能只是拍得近或遠，不能當成份量多或少。
- portion：和一般店家的一份（配菜則是便當裡常見的一份）相比，small 是明顯比較少，large 是明顯比較多，其他都是 medium。
- count：有幾份。蛋、水餃、飲料以外，通常是 1。滷蛋切成兩半算 1 顆。水餃、小籠包一盤算 1 份。
- sure：看不清楚、或可能是別種食物時是 false。
- box：這樣食物在照片裡的範圍。
- grams、kcal、protein、fat、carbs：只有 listed 是空字串時才要估，填照片裡這樣食物全部加起來的可食重量（公克）、熱量（大卡）、蛋白質、脂肪、碳水（公克）。listed 有填時全部填 0。

清單：
{names}
"""


class VisionError(Exception):
    # The message is shown to the user, in front of the answer of the models on this computer.
    pass


def api_key():
    return os.environ.get(KEY_NAME, "").strip()


def model_name():
    name = os.environ.get(MODEL_KEY, "").strip() or MODEL
    return name if re.fullmatch(r"[\w.-]+", name) else MODEL


def fetch_gemini(body, key, model):
    if not (key.isascii() and key.isprintable()):   # for example 「你的金鑰」 copied from the README
        raise VisionError(f"{KEY_NAME} 不是有效的金鑰")
    request = Request(URL.format(model=model), json.dumps(body).encode("utf-8"), method="POST",
                      headers={"Content-Type": "application/json", "x-goog-api-key": key})
    for again in (True, False):
        try:
            with urlopen(request, timeout=TIMEOUT) as response:
                return json.loads(response.read())
        except HTTPError as error:
            if error.code in BUSY and again:
                time.sleep(1)
                continue
            # Google's own words are only for the console: the key is never part of them.
            logging.warning("Gemini %s：%s", error.code, error.read()[:500].decode("utf-8", "replace"))
            reason = {429: "Gemini 的免費額度暫時用完了", 404: f"找不到 Gemini 模型 {model}",
                      400: f"Gemini 不接受這次查詢，請檢查 {KEY_NAME}", 401: f"Gemini 不接受 {KEY_NAME}",
                      403: f"Gemini 不接受 {KEY_NAME}"}.get(error.code, "Gemini 現在很忙")
            raise VisionError(reason) from error
        except (URLError, TimeoutError, OSError, ValueError) as error:
            raise VisionError("現在連不上 Gemini") from error


class GeminiReader:
    # recipes: the dishes of the site. sides: the foods of a bento (catalog.load_side_dishes). fetch: for tests.
    def __init__(self, recipes, sides, key, model=None, fetch=fetch_gemini):
        self.key, self.model, self.fetch = key, model or model_name(), fetch
        self.foods = {food["id"]: food for food in [*recipes, *sides]}
        self.names = [*(recipe["title"] for recipe in recipes), *(SIDE + side["title"] for side in sides)]
        self.ids = {}
        # The title of a dish goes before the other names of any food.
        for key_of in (lambda food: [food["title"]], lambda food: food.get("aliases", [])):
            for group, prefix in ((recipes, ""), (sides, SIDE)):
                for food in group:
                    for name in key_of(food):
                        self.ids.setdefault(normalize(prefix + name), food["id"])

    def body(self, photo, message=""):
        found = PHOTO_RE.fullmatch(photo)
        if not found:
            raise ValueError("請上傳 JPG、PNG 或 WebP 照片。")
        text = PROMPT.format(most=MOST_FOODS, side=SIDE, names="、".join(self.names),
                             references="、".join(REFERENCES), nothing=NO_REFERENCE)
        if message:
            text += f"\n使用者和照片一起傳來的話，只用來判斷是什麼食物、有多少：「{message}」\n"
        return {"contents": [{"role": "user", "parts": [{"inlineData": {"mimeType": found.group(1), "data": found.group(2)}},
                                                        {"text": text}]}],
                "generationConfig": {"temperature": 0, "maxOutputTokens": 4096, "responseMimeType": "application/json",
                                     "responseSchema": SCHEMA}}

    def food_id(self, listed, name):
        # The name Gemini copied from the list; else its own name when that is exactly a food of the site.
        for text in (listed, SIDE + listed if listed else "", name):
            found = self.ids.get(normalize(text).strip()) if text else None
            if found:
                return found
        return None

    def item(self, seen):
        # One food of the answer as an item of the chat, or None when it cannot be used.
        name, listed = (str(seen.get(key) or "").strip() for key in ("name", "listed"))
        found = self.food_id(listed, name)
        item = {"id": found, "portion": seen.get("portion") if seen.get("portion") in PORTIONS else "medium",
                "count": servings(seen.get("count")), "outlines": outline(seen.get("box")), "others": [],
                "sure": seen.get("sure") is not False}
        if found:
            return item
        food = clean_food({"title": name, "grams": seen.get("grams"), "nutrition": {key: seen.get(key) for key in NUMBERS[1:]}})
        if not food:
            return None
        # The estimate is already for all of it.
        return {**item, "id": food["id"], "food": food, "portion": "medium", "count": 1.0}

    def read(self, photo, message=""):
        answer = self.fetch(self.body(photo, message), self.key, self.model)
        try:
            parts = answer["candidates"][0]["content"]["parts"]
            found = json.loads("".join(part.get("text", "") for part in parts if not part.get("thought")))
            seen = [food for food in found["foods"] if isinstance(food, dict)]
        except (KeyError, IndexError, TypeError, ValueError, AttributeError) as error:
            raise VisionError("Gemini 沒有看懂這張照片") from error
        items = []
        for item in map(self.item, seen[:MOST_FOODS]):
            if not item:
                continue
            same = next((old for old in items if old["id"] == item["id"]), None)
            if same:   # 「排骨」 and 「炸排骨」 can be the same food here: one row, both places
                same["count"] = min(20.0, same["count"] + item["count"])
                same["outlines"] += item["outlines"]
            else:
                items.append(item)
        reference = found.get("reference")
        return {"items": items, "by": "Gemini", "reference": reference if reference in REFERENCES else ""}


def servings(value):
    # Half servings, at least a half and at most 20.
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value < 1000:
        return 1.0
    return min(20.0, max(0.5, round(value * 2) / 2))


def outline(box):
    # [ymin, xmin, ymax, xmax] in thousandths of the photo as the corners the page draws.
    if not isinstance(box, list) or len(box) != 4 or not all(isinstance(value, (int, float)) for value in box):
        return []
    top, left, bottom, right = (int(min(1000, max(0, value))) for value in box)
    return [[[left, top], [right, top], [right, bottom], [left, bottom]]] if right - left > 5 and bottom - top > 5 else []
