# The rule-based chat (chat.py), POST /api/chat and the chat page, with fake encoders and stub searches.

import json
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests import fake_models  # noqa: E402

fake_models.install()

import catalog  # noqa: E402
import chat  # noqa: E402
import retrieval  # noqa: E402
from app import RecipeHandler, chat_inputs  # noqa: E402
from conditions import parse_conditions  # noqa: E402
from tests.test_encoders import small_recipes  # noqa: E402

RECIPES = catalog.load_catalog()["recipes"]
BY_ID = {recipe["id"]: recipe for recipe in RECIPES}
SIDES = catalog.load_side_dishes(RECIPES)["sides"]
FOODS = {**BY_ID, **{side["id"]: side for side in SIDES}}
CASES = json.loads((ROOT / "data" / "chat_cases.json").read_text(encoding="utf-8"))["cases"]


def stub_search(ids, signals=None):
    # A search that returns these recipes in this order, filtered by the conditions like the real search.
    def search(query, found):
        from conditions import apply_conditions
        results = [{"id": recipe_id, "score": 0.9 - 0.1 * number, "signals": dict(signals or {})}
                   for number, recipe_id in enumerate(ids)]
        return apply_conditions(results, RECIPES, found)
    return search


def ask(message, context=None, photo=None, search=None, recognize=None, read_plate=None):
    return chat.respond(message, photo, context or {}, RECIPES, search or stub_search([]), recognize, SIDES, read_plate)


class IntentTest(unittest.TestCase):
    def test_cases_file(self):
        self.assertGreaterEqual(len(CASES), 20)
        self.assertGreaterEqual(sum(1 for case in CASES if case.get("context")), 8)
        intents = {case["intent"] for case in CASES}
        self.assertLessEqual({"photo", "fridge", "conditions", "dish", "refine", "portion", "people", "why", "nearby",
                              "ordinal", "search"}, intents)

    def test_every_case_is_understood(self):
        report = chat.evaluate_cases(CASES, RECIPES, SIDES)
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["accuracy"], 1.0)
        self.assertEqual(report["conditions_correct"], report["conditions_total"])

    def test_fridge_ingredients_leave_out_other_conditions(self):
        found = parse_conditions("冰箱有雞肉和高麗菜，熱量不要太高")
        self.assertEqual(found["pantry"], ["雞肉", "高麗菜"])
        self.assertEqual(parse_conditions("我家裡有豆腐和蔥，30分鐘內")["pantry"], ["豆腐", "蔥"])

    def test_follow_ups_need_a_dish(self):
        answer = ask("改成大份")
        self.assertEqual(answer["intent"], "portion")
        self.assertIn("請先上傳照片或問一道菜", answer["reply"])


class FollowUpTest(unittest.TestCase):
    def test_conditions_are_merged_over_several_turns(self):
        first = ask("冰箱有雞肉和高麗菜，熱量不要太高", search=stub_search(["three-cup-chicken", "chiayi-turkey-rice"]))
        self.assertEqual(first["intent"], "fridge")
        second = ask("只要 30 分鐘內", first["context"], search=stub_search(["chiayi-turkey-rice"]))
        self.assertEqual(second["intent"], "refine")
        self.assertEqual(sorted(second["interpreted"]), sorted(["30 分鐘內", "每份 ≤ 550 kcal", "有：雞肉、高麗菜"]))
        third = ask("熱量再低一點", second["context"], search=stub_search(["chiayi-turkey-rice"]))
        self.assertIn("每份 ≤ 440 kcal", third["interpreted"])
        self.assertIn("30 分鐘內", third["interpreted"])
        fourth = ask("熱量再低一點", third["context"], search=stub_search([]))
        self.assertIn("每份 ≤ 350 kcal", fourth["interpreted"])
        fifth = ask("不限時間", fourth["context"], search=stub_search([]))
        self.assertNotIn("30 分鐘內", fifth["interpreted"])
        self.assertIn("每份 ≤ 350 kcal", fifth["interpreted"])

    def test_not_fried_and_remove_again(self):
        first = ask("雞肉、白飯、醬油", search=stub_search(["chiayi-turkey-rice"]))
        second = ask("不要炸的", first["context"], search=stub_search(["chiayi-turkey-rice"]))
        self.assertIn("不含炸", second["interpreted"])
        third = ask("拿掉「不含炸」", second["context"], search=stub_search(["chiayi-turkey-rice"]))
        self.assertEqual(third["intent"], "refine")
        self.assertNotIn("不含炸", third["interpreted"])

    def test_ordinal_portion_people_nearby(self):
        first = ask("兩人、海鮮、30 分鐘內", search=stub_search(["oyster-omelette", "clam-soup", "fried-oyster"]))
        ids = first["context"]["results"]
        second = ask("第二個呢", first["context"])
        self.assertEqual((second["intent"], second["context"]["selected"]), ("ordinal", ids[1]))
        large = ask("改成大份", second["context"])
        card = large["cards"][0]
        recipe = BY_ID[ids[1]]
        self.assertEqual(card["kcal"], round(recipe["nutrition"]["kcal"] * 1.3))
        self.assertEqual(card["portion_label"], "大份（店家一份 ×1.3）")
        small = chat.dish_card(recipe, "small")
        self.assertEqual(small["kcal"], round(recipe["nutrition"]["kcal"] * 0.7))
        people = ask("兩人份", large["context"])
        rows = people["cards"][0]["ingredients"]
        first_item = next(item for item in recipe["ingredients"] if item["nutrient_id"] != "water")
        self.assertAlmostEqual(rows[0]["grams"], round(first_item["grams"] * 1.3 * 2 / recipe["servings"], 1))
        nearby = ask("附近哪裡吃", large["context"])
        self.assertEqual(nearby["cards"][0]["url"],
                         "https://www.google.com/maps/search/?api=1&query=" + quote(f"台南 {recipe['title']}"))
        taipei = ask("台北哪裡吃得到牛肉麵")
        self.assertTrue(taipei["cards"][0]["url"].endswith(quote("台北 紅燒牛肉麵")))

    def test_why_breaks_the_score_down(self):
        signals = {"text_similarity": 0.41, "name_match": True, "matched_ingredients": ["蚵仔", "雞蛋"]}
        first = ask("蚵仔、雞蛋", search=stub_search(["oyster-omelette"], signals))
        why = ask("為什麼是這道？", first["context"])
        self.assertIn("語意相似 0.41", why["reply"])
        self.assertIn("菜名命中 0.22", why["reply"])
        self.assertIn("食材命中 2 樣 × 0.03", why["reply"])
        fridge = ask("冰箱有蚵仔、雞蛋和地瓜粉", search=stub_search(["oyster-omelette", "fried-oyster"]))
        why = ask("為什麼是這道？", fridge["context"])
        self.assertIn("0.45 × 食材覆蓋", why["reply"])


class ReplyTest(unittest.TestCase):
    def test_conditions_reply_and_cards(self):
        answer = ask("冰箱有蚵仔、雞蛋和地瓜粉", search=stub_search(["oyster-omelette", "fried-oyster", "tea-egg", "stinky-tofu"]))
        self.assertEqual(answer["reply"], "我把條件解讀成：{條件}，符合的有這幾道：")
        self.assertLessEqual(len(answer["cards"]), 3)
        card = answer["cards"][0]
        self.assertEqual(card["type"], "small")
        self.assertIn("have", card)
        self.assertIn("missing", card)
        self.assertEqual(card["kcal"], round(BY_ID[card["id"]]["nutrition"]["kcal"]))
        self.assertTrue(2 <= len(answer["suggestions"]) <= 4)

    def test_no_result_names_the_strictest_condition(self):
        answer = ask("十分鐘內的高蛋白料理", search=stub_search([]))
        self.assertEqual(answer["cards"], [])
        self.assertIn("沒有料理同時符合", answer["reply"])
        self.assertRegex(answer["reply"], r"「(10 分鐘內|蛋白質 ≥ 25 g)」最嚴格，拿掉它就有 \d+ 道")
        self.assertTrue(answer["suggestions"])

    def test_search_fallback_says_it_used_semantic_matching(self):
        answer = ask("想吃酸酸辣辣的湯", search=stub_search(["hot-sour-soup"]))
        self.assertEqual(answer["intent"], "search")
        self.assertIn("語意比對", answer["reply"])

    def test_photo_replies(self):
        def certain(photo):
            return {"results": [{"id": "oyster-omelette", "score": 0.91, "photo": BY_ID["oyster-omelette"]["image"]},
                                {"id": "fried-oyster", "score": 0.80, "photo": None}],
                    "uncertain": False, "threshold": 0.8, "margin": 0.11, "model": "fake"}
        answer = ask("這是什麼？", photo="data:image/jpeg;base64,xx", recognize=certain)
        self.assertEqual(answer["intent"], "photo")
        self.assertTrue(answer["reply"].startswith("這看起來是<b>蚵仔煎</b>（"))
        self.assertIn("第二可能是酥炸蚵仔，但分數差距明顯。", answer["reply"])
        card = answer["cards"][0]
        self.assertEqual((card["type"], card["id"]), ("dish", "oyster-omelette"))
        for key in ("image", "portion_label", "kcal", "protein", "fat", "carbs", "minutes"):
            self.assertIn(key, card)
        why = ask("為什麼是這道？", answer["context"])
        self.assertIn("相差 0.11", why["reply"])
        self.assertIn("門檻是 0.80", why["reply"])

        def unsure(photo):
            result = certain(photo)
            result["uncertain"] = True
            result["results"][1]["score"] = 0.90
            return result
        answer = ask("", photo="data:image/jpeg;base64,xx", recognize=unsure)
        self.assertEqual(answer["reply"], "我不太確定這是哪道菜，以下是最接近的候選：")
        self.assertEqual([card["type"] for card in answer["cards"]], ["small", "small"])

    def test_preview_has_no_photo_recognition(self):
        answer = ask("這是什麼？", photo="data:image/jpeg;base64,xx", recognize=None)
        self.assertIn("需要啟動完整版", answer["reply"])

    def test_dataset_photo_is_labelled_in_cards(self):
        recipe = dict(BY_ID["four-herb-soup"], image="external/x.webp",
                      photo_source={"source_type": "dataset", "dataset": "tw-dataset-2024"})
        self.assertEqual(chat.dish_card(recipe)["photo"], {"source_type": "dataset", "dataset": "tw-dataset-2024"})

    def test_context_from_the_page_is_cleaned(self):
        context = chat.clean_context({"selected": "nope", "results": ["oyster-omelette", "x"], "extra": {"max_kcal": "9"},
                                      "query": 3, "portion": "huge", "city": "火星"}, RECIPES)
        self.assertEqual(context, {"extra": {}, "results": ["oyster-omelette"]})


class ChatApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        root = Path(cls.folder.name)
        cls.patch = mock.patch.multiple(catalog, WEB=root / "web", DATA=root / "data")
        cls.patch.start()
        cls.cache_dir = retrieval.CACHE_DIR
        retrieval.CACHE_DIR = root / "cache"
        cls.recipes = small_recipes(root)
        for recipe in cls.recipes:
            recipe.update(steps=["準備食材。", "下鍋。", "盛盤。"], portion_rule={"category": "snack", "grams": 220})
        cls.index = retrieval.ClipIndex(cls.recipes, model="openai-clip", threshold=0.5)
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), RecipeHandler)
        cls.server.index, cls.server.recipes, cls.server.assets = cls.index, cls.recipes, {}
        cls.server.page = cls.server.chat_page = b"<html></html>"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        retrieval.CACHE_DIR = cls.cache_dir
        cls.patch.stop()
        cls.folder.cleanup()

    def post(self, payload):
        connection = HTTPConnection("127.0.0.1", self.server.server_port)
        connection.request("POST", "/api/chat", json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                           {"Content-Type": "application/json"})
        reply = connection.getresponse()
        return reply.status, json.loads(reply.read())

    def test_answer_format(self):
        status, answer = self.post({"message": "滷肉飯熱量多少？"})
        self.assertEqual(status, 200)
        self.assertEqual(set(answer), {"intent", "interpreted", "reply", "cards", "suggestions", "context"})
        self.assertEqual(answer["intent"], "dish")
        self.assertEqual(answer["context"]["selected"], "rice")
        status, follow = self.post({"message": "改成大份", "context": answer["context"]})
        self.assertEqual((status, follow["intent"], follow["cards"][0]["portion"]), (200, "portion", "large"))

    def test_photo_message(self):
        import base64
        from io import BytesIO
        from PIL import Image
        buffer = BytesIO()
        Image.new("RGB", (80, 60), "orange").save(buffer, "JPEG")
        photo = "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode()
        status, answer = self.post({"message": "", "photo": photo})
        self.assertEqual(status, 200)
        self.assertEqual(answer["intent"], "photo")
        self.assertEqual(answer["cards"][0]["id"], "oyster")

    def test_bad_requests(self):
        self.assertEqual(self.post({"message": ""})[0], 400)
        self.assertEqual(self.post({"message": "x" * 401})[0], 400)
        self.assertEqual(self.post({"message": "hi", "context": []})[0], 400)
        with self.assertRaises(ValueError):
            chat_inputs({"message": "  ", "photo": None})


class MealTest(unittest.TestCase):
    TALK = ["我吃了滷肉飯和兩碗貢丸湯", "再加一杯大份珍珠奶茶", "這一餐總共多少", "拿掉珍珠奶茶", "滷肉飯熱量多少？", "加到這一餐",
            "半份臭豆腐、水餃五顆加到這一餐", "其實是小籠包", "附近哪裡還有滷肉飯", "清空這一餐", "一共多少", "我喝了奶茶"]

    def talk(self, messages, context=None):
        answers = []
        for message in messages:
            answers.append(ask(message, context))
            context = answers[-1]["context"]
        return answers

    def test_sum_is_the_recipes_nutrition(self):
        answer = self.talk(self.TALK[:2])[-1]
        card = answer["cards"][0]
        self.assertEqual([(item["id"], item["portion"], item["count"]) for item in card["items"]],
                         [("braised-pork-rice", "medium", 1), ("gong-wan-soup", "medium", 2), ("bubble-tea", "large", 1)])
        for key in ("kcal", "protein", "fat", "carbs"):
            want = (BY_ID["braised-pork-rice"]["nutrition"][key] + 2 * BY_ID["gong-wan-soup"]["nutrition"][key]
                    + 1.3 * BY_ID["bubble-tea"]["nutrition"][key])
            self.assertAlmostEqual(card["total"][key], want, delta=0.51)

    # The foods of a bento, added by name.
    BENTO_TALKS = [["我吃了排骨便當", "再加兩顆滷蛋", "不是排骨，是雞腿", "拿掉滷蛋", "清空這一餐"],
                   ["便當裡有白飯、排骨、滷蛋和高麗菜", "還有青菜"], ["白飯和滷蛋熱量多少"],
                   ["白飯熱量多少", "加一份白飯", "再來一碗白飯"], ["便當有什麼菜", "便當熱量怎麼算"], ["兩顆滷蛋熱量多少"]]

    def test_bento_foods_by_name(self):
        answers = self.talk(self.BENTO_TALKS[0])
        meals = [[(item["id"], item["count"]) for item in answer["context"]["meal"]] for answer in answers]
        self.assertEqual(meals, [[("side-rice", 1), ("side-pork-chop", 1)], [("side-rice", 1), ("side-pork-chop", 1), ("side-braised-egg", 2)],
                                 [("side-rice", 1), ("side-fried-chicken-leg", 1), ("side-braised-egg", 2)],
                                 [("side-rice", 1), ("side-fried-chicken-leg", 1)], []])
        self.assertIn(chat.RICE_NOTE, answers[0]["reply"])
        self.assertNotIn(chat.PIECE_NOTE, answers[1]["reply"])
        want = FOODS["side-rice"]["nutrition"]["kcal"] + FOODS["side-pork-chop"]["nutrition"]["kcal"]
        self.assertAlmostEqual(answers[0]["cards"][0]["total"]["kcal"], want, delta=1)

    def test_bento_foods_are_no_dishes(self):
        # Ingredients stay ingredients unless the message is about eating them, and a dish wins over a food of the same name.
        for message, intent in (("冰箱有雞肉還有高麗菜", "fridge"), ("雞肉加上高麗菜", "conditions"), ("適合帶便當的高麗菜料理", "conditions"),
                                ("炒高麗菜熱量多少", "dish"), ("我吃了滷雞腿", "meal_add")):
            with self.subTest(message=message):
                plan = chat.interpret(message, False, {}, RECIPES, SIDES)
                self.assertEqual(plan["intent"], intent)
                self.assertFalse(any(item["id"].startswith("side-") for item in plan.get("items", [])))
        self.assertTrue(all(result["id"] in BY_ID for result in ask("高麗菜", search=stub_search(["stir-fried-cabbage"]))["cards"]))

    PLATE = {"items": [{"id": "side-rice", "portion": "medium", "count": 1.0, "outlines": [], "others": [], "sure": True},
                       {"id": "side-pork-chop", "portion": "large", "count": 1.0, "outlines": [[[1, 2], [3, 4], [5, 6]]],
                        "others": ["side-chicken-steak", "nothing"], "sure": False}], "regions": 9}
    ONE_DISH = {"results": [{"id": "chicken-leg-rice", "score": 0.8, "photo": None}, {"id": "braised-pork-rice", "score": 0.7, "photo": None}],
                "unknown": None, "uncertain": False, "threshold": 0.7}

    def test_bento_photo(self):
        # The photo looks like several foods (recognition given), or the user says so (no recognition needed).
        calls = []

        def read_plate(photo, recognition):
            calls.append(recognition is not None)
            return self.PLATE
        for message, looked in (("這是什麼？", [True]), ("這是便當，分開算每樣菜", [False])):
            calls.clear()
            answer = ask(message, {}, "photo", recognize=lambda photo: self.ONE_DISH, read_plate=read_plate)
            self.assertEqual(calls, looked)
            card = answer["cards"][0]
            self.assertEqual((card["type"], [food["title"] for food in card["foods"]]), ("plate", ["白飯", "排骨"]))
            self.assertEqual(card["foods"][1]["others"], ["side-chicken-steak"])
            self.assertEqual(card["foods"][1]["grams"], round(FOODS["side-pork-chop"]["grams"] * 1.3))
            want = FOODS["side-rice"]["nutrition"]["kcal"] + 1.3 * FOODS["side-pork-chop"]["nutrition"]["kcal"]
            self.assertAlmostEqual(card["total"]["kcal"], want, delta=1)
            self.assertEqual(answer["context"]["plate"], [{key: item[key] for key in ("id", "portion", "count")} for item in self.PLATE["items"]])
            self.assertNotIn("meal", answer["context"])
            self.assertIn("只認一道菜", answer["suggestions"])
            self.assertIn("不是排骨，是雞腿排", answer["suggestions"])

    def test_one_dish_photo_is_not_cut(self):
        answer = ask("這是什麼？", {}, "photo", recognize=lambda photo: self.ONE_DISH, read_plate=lambda photo, recognition: None)
        self.assertEqual(answer["cards"][0]["id"], "chicken-leg-rice")
        self.assertIn("這是便當，分開算每樣菜", answer["suggestions"])
        # 「只認一道菜」 never cuts the photo.
        answer = ask("只認一道菜", {}, "photo", recognize=lambda photo: self.ONE_DISH, read_plate=lambda photo, recognition: self.PLATE)
        self.assertEqual(answer["cards"][0]["id"], "chicken-leg-rice")

    def test_plate_is_changed_and_added_to_the_meal(self):
        context = {"plate": [{"id": "side-rice", "portion": "medium", "count": 1}, {"id": "side-pork-chop", "portion": "large", "count": 1},
                             {"id": "side-braised-egg", "portion": "medium", "count": 1}],
                   "meal": [{"id": "gong-wan-soup", "portion": "medium", "count": 1}]}
        plates = []
        for message in ("沒有滷蛋", "不是排骨，是雞腿排", "還有青菜", "加到這一餐"):
            answer = ask(message, context)
            context = answer["context"]
            plates.append([item["id"] for item in context.get("plate", [])])
        self.assertEqual(plates, [["side-rice", "side-pork-chop"], ["side-rice", "side-chicken-steak"],
                                  ["side-rice", "side-chicken-steak", "side-greens"], []])
        self.assertEqual([(item["id"], item["portion"]) for item in context["meal"]],
                         [("gong-wan-soup", "medium"), ("side-rice", "medium"), ("side-chicken-steak", "large"), ("side-greens", "medium")])

    def test_plate_portions_and_sum(self):
        plate = [{"id": "side-rice", "portion": "medium", "count": 1.0}, {"id": "side-pork-chop", "portion": "large", "count": 1.0}]
        for message, want in (("排骨小份", {"side-pork-chop": "small"}), ("飯沒吃完", {"side-rice": "small"}),
                              ("白飯比較多", {"side-rice": "large"}), ("總共多少熱量", {}), ("沒有飯", {"side-rice": None}),
                              ("多一顆滷蛋", {"side-braised-egg": "medium"}), ("不是排骨，是三杯雞", {"side-pork-chop": None, "three-cup-chicken": "small"})):
            with self.subTest(message=message):
                answer = ask(message, {"plate": plate})
                expected = {**{item["id"]: item["portion"] for item in plate}, **want}
                self.assertEqual({item["id"]: item["portion"] for item in answer["context"]["plate"]},
                                 {key: value for key, value in expected.items() if value})
                self.assertEqual(answer["cards"][0]["type"], "plate")
                self.assertNotIn("meal", answer["context"])

    def test_remove_and_correct(self):
        answers = self.talk(["我吃了滷肉飯和貢丸湯", "不是貢丸湯，是魚丸湯", "拿掉滷肉飯", "清空這一餐"])
        self.assertEqual([[item["id"] for item in answer["context"]["meal"]] for answer in answers],
                         [["braised-pork-rice", "gong-wan-soup"], ["braised-pork-rice", "fish-ball-soup"], ["fish-ball-soup"], []])

    def test_soup_weight_says_it_is_without_the_soup(self):
        self.assertIn("g，不含湯水）", chat.nutrition_sentence(BY_ID["clam-soup"]))
        self.assertNotIn("不含湯水", chat.nutrition_sentence(BY_ID["braised-pork-rice"]))

    def test_pieces_are_not_servings(self):
        answer = ask("我吃了水餃五顆")
        self.assertEqual(answer["context"]["meal"][0]["count"], 1)
        self.assertIn(chat.PIECE_NOTE, answer["reply"])

    def test_photo_goes_into_the_meal(self):
        recognition = {"results": [{"id": "gong-wan-soup", "score": 0.9, "similarity": 0.9},
                                   {"id": "fish-ball-soup", "score": 0.8, "similarity": 0.8}], "unknown": None, "uncertain": False, "threshold": 0.7}
        answer = ask("加到這一餐", {"meal": [{"id": "braised-pork-rice", "portion": "medium", "count": 1}]}, "photo",
                     recognize=lambda photo: recognition)
        self.assertEqual([item["id"] for item in answer["context"]["meal"]], ["braised-pork-rice", "gong-wan-soup"])
        self.assertIn("不是貢丸湯，是魚丸湯", answer["suggestions"])

        # A photo that is not recognised is not added; the closest dishes are offered.
        recognition["uncertain"] = True
        answer = ask("加到這一餐", {}, "photo", recognize=lambda photo: recognition)
        self.assertNotIn("meal", answer["context"])
        self.assertEqual(answer["suggestions"], ["把貢丸湯加到這一餐", "把魚丸湯加到這一餐"])

    def test_bad_meal_in_the_context(self):
        meal = [{"id": "nothing", "portion": "medium", "count": 1}, {"id": "gong-wan-soup", "portion": "huge", "count": 1},
                {"id": "gong-wan-soup", "portion": "small", "count": -1}, "x", {"id": "gong-wan-soup", "portion": "small", "count": 1}]
        self.assertEqual(chat.clean_context({"meal": meal}, RECIPES)["meal"], [{"id": "gong-wan-soup", "portion": "small", "count": 1.0}])

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_javascript_gives_the_same_answers(self):
        script = f"""
        global.PreviewSearch = null;
        const engine = require({json.dumps(str(ROOT / "web" / "chat-engine.js"))});
        const {{ recipes, sides }} = JSON.parse(require("fs").readFileSync(0, "utf8"));
        (async () => {{
          const talks = [];
          for (const talk of {json.dumps([self.TALK, *self.BENTO_TALKS], ensure_ascii=False)}) {{
            let context = {{}};
            const answers = [];
            for (const message of talk) {{
              answers.push(await engine.respond(message, null, context, recipes, sides));
              context = answers[answers.length - 1].context;
            }}
            talks.push(answers);
          }}
          console.log(JSON.stringify(talks));
        }})();
        """
        result = subprocess.run(["node", "-e", script], input=json.dumps({"recipes": RECIPES, "sides": SIDES}, ensure_ascii=False),
                                capture_output=True, text=True, check=True, encoding="utf-8")
        for talk, answers in zip([self.TALK, *self.BENTO_TALKS], json.loads(result.stdout)):
            for message, want, got in zip(talk, self.talk(talk), answers):
                with self.subTest(message=message):
                    self.assertEqual(got, want)


class ChatPageTest(unittest.TestCase):
    def test_pages_link_to_each_other(self):
        loaded = catalog.load_catalog()
        index = catalog.render_page(loaded, "clip")
        page = catalog.render_chat_page(loaded, "clip")
        # Both pages have the same navigation bar; only the marked tab differs.
        self.assertIn('<a class="nav-tab" href="./" data-nav-home aria-current="page">小吃圖鑑</a>', index)
        self.assertIn('<a class="nav-tab" href="chat.html">算這一餐</a>', index)
        self.assertIn('<a class="nav-tab" href="chat.html" aria-current="page">算這一餐</a>', page)
        bars = [text[text.index("<header"):text.index("</header>")].replace(' aria-current="page"', "") for text in (index, page)]
        self.assertEqual(*bars)
        for text in (index, page):
            self.assertEqual(text.count('class="site-header"'), 1)
            self.assertIn('<script src="nav.js" defer></script>', text)
            self.assertNotIn("nav.html", text)
        self.assertIn('<script src="chat.js" defer></script>', page)
        data = json.loads(page.split('id="chat-data" type="application/json">', 1)[1].split("</script>", 1)[0])
        self.assertEqual((data["engine"], data["links"]["home"]), ("clip", "./"))

    def test_single_file_previews(self):
        loaded = catalog.load_catalog()
        with mock.patch.object(catalog, "embedded_photo", return_value="data:image/webp;base64,AA=="):
            index = catalog.render_page(loaded, "preview", standalone=True)
            page = catalog.render_chat_page(loaded, "preview", standalone=True)
        self.assertIn('href="BIR_Final_Chat.html">算這一餐', index)
        self.assertIn('href="BIR_Final_Preview.html" data-nav-home>小吃圖鑑', page)
        for text in (index, page):
            self.assertNotIn('<script src="nav.js"', text)
            self.assertIn('getElementById("theme-toggle")', text)
        self.assertIn("const ChatEngine", page)
        self.assertNotIn('<script src="chat.js"', page)
        data = json.loads(page.split('id="chat-data" type="application/json">', 1)[1].split("</script>", 1)[0])
        self.assertEqual(data["links"]["home"], "BIR_Final_Preview.html")
        self.assertFalse(any(photo["source_type"] == "dataset" for recipe in data["recipes"] for photo in recipe["photos"]))

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_javascript_mirror_matches_python(self):
        script = f"""
        const engine = require({json.dumps(str(ROOT / "web" / "chat-engine.js"))});
        const {{ recipes, sides }} = JSON.parse(require("fs").readFileSync(0, "utf8"));
        const cases = {json.dumps(CASES, ensure_ascii=False)};
        console.log(JSON.stringify(cases.map((c) => {{
          const plan = engine.interpret(c.message, Boolean(c.photo), engine.cleanContext(c.context || {{}}, recipes, sides), recipes, sides);
          return [plan.intent, plan.labels, plan.dish, plan.topic, plan.portion, plan.people, plan.ordinal];
        }})));
        """
        result = subprocess.run(["node", "-e", script], input=json.dumps({"recipes": RECIPES, "sides": SIDES}, ensure_ascii=False),
                                capture_output=True, text=True, check=True, encoding="utf-8")
        for case, got in zip(CASES, json.loads(result.stdout)):
            plan = chat.interpret(case["message"], case.get("photo", False),
                                  chat.clean_context(case.get("context"), RECIPES, SIDES), RECIPES, SIDES)
            with self.subTest(message=case["message"]):
                self.assertEqual(got, [plan[key] for key in ("intent", "labels", "dish", "topic", "portion", "people", "ordinal")])


if __name__ == "__main__":
    unittest.main()
