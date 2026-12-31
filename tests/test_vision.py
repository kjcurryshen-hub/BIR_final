# Photos read by Gemini (vision.py) and what the chat makes of them. A fake answer stands in for Google: no network, no key.

import io
import json
import logging
import unittest
from unittest import mock
from urllib.error import HTTPError, URLError

import app
import catalog
import chat
import vision

RECIPES = catalog.load_catalog()["recipes"]
SIDES = catalog.load_side_dishes(RECIPES)["sides"]
BY_ID = {food["id"]: food for food in [*RECIPES, *SIDES]}
PHOTO = "data:image/jpeg;base64,QUJD"


def food(name, listed="", portion="medium", count=1, sure=True, box=(100, 200, 500, 600), **numbers):
    return {"name": name, "listed": listed, "portion": portion, "count": count, "sure": sure, "box": list(box),
            **dict.fromkeys(vision.NUMBERS, 0), **numbers}


PIZZA = food("瑪格麗特披薩", grams=300, kcal=780, protein=33, fat=30, carbs=95)


def answer(*foods):
    return {"candidates": [{"content": {"parts": [{"text": json.dumps({"foods": list(foods)})}]}}]}


def reader(*foods, sent=None):
    def fetch(body, key, model):
        if sent is not None:
            sent.append((body, key, model))
        return answer(*foods)
    return vision.GeminiReader(RECIPES, SIDES, "key", fetch=fetch)


class FakeIndex:
    # The models on this computer: always 牛肉麵.
    def __init__(self):
        self.asked = 0

    def recognize(self, photo):
        self.asked += 1
        return {"results": [{"id": "beef-noodles", "score": .9}], "threshold": .7, "uncertain": False}


def ask(gemini, message="", context=None, photo=PHOTO, index=None):
    return app.chat_answer(index or FakeIndex(), RECIPES, message, photo, context or {}, SIDES, None, gemini)


class ReaderTest(unittest.TestCase):
    def test_request(self):
        sent = []
        reader(sent=sent).read(PHOTO, "飯只吃一半")
        body, key, model = sent[0]
        picture, text = body["contents"][0]["parts"]
        self.assertEqual(picture, {"inlineData": {"mimeType": "image/jpeg", "data": "QUJD"}})
        self.assertIn("牛肉麵", text["text"])
        self.assertIn("配菜/滷蛋", text["text"])
        self.assertIn("「飯只吃一半」", text["text"])
        self.assertEqual((key, model), ("key", vision.MODEL))
        self.assertNotIn("key", json.dumps(body["generationConfig"]))
        with self.assertRaises(ValueError):
            reader().read("data:text/plain;base64,QUJD")

    def test_names_of_the_site(self):
        read = reader()
        self.assertEqual(read.food_id("牛肉麵", "紅燒牛肉麵"), "beef-noodles")
        self.assertEqual(read.food_id("配菜/炒飯", "炒飯"), "side-fried-rice")
        self.assertEqual(read.food_id("炒飯", "炒飯"), "fried-rice")
        self.assertEqual(read.food_id("滷蛋", ""), read.food_id("滷蛋", "滷蛋"))
        self.assertIsNone(read.food_id("", "瑪格麗特披薩"))
        self.assertIsNone(read.food_id("不在清單的菜", "披薩"))

    def test_strange_answers_are_made_safe(self):
        items = reader(food("牛肉麵", "牛肉麵", portion="huge", count=-3, box=(5, 5, 5, 5)), "text", food("披薩", kcal=99999, grams=100),
                       food("怪東西", kcal=100)).read(PHOTO)["items"]
        self.assertEqual([(item["id"], item["portion"], item["count"], item["outlines"]) for item in items],
                         [("beef-noodles", "medium", 1.0, [])])
        self.assertEqual([vision.servings(value) for value in (True, "2", 0.2, 1.3, 2, 500)], [1, 1, .5, 1.5, 2, 20])
        self.assertEqual(vision.outline([0, 100, 2000, 300]), [[[100, 0], [300, 0], [300, 1000], [100, 1000]]])

    def test_same_food_twice_is_one_row(self):
        items = reader(food("滷蛋", "配菜/滷蛋"), food("蛋", "配菜/滷蛋", box=(0, 0, 90, 90))).read(PHOTO)["items"]
        self.assertEqual([(item["count"], len(item["outlines"])) for item in items], [(2.0, 2)])

    def test_unreadable_answer(self):
        for wrong in ({}, {"promptFeedback": {"blockReason": "SAFETY"}}, {"candidates": [{"finishReason": "MAX_TOKENS"}]},
                      {"candidates": [{"content": {"parts": [{"text": '{"foods": ['}]}}]}):
            with self.assertRaises(vision.VisionError):
                vision.GeminiReader(RECIPES, SIDES, "key", fetch=lambda *_: wrong).read(PHOTO)


class FetchTest(unittest.TestCase):
    def setUp(self):
        logging.disable(logging.CRITICAL)
        self.addCleanup(logging.disable, logging.NOTSET)

    def error(self, code):
        return HTTPError("https://x", code, "", {}, io.BytesIO(b"{}"))

    def test_errors_have_a_reason(self):
        for problem, words in ((self.error(429), "額度"), (self.error(403), vision.KEY_NAME), (self.error(404), "找不到"),
                               (URLError("x"), "連不上"), (TimeoutError(), "連不上")):
            with mock.patch.object(vision, "urlopen", side_effect=problem) as opened, self.assertRaises(vision.VisionError) as caught:
                vision.fetch_gemini({}, "secret", "m")
            self.assertIn(words, str(caught.exception))
            self.assertNotIn("secret", str(caught.exception))
            self.assertEqual(opened.call_count, 1)

    def test_busy_is_tried_again(self):
        with mock.patch.object(vision, "urlopen", side_effect=[self.error(503), io.BytesIO(b'{"a": 1}')]) as opened, \
                mock.patch.object(vision.time, "sleep"):
            self.assertEqual(vision.fetch_gemini({}, "secret", "m"), {"a": 1})
        request = opened.call_args.args[0]
        self.assertNotIn("secret", request.full_url)
        self.assertEqual(request.get_header("X-goog-api-key"), "secret")

    def test_model_name(self):
        for name, wanted in (("", vision.MODEL), ("gemini-x", "gemini-x"), ("../x", vision.MODEL)):
            with mock.patch.dict(vision.os.environ, {vision.MODEL_KEY: name}):
                self.assertEqual(vision.model_name(), wanted)


class ChatTest(unittest.TestCase):
    def test_several_foods_use_our_nutrition(self):
        index = FakeIndex()
        result = ask(reader(food("白飯", "配菜/白飯", "large"), food("滷蛋", "配菜/滷蛋", count=2, kcal=999)), index=index)
        card = result["cards"][0]
        self.assertEqual(card["type"], "plate")
        wanted = round(BY_ID["side-rice"]["nutrition"]["kcal"] * 1.3 + BY_ID["side-braised-egg"]["nutrition"]["kcal"] * 2)
        self.assertEqual(card["total"]["kcal"], wanted)
        self.assertEqual(len(card["foods"][0]["outline"][0]), 4)
        self.assertEqual(index.asked, 0)

    def test_one_dish(self):
        result = ask(reader(food("牛肉麵", "牛肉麵", "small", sure=False)))
        self.assertEqual((result["cards"][0]["type"], result["cards"][0]["portion"]), ("dish", "small"))
        self.assertIn("可能是", result["reply"])
        why = ask(None, "為什麼是這道？", result["context"], photo=None)
        self.assertIn("Gemini", why["reply"])
        added = ask(None, "加到這一餐", result["context"], photo=None)
        self.assertEqual(added["context"]["meal"], [{"id": "beef-noodles", "portion": "small", "count": 1.0}])

    def test_food_outside_the_database(self):
        result = ask(reader(PIZZA, food("珍珠奶茶", "珍珠奶茶")))
        row = result["cards"][0]["foods"][0]
        self.assertEqual((row["title"], row["kcal"], row["grams"], row["source"]), ("瑪格麗特披薩", 780, 300, chat.ESTIMATE))
        self.assertIn("不在圖鑑裡", result["reply"])
        # The page sends the context back as JSON, where 33.0 becomes 33.
        context = json.loads(json.dumps(result["context"]).replace(".0,", ",").replace(".0}", "}"))
        half = ask(None, "瑪格麗特披薩只吃一半", context, photo=None)
        self.assertEqual(half["cards"][0]["foods"][0]["kcal"], round(780 * .7))
        meal = ask(None, "加到這一餐", half["context"], photo=None)
        self.assertEqual([item["title"] for item in meal["cards"][0]["items"]], ["瑪格麗特披薩", "珍珠奶茶"])
        gone = ask(None, "拿掉瑪格麗特披薩", meal["context"], photo=None)
        self.assertEqual([item["id"] for item in gone["context"]["meal"]], ["bubble-tea"] if "bubble-tea" in BY_ID else
                         [recipe["id"] for recipe in RECIPES if recipe["title"] == "珍珠奶茶"])

    def test_directly_into_the_meal(self):
        result = ask(reader(PIZZA), "加到這一餐")
        self.assertEqual(result["cards"][0]["total"]["kcal"], 780)
        again = ask(reader(PIZZA), "加到這一餐", result["context"])
        self.assertEqual(again["cards"][0]["items"][0]["count"], 2.0)

    def test_context_from_the_page_is_checked(self):
        good = chat.clean_food({"title": "披薩<b>", "grams": 100, "nutrition": {"kcal": 250, "protein": 10, "fat": 9, "carbs": 30}})
        self.assertEqual(good["title"], "披薩b")
        for change in ({"title": 3}, {"grams": -1}, {"nutrition": {"kcal": "x"}}, {"title": " "}, {"grams": float("nan")}):
            self.assertIsNone(chat.clean_food({**good, **change}))
        self.assertEqual(chat.custom_foods({"custom": "x"}), [])
        self.assertEqual(chat.custom_foods({"custom": [good, 5]}), [good])

    def test_food_that_is_small_on_the_photo(self):
        far = ask(reader(food("牛肉麵", "牛肉麵", box=(400, 400, 700, 700))))["view"]
        self.assertEqual((far["share"], far["small"], far["box"], far["reference"]), (.09, True, [400, 400, 700, 700], ""))
        near = ask(reader(food("白飯", "配菜/白飯", box=(100, 100, 500, 500)), food("滷蛋", "配菜/滷蛋", box=(500, 500, 900, 900))))["view"]
        self.assertEqual((near["share"], near["small"]), (.64, False))
        self.assertIsNone(ask(reader(food("牛肉麵", "牛肉麵", box=())))["view"])
        self.assertNotIn("view", ask(None))

    def test_size_is_compared_with_chopsticks(self):
        def read(reference):
            data = {"foods": [food("牛肉麵", "牛肉麵")], **({} if reference is None else {"reference": reference})}
            sent = {"candidates": [{"content": {"parts": [{"text": json.dumps(data)}]}}]}
            return ask(vision.GeminiReader(RECIPES, SIDES, "key", fetch=lambda *_: sent))["view"]["reference"]
        self.assertEqual([read(value) for value in ("筷子", "無", None, "<b>", ["筷子"])], ["筷子", "", "", "", ""])
        text = reader().body(PHOTO)["contents"][0]["parts"][1]["text"]
        self.assertIn("筷子大約", text)

    def test_no_food(self):
        index = FakeIndex()
        self.assertEqual(ask(reader(), index=index)["reply"], chat.NO_FOOD)
        self.assertEqual(index.asked, 0)

    def test_without_gemini_the_computer_answers(self):
        def down(*_):
            raise vision.VisionError("現在連不上 Gemini")
        result = ask(vision.GeminiReader(RECIPES, SIDES, "key", fetch=down))
        self.assertTrue(result["reply"].startswith("（現在連不上 Gemini，先用這台電腦上的模型看。）"))
        self.assertEqual(result["cards"][0]["id"], "beef-noodles")
        self.assertEqual(ask(None)["cards"][0]["id"], "beef-noodles")
        sent = []
        ask(reader(sent=sent), "只認一道菜")
        self.assertEqual(sent, [])

    def test_words_instead_of_a_key(self):
        with mock.patch.object(vision, "urlopen") as sent, self.assertRaisesRegex(vision.VisionError, "不是有效的金鑰"):
            vision.fetch_gemini({}, "你的金鑰", "model")
        sent.assert_not_called()

    def test_the_names_in_the_rules_are_in_the_list(self):
        titles = {side["title"] for side in SIDES}
        for name in ("滷雞腿", "炸雞腿", "雞腿排", "海帶", "筍絲"):
            self.assertIn(name, vision.PROMPT)
            self.assertIn(name, titles)

    def test_page_says_where_the_photo_goes(self):
        site = catalog.load_catalog()
        for used in (True, False):
            page = catalog.render_chat_page(site, "clip", used)
            data = json.loads(page.split('id="chat-data" type="application/json">', 1)[1].split("</script>", 1)[0])
            self.assertIs(data["gemini"], used)


if __name__ == "__main__":
    unittest.main()
