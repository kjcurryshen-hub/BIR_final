"""Retrieval plumbing, metrics and the HTTP API, run against fake models."""

import base64
import json
import sys
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests import fake_models  # noqa: E402

fake_models.install()

import retrieval  # noqa: E402
from app import RecipeHandler, search_inputs  # noqa: E402
from catalog import WEB, load_catalog  # noqa: E402
from conditions import check_recipe, clean_query, parse_conditions  # noqa: E402
from evaluate import metrics  # noqa: E402

CATALOG = load_catalog()


def data_url(path):
    buffer = BytesIO()
    Image.open(path).convert("RGB").save(buffer, "JPEG")
    return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode()


class RetrievalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cache = tempfile.TemporaryDirectory()
        retrieval.CACHE_DIR = Path(cls.cache.name)
        cls.index = retrieval.ClipIndex(CATALOG["recipes"], name_weight=0)  # the fake text vectors do not match the fake photo vectors

    @classmethod
    def tearDownClass(cls):
        cls.cache.cleanup()

    def test_rank_fusion(self):
        text = np.array([0.9, 0.5, 0.1])
        image = np.array([0.1, 0.5, 0.9])
        fused = retrieval.rank_fusion(text, image)
        self.assertAlmostEqual(fused[0], fused[2])
        self.assertTrue(np.array_equal(retrieval.ranks(text), [1, 2, 3]))
        only_text = retrieval.rank_fusion(text, image, text_weight=1.0)
        self.assertEqual(int(np.argmax(only_text)), 0)

    def test_score_fusion(self):
        text = np.array([0.9, 0.5, 0.1])
        image = np.array([0.1, 0.5, 0.9])
        fused = retrieval.score_fusion(text, image)
        self.assertEqual(int(np.argmax(fused)), 2)  # the photo counts more than the text
        self.assertGreaterEqual(fused.min(), 0)
        self.assertAlmostEqual(fused[0], retrieval.HYBRID_TEXT * 0.8)
        self.assertEqual(int(np.argmax(retrieval.score_fusion(text, image, text_weight=1.0))), 0)
        self.assertTrue(np.allclose(retrieval.score_fusion(text, image, text_weight=0.0), 2 * (image - 0.1)))

    def test_text_search_explains_name_and_ingredients(self):
        response = self.index.search("text", "recipe", "蚵仔煎 加 雞蛋", None)
        top = response["results"][0]
        self.assertEqual(top["id"], "oyster-omelette")
        self.assertTrue(top["signals"]["name_match"])
        self.assertIn("雞蛋", top["signals"]["matched_ingredients"])
        self.assertIn("text_similarity", top["signals"])

    def test_bonus_can_be_switched_off(self):
        with_bonus = self.index.search("text", "recipe", "蚵仔煎", None)["results"][0]["score"]
        without = self.index.search("text", "recipe", "蚵仔煎", None, use_bonus=False)["results"][0]["score"]
        self.assertGreater(with_bonus, without)

    def test_text_score_adds_the_text_model_and_the_bonuses(self):
        query = "台南的宵夜，想吃熱湯"
        result = self.index.search("text", "recipe", query, None)["results"][0]
        recipe = next(r for r in CATALOG["recipes"] if r["id"] == result["id"])
        index, signals = self.index.ids.index(result["id"]), result["signals"]
        found = retrieval.parse_conditions(query)
        self.assertEqual(found["prefer_traits"], ["湯", "暖身", "宵夜"])
        bonus = retrieval.recipe_bonus(signals["name_match"], signals["matched_ingredients"], signals["matched_terms"],
                                       *retrieval.preferences(recipe, found))
        expected = (signals["text_similarity"] - self.index.text_offset[index]
                    + retrieval.SENTENCE_WEIGHT * signals["meaning_similarity"] + bonus)
        self.assertAlmostEqual(result["score"], float(expected), places=4)
        self.assertGreater(bonus, 0)

    def test_english_query_finds_the_english_name(self):
        response = self.index.search("text", "recipe", "bitter melon with egg", None)
        by_id = {result["id"]: result["signals"] for result in response["results"]}
        self.assertAlmostEqual(by_id["bitter-melon-egg"]["english_match"], 1.0, places=5)
        self.assertNotIn("english_match", self.index.search("text", "recipe", "苦瓜", None)["results"][0]["signals"])

    def test_text_model_can_be_switched_off(self):
        index = retrieval.ClipIndex(CATALOG["recipes"][:5], encoder=self.index.encoder, name_weight=0)
        self.assertIsNone(index.text_encoder)
        signals = index.search("text", "recipe", "豆腐", None)["results"][0]["signals"]
        self.assertNotIn("meaning_similarity", signals)

    def test_photo_target_combines_photos_with_the_recipe(self):
        response = self.index.search("text", "photo", "蚵仔煎", None)
        self.assertEqual(response["results"][0]["id"], "oyster-omelette")
        self.assertIn("photo_similarity", response["results"][0]["signals"])

    def test_conditions_filter_results(self):
        response = self.index.search("text", "recipe", "含有海鮮，30 分鐘內，兩個人吃", None)
        ids = [r["id"] for r in response["results"]]
        self.assertIn("oyster-omelette", ids)
        by_id = {recipe["id"]: recipe for recipe in CATALOG["recipes"]}
        for recipe_id in ids:
            self.assertIn("海鮮", by_id[recipe_id]["tags"])
            self.assertLessEqual(by_id[recipe_id]["minutes"], 30)
        self.assertEqual(response["people"], 2)
        self.assertIn("含海鮮", response["conditions"])

    def test_image_search_finds_same_photo(self):
        response = self.index.search("image", "recipe", "", data_url(WEB / "images" / "tea.webp"))
        self.assertEqual(response["results"][0]["id"], "bubble-tea")
        self.assertIn("image_similarity", response["results"][0]["signals"])

    def test_hybrid_reports_both_ranks(self):
        response = self.index.search("hybrid", "recipe", "蚵仔、雞蛋", data_url(WEB / "images" / "example.webp"))
        signals = response["results"][0]["signals"]
        self.assertIn("text_rank", signals)
        self.assertIn("image_rank", signals)

    def test_photo_vector_instead_of_a_picture(self):
        photo = retrieval.read_photo(WEB / "images" / "example.webp")
        vector = self.index.encoder.encode_images([photo])[0]
        for mode in ("image", "hybrid"):
            with_photo = self.index.search(mode, "recipe", "蚵仔、雞蛋", photo)["results"]
            with_vector = self.index.search(mode, "recipe", "蚵仔、雞蛋", vector)["results"]
            self.assertEqual([item["id"] for item in with_photo], [item["id"] for item in with_vector])

    def test_hybrid_puts_the_named_meat_first(self):
        # The photo is an oyster omelette; the text asks for chicken.
        found = retrieval.parse_conditions("有雞肉的料理")
        factor = retrieval.named_kinds(CATALOG["recipes"], found)
        by_id = dict(zip(self.index.ids, factor))
        self.assertEqual(by_id["chiayi-turkey-rice"], 1.0)
        self.assertAlmostEqual(by_id["oyster-omelette"], retrieval.MISSING_KIND)
        self.assertTrue((retrieval.named_kinds(CATALOG["recipes"], retrieval.parse_conditions("台灣小吃")) == 1).all())
        response = self.index.search("hybrid", "recipe", "有雞肉的料理", data_url(WEB / "images" / "example.webp"))
        tags = {recipe["id"]: recipe["tags"] for recipe in CATALOG["recipes"]}
        self.assertIn("雞肉", tags[response["results"][0]["id"]])

    def test_hybrid_puts_the_named_kind_first(self):
        # The same photo with a kind of dish, and a meat together with a kind.
        tags = {recipe["id"]: recipe["tags"] for recipe in CATALOG["recipes"]}
        for text, kind in (("清淡的湯", "湯"), ("想吃麵", "麵"), ("換成甜點", "甜點"), ("不辣的飯", "飯")):
            response = self.index.search("hybrid", "recipe", text, data_url(WEB / "images" / "example.webp"))
            self.assertIn(kind, tags[response["results"][0]["id"]], text)
        found = retrieval.parse_conditions("有海鮮的湯品")
        by_id = dict(zip(self.index.ids, retrieval.named_kinds(CATALOG["recipes"], found)))
        self.assertEqual(by_id["clam-soup"], 1.0)
        self.assertAlmostEqual(by_id["oyster-omelette"], retrieval.MISSING_KIND)
        self.assertAlmostEqual(by_id["stinky-tofu"], retrieval.MISSING_KIND ** 2)

    def test_dishes_that_do_not_fit_are_left_out(self):
        scores = {"a": 1.0, "b": 0.9, "c": 0.7, "d": 0.5, "e": 0.5, "f": 0.4, "g": 0.4}
        results = [{"id": key, "score": value} for key, value in scores.items()]
        same = dict.fromkeys(scores, 1.0)
        ranked, count = retrieval.fit_results(results, scores, same, same, False, 0.55, 0.25)
        self.assertEqual([(item["id"], item["fit"]) for item in ranked[:4]], [("a", 1.0), ("b", 0.8), ("c", 0.4), ("d", 0.0)])
        self.assertEqual(count, 2)
        # Without a named food a dish moves down. A description keeps its best dish, a plain list of foods does not.
        foods = dict(same, a=0.4)
        self.assertEqual([item["id"] for item in retrieval.fit_results(results, scores, foods, same, False, 0.55, 0.25)[0]][:2], ["a", "b"])
        ranked, count = retrieval.fit_results(results, scores, foods, same, True, 0.55, 0.25)
        self.assertEqual([(item["id"], item["fit"]) for item in ranked[:3]], [("b", 1.0), ("c", 0.5), ("d", 0.0)])
        self.assertEqual([(item["id"], item["fit"]) for item in ranked[-1:]], [("a", 0.0)])  # without the only food: last
        # When even the best dish is hardly better than an ordinary one, nothing fits.
        ranked, count = retrieval.fit_results(results, scores, same, same, False, 0.55, 1.0)
        self.assertEqual((ranked[0]["fit"], count), (0.5, 0))
        self.assertEqual(retrieval.fit_results([], scores, same, same, False, 0.55, 0.25), ([], 0))

    def test_search_shows_the_fit_of_every_dish(self):
        for arguments in (("text", "recipe", "有蛋 有蚵仔 三十分鐘內可解決", None), ("text", "photo", "蚵仔煎", None),
                          ("hybrid", "recipe", "有雞肉", data_url(WEB / CATALOG["sample"]["image"])),
                          ("image", "recipe", "", data_url(WEB / CATALOG["sample"]["image"])),
                          ("text", "recipe", "冰箱有雞蛋、番茄、蔥", None)):
            with self.subTest(mode=arguments[0], query=arguments[2]):
                results = self.index.search(*arguments)["results"]
                fits = [item["fit"] for item in results]
                self.assertTrue(retrieval.MIN_RESULTS <= len(results) <= retrieval.SEARCH_LIMIT)
                self.assertTrue(all(0 <= fit <= 1 for fit in fits))
                self.assertEqual(fits, sorted(fits, reverse=True))
                least = retrieval.FIT_SHOWN["photo" if arguments[1] == "photo" else arguments[0]]
                self.assertTrue(all(fit >= least * fits[0] - 1e-3 for fit in fits[retrieval.MIN_RESULTS:]))
                self.assertEqual(len(self.index.search(*arguments, everything=True)["results"]), retrieval.SEARCH_LIMIT)

    def test_conditions_alone_fit_every_dish_that_meets_them(self):
        for query in ("素食", "不要辣", "30 分鐘內"):
            results = self.index.search("text", "recipe", query, None)["results"]
            self.assertEqual({item["fit"] for item in results}, {1.0}, query)
            self.assertGreater(len(results), retrieval.SEARCH_LIMIT)
            self.assertEqual(len(self.index.search("text", "recipe", query, None, everything=True)["results"]), retrieval.SEARCH_LIMIT)
        # All of them are listed, and the words around the conditions change nothing.
        by_id = {recipe["id"]: recipe for recipe in CATALOG["recipes"]}
        found = parse_conditions("500 大卡以下 不要海鮮")
        meet = {recipe["id"] for recipe in CATALOG["recipes"] if check_recipe(recipe, found)[0]}
        for query in ("幫我列出500kcal以下沒有海鮮", "列出所有 500 大卡以下、不要海鮮的料理", "有哪些不含海鮮而且 500 kcal 以下"):
            results = self.index.search("text", "recipe", query, None)["results"]
            self.assertEqual({item["id"] for item in results}, meet, query)
            self.assertTrue(all(by_id[item["id"]]["nutrition"]["kcal"] <= 500 for item in results))
        # With a photo the photo decides, in the order of a search with the photo alone.
        photo = data_url(WEB / CATALOG["sample"]["image"])
        alone = self.index.search("image", "recipe", "", photo, everything=True)["results"]
        both = self.index.search("hybrid", "recipe", "不要辣", photo, everything=True)["results"]
        self.assertEqual(both[0]["id"], alone[0]["id"])
        self.assertLess(both[-1]["fit"], 1.0)

    def test_dishes_without_the_named_foods_fit_less(self):
        def factors(query):
            found = parse_conditions(query)
            return self.index.named_factors(query, clean_query(query, found), found)

        foods, others, only_foods = factors("有蛋 有蚵仔")
        self.assertTrue(only_foods)
        self.assertEqual((foods["oyster-omelette"], foods["douhua"]), (1.0, retrieval.MISSING_FOOD))
        self.assertAlmostEqual(foods["dried-radish-omelette"], (1 + retrieval.MISSING_FOOD) / 2)  # egg, no oyster
        foods, others, only_foods = factors("辣的牛肉麵")
        self.assertFalse(only_foods)
        self.assertEqual(others["beef-noodles"], 1.0)  # named in the text
        self.assertLess(others["douhua"], retrieval.MISSING_KIND)

    def test_dishes_without_the_only_food_come_last(self):
        # Even when their words are more alike: 地瓜粥 for 「地瓜粉」.
        results = [{"id": key} for key in ("chicken-cutlet", "congee", "oysters", "tea")]
        scores = {"chicken-cutlet": 1.0, "congee": 1.8, "oysters": .5, "tea": 0.0}
        foods = {"chicken-cutlet": 1.0, "congee": retrieval.MISSING_FOOD, "oysters": 1.0, "tea": retrieval.MISSING_FOOD}
        ranked, fitting = retrieval.fit_results(results, scores, foods, dict.fromkeys(scores, 1.0), True, .1, .25)
        self.assertEqual([result["id"] for result in ranked[:2]], ["chicken-cutlet", "oysters"])
        self.assertLessEqual(ranked[2]["fit"], ranked[1]["fit"])
        self.assertLessEqual(fitting, 2)

    def test_similar_dishes_excludes_self(self):
        similar = self.index.similar_dishes()
        by_id = {recipe["id"]: recipe for recipe in CATALOG["recipes"]}
        for recipe_id, items in similar.items():
            if not by_id[recipe_id]["image"]:
                self.assertEqual(items, [])  # no photo, nothing to compare
                continue
            self.assertEqual(len(items), 3)
            self.assertNotIn(recipe_id, [item["id"] for item in items])
            self.assertTrue(all(by_id[item["id"]]["image"] for item in items))

    def test_metrics(self):
        self.assertEqual(metrics(["a", "b", "c"], ["a"]), {"P@1": 1.0, "R@3": 1.0, "MRR": 1.0, "nDCG@3": 1.0})
        second = metrics(["b", "a", "c"], ["a"])
        self.assertEqual(second["P@1"], 0.0)
        self.assertEqual(second["MRR"], 0.5)
        self.assertAlmostEqual(second["nDCG@3"], 1 / np.log2(3))
        self.assertEqual(metrics(["b", "c", "d", "a"], ["a"])["R@3"], 0.0)

    def test_search_inputs_validation(self):
        with self.assertRaises(ValueError):
            search_inputs({"mode": "text", "query": "  "})
        with self.assertRaises(ValueError):
            search_inputs({"mode": "image", "query": ""})
        self.assertEqual(search_inputs({"mode": "text", "query": " 蚵仔 "})[2], "蚵仔")

    def test_http_api(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), RecipeHandler)
        server.index, server.assets, server.page = self.index, {}, b"<html></html>"
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            connection = HTTPConnection("127.0.0.1", server.server_port)
            body = json.dumps({"mode": "text", "target": "recipe", "query": "紅燒牛肉麵"})
            connection.request("POST", "/api/search", body, {"Content-Type": "application/json"})
            reply = connection.getresponse()
            payload = json.loads(reply.read())
            self.assertEqual(reply.status, 200)
            self.assertEqual(payload["results"][0]["id"], "beef-noodles")
            connection.request("POST", "/api/search", "{}", {"Content-Type": "application/json"})
            reply = connection.getresponse()
            reply.read()
            self.assertEqual(reply.status, 400)
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()


class NameMatchTest(unittest.TestCase):
    def test_short_ingredient_names(self):
        from retrieval import has_ingredient, normalize_query
        self.assertTrue(has_ingredient("豬肉", ["豬肉片"]))                               # a short query finds longer names
        self.assertFalse(has_ingredient(normalize_query("想吃豬肉的菜"), ["豬肉片"]))
        self.assertFalse(has_ingredient("加雞蛋的麵", ["土雞", "雞"]))                    # 雞 is not 雞蛋
        self.assertTrue(has_ingredient(normalize_query("雞、飯"), ["土雞", "雞"]))
        self.assertFalse(has_ingredient("egg", ["eggplant"]))
        self.assertFalse(has_ingredient("地瓜", ["地瓜粉"]))                             # a flour, not the vegetable
        self.assertFalse(has_ingredient("地瓜粉", ["地瓜"]))
        self.assertTrue(has_ingredient("地瓜粉", ["地瓜粉"]))

    def test_matched_terms(self):
        from retrieval import matched_terms
        self.assertEqual(matched_terms("台南的宵夜", {"search_terms": ["宵夜", "台南", "夜市", "蒸"]}), ["宵夜", "台南"])

    def test_english_words_of_the_dish_name(self):
        from retrieval import english_matches, english_words
        self.assertEqual(english_words("Scrambled eggs with tomatoes"), {"scrambl", "egg", "tomato"})
        self.assertEqual(english_words("stir-fry, fried"), {"stir", "fri"})
        names = [english_words(name) for name in ("tomato and egg stir-fry", "Tamsui iron eggs", "beef roll")]
        matches = english_matches("scrambled eggs with tomatoes", names)
        self.assertAlmostEqual(float(matches[0]), 1.0, places=5)      # 「scrambled」 is in no name and does not count
        self.assertGreater(matches[1], 0)                             # only the common word
        self.assertLess(matches[1], 0.5)
        self.assertEqual(matches[2], 0)
        self.assertFalse(english_matches("番茄炒蛋", names).any())

    def test_one_food_word(self):
        words = {"芋頭": "芋頭", "有花生的": "花生", "想吃蝦仁": "蝦仁", "芋頭料理": "芋頭", "粥": "粥",
                 "豬肉": "", "辣的": "", "芋頭和地瓜": "", "冰箱有芋頭和雞蛋": "", "taro": ""}
        for query, word in words.items():
            with self.subTest(query=query):
                self.assertEqual(retrieval.one_word(query, parse_conditions(query)), word)
        recipes = {recipe["id"]: recipe for recipe in CATALOG["recipes"]}
        order = ["taro-cake", "taro-balls", "beef-noodles"]  # in the name, a main ingredient, not in it
        scores = [retrieval.word_bonus(recipes[recipe_id], "芋頭") for recipe_id in order]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertEqual((len(set(scores)), scores[-1]), (3, 0))
        self.assertEqual(retrieval.word_bonus(recipes["beef-noodles"], "冰"), 0)  # 冰糖 is no ice
        self.assertGreater(retrieval.word_bonus(recipes["shaved-ice"], "冰"), 0)
        self.assertEqual(retrieval.word_bonus(recipes["salty-crispy-chicken"], "地瓜"), 0)  # 地瓜粉 is only the coating

    def test_most_specific_dish_name_wins(self):
        from retrieval import name_matches, normalize_query
        recipes = [
            {"title": "滷五花肉", "english": "braised pork belly", "aliases": ["滷肉"]},
            {"title": "滷肉飯", "english": "braised pork rice", "aliases": ["魯肉飯"]},
        ]
        self.assertEqual(name_matches(normalize_query("滷肉飯"), recipes), [False, True])
        self.assertEqual(name_matches(normalize_query("滷肉"), recipes), [True, False])
