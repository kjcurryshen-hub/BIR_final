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
    def test_most_specific_dish_name_wins(self):
        from retrieval import name_matches, normalize_query
        recipes = [
            {"title": "滷五花肉", "english": "braised pork belly", "aliases": ["滷肉"]},
            {"title": "滷肉飯", "english": "braised pork rice", "aliases": ["魯肉飯"]},
        ]
        self.assertEqual(name_matches(normalize_query("滷肉飯"), recipes), [False, True])
        self.assertEqual(name_matches(normalize_query("滷肉"), recipes), [True, False])
