# Photos from several sources: main-photo choice, the single-file preview, the multi-photo index, serving dataset
# photos and the coverage report. Uses temporary folders and the fake models, never data/external/.

import json
import sys
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock
from urllib.parse import quote

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests import fake_models  # noqa: E402

fake_models.install()

import catalog  # noqa: E402
import retrieval  # noqa: E402
from app import RecipeHandler  # noqa: E402
from tools import coverage_report  # noqa: E402


def write_photo(path, color, size=(64, 48)):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", size, color).save(path, "WEBP")


def recipe(recipe_id, title, image=None, photos=(), credit=None):
    item = {"id": recipe_id, "title": title, "english": recipe_id, "description": title, "aliases": [],
            "search_terms": [], "ingredients": [{"name": "雞蛋", "grams": 50, "nutrient_id": "egg"}],
            "photos": list(photos), "minutes": 20, "tags": [],
            "nutrition": {"kcal": 300, "protein": 10, "fat": 10, "carbs": 40}}
    if image:
        item["image"] = image
        item["photo_source"] = credit or {"url": "https://commons.wikimedia.org/x", "credit": "someone",
                                          "license": "CC BY-SA 4.0", "license_url": "https://creativecommons.org/"}
    return item


def dataset_photo(image, dataset="tw-dataset-2024"):
    return {"image": image, "source_type": "dataset", "dataset": dataset, "license": "學術研究使用",
            "url": "https://huggingface.co/datasets/x"}


class PhotoSourceTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        self.patch = mock.patch.multiple(catalog, WEB=self.root / "web", DATA=self.root / "data",
                                         OWN_PHOTOS=self.root / "web" / "images" / "own")
        self.patch.start()
        write_photo(self.root / "web" / "images" / "dishes" / "a.webp", "red")
        write_photo(self.root / "data" / "external" / "tw-dataset-2024" / "a" / "煎餃-1.webp", "orange")
        write_photo(self.root / "data" / "external" / "tw-dataset-2024" / "b" / "b-1.webp", "green")

    def tearDown(self):
        self.patch.stop()
        self.folder.cleanup()

    def test_wikimedia_photo_is_the_main_photo_and_missing_files_are_left_out(self):
        item = recipe("a", "甲", "images/dishes/a.webp", [dataset_photo("external/tw-dataset-2024/a/煎餃-1.webp"),
                                                         dataset_photo("external/tw-dataset-2024/a/gone.webp")])
        photos = catalog.recipe_photos(item)
        self.assertEqual([photo["source_type"] for photo in photos], ["wikimedia", "dataset"])
        self.assertEqual(photos[0]["image"], "images/dishes/a.webp")
        self.assertIsNone(photos[0]["dataset"])

    def test_dataset_photo_is_used_when_there_is_no_other(self):
        photos = catalog.recipe_photos(recipe("b", "乙", photos=[dataset_photo("external/tw-dataset-2024/b/b-1.webp")]))
        self.assertEqual(photos[0]["source_type"], "dataset")
        self.assertEqual(catalog.photo_file(photos[0]["image"]), self.root / "data" / "external" / "tw-dataset-2024" / "b" / "b-1.webp")

    def test_own_photos_come_before_dataset_photos(self):
        write_photo(self.root / "web" / "images" / "own" / "b" / "mine.jpg", "blue")
        photos = catalog.recipe_photos(recipe("b", "乙", photos=[dataset_photo("external/tw-dataset-2024/b/b-1.webp")]))
        self.assertEqual([photo["source_type"] for photo in photos], ["own", "dataset"])
        self.assertEqual(photos[0]["image"], "images/own/b/mine.jpg")

    def test_preview_file_leaves_dataset_photos_out_unless_asked(self):
        items = [recipe("a", "甲", "images/dishes/a.webp", [dataset_photo("external/tw-dataset-2024/a/煎餃-1.webp")]),
                 recipe("b", "乙", photos=[dataset_photo("external/tw-dataset-2024/b/b-1.webp")])]
        for item in items:
            item["photos"] = catalog.recipe_photos(item)
            item["image"] = item["photos"][0]["image"]
        payload = {"hero": {"image": "images/dishes/a.webp", "id": "a"}, "sample": {"image": "images/dishes/a.webp"},
                   "recipes": json.loads(json.dumps(items))}
        plain = catalog.standalone_payload(json.loads(json.dumps(payload)))
        self.assertTrue(plain["recipes"][0]["image"].startswith("data:image/webp;base64,"))
        self.assertEqual(len(plain["recipes"][0]["photos"]), 1)
        self.assertIsNone(plain["recipes"][1]["image"])
        self.assertFalse(plain["recipes"][1]["has_photo"])
        full = catalog.standalone_payload(json.loads(json.dumps(payload)), with_dataset_photos=True)
        self.assertTrue(full["recipes"][1]["image"].startswith("data:image/webp;base64,"))
        self.assertEqual(full["recipes"][1]["photo_source"]["source_type"], "dataset")

    def test_real_catalog_main_photo_record(self):
        self.patch.stop()
        try:
            loaded = catalog.load_catalog()
        finally:
            self.patch.start()
        for item in loaded["recipes"]:
            with self.subTest(recipe=item["id"]):
                self.assertEqual(item["has_photo"], bool(item["photos"]))
                if item["photos"]:
                    self.assertEqual(item["image"], item["photos"][0]["image"])
                    self.assertIn(item["photo_source"]["source_type"], catalog.SOURCE_TYPES)
                    types = [photo["source_type"] for photo in item["photos"]]
                    self.assertEqual(types, sorted(types, key=catalog.MAIN_PHOTO_ORDER.get))


class MultiPhotoIndexTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        root = Path(cls.folder.name)
        cls.patch = mock.patch.multiple(catalog, WEB=root / "web", DATA=root / "data")
        cls.patch.start()
        cls.cache_dir = retrieval.CACHE_DIR
        retrieval.CACHE_DIR = root / "cache"
        colors = {"a": ["red", "yellow"], "b": ["blue"], "c": []}
        cls.recipes = []
        for recipe_id, palette in colors.items():
            photos = []
            for number, color in enumerate(palette):
                image = f"external/tw-dataset-2024/{recipe_id}/{number}.webp"
                write_photo(root / "data" / image, color)
                photos.append(dataset_photo(image))
            cls.recipes.append(recipe(recipe_id, recipe_id, photos=photos))
        cls.root = root
        cls.index = retrieval.ClipIndex(cls.recipes, name_weight=0)  # the fake text vectors do not match the fake photo vectors

    @classmethod
    def tearDownClass(cls):
        retrieval.CACHE_DIR = cls.cache_dir
        cls.patch.stop()
        cls.folder.cleanup()

    def test_every_photo_is_indexed(self):
        self.assertEqual(self.index.photo_vectors.shape[0], 3)
        self.assertEqual(self.index.photo_owner.tolist(), [0, 0, 1])
        self.assertEqual(self.index.has_photo.tolist(), [True, True, False])

    def test_second_photo_of_a_dish_is_found(self):
        yellow = self.root / "query.webp"
        write_photo(yellow, "yellow", (80, 60))
        response = self.index.search("image", "recipe", "", retrieval.read_photo(yellow))
        self.assertEqual(response["results"][0]["id"], "a")
        self.assertEqual(response["results"][-1]["signals"]["image_similarity"], 0.0)

    def test_best_photo_per_recipe(self):
        scores = retrieval.best_per_recipe(np.array([0.2, 0.9, 0.4]), np.array([0, 0, 1]), 3)
        self.assertEqual(scores.tolist(), [np.float32(0.9), np.float32(0.4), 0.0])

    def test_similar_dishes_use_the_mean_photo_vector(self):
        similar = self.index.similar_dishes()
        self.assertEqual([item["id"] for item in similar["a"]], ["b"])
        self.assertEqual(similar["c"], [])
        self.assertAlmostEqual(float(np.linalg.norm(self.index.image_vectors[0])), 1.0, places=5)

    def test_typical_photo_and_main_photo_order(self):
        typical = self.index.typical_photos()
        self.assertEqual(set(typical), {"a"})
        item = json.loads(json.dumps(self.recipes[0]))
        catalog.set_main_photo(item, 1)
        self.assertEqual(item["image"], "external/tw-dataset-2024/a/1.webp")
        self.assertEqual(item["photo_source"]["source_type"], "dataset")
        mixed = {"photos": [{"image": "w.webp", "source_type": "wikimedia"}, dataset_photo("d.webp")]}
        catalog.set_main_photo(mixed, 1)
        self.assertEqual(mixed["image"], "w.webp")

    def test_cache_is_reused(self):
        again = retrieval.ClipIndex(self.recipes, name_weight=0)
        self.assertTrue(np.array_equal(again.photo_vectors, self.index.photo_vectors))
        self.assertEqual(len(list((self.root / "cache").glob("*.npz"))), 1)


class ServeDatasetPhotoTest(unittest.TestCase):
    def test_chinese_file_names_are_served(self):
        with tempfile.TemporaryDirectory() as folder:
            photo = Path(folder) / "煎餃-1.webp"
            write_photo(photo, "orange")
            server = ThreadingHTTPServer(("127.0.0.1", 0), RecipeHandler)
            server.index, server.page = None, b"<html></html>"
            server.assets = {"/external/tw-dataset-2024/potstickers/煎餃-1.webp": photo}
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                connection = HTTPConnection("127.0.0.1", server.server_port)
                connection.request("GET", "/" + quote("external/tw-dataset-2024/potstickers/煎餃-1.webp"))
                reply = connection.getresponse()
                self.assertEqual(reply.status, 200)
                self.assertEqual(reply.read(), photo.read_bytes())
            finally:
                server.shutdown()
                server.server_close()


class MissingPhotoTest(unittest.TestCase):
    def test_only_dishes_shown_without_a_photo(self):
        # Switched-off photos do not count, so such a dish still gets one more photo.
        from tools import fetch_photos
        asked = {}

        def fill(recipe, manifest, excluded, used, per_dish, *rest):
            asked[recipe["id"]] = per_dish - len(fetch_photos.wikimedia_photos(recipe))
            return 0

        # Every dish has a photo by now, so two dishes are shown without one here.
        current = catalog.load_catalog()
        for recipe in current["recipes"][:2]:
            recipe["image"] = None
        shown = {recipe["id"] for recipe in current["recipes"] if recipe["image"]}
        with mock.patch.object(fetch_photos, "load_catalog", return_value=current), mock.patch.object(fetch_photos, "fill_recipe", fill), mock.patch.object(fetch_photos, "write_catalog_json"), \
                mock.patch.object(fetch_photos, "drop_excluded", return_value=0), mock.patch("sys.stdout"):
            fetch_photos.main(["--missing", "--no-review"])
        self.assertFalse(shown & set(asked))
        self.assertEqual(len(shown) + len(asked), len(catalog.load_catalog()["recipes"]))
        self.assertEqual(set(asked.values()), {1})


class CoverageTest(unittest.TestCase):
    def test_complete_needs_photos_grams_and_nutrients(self):
        nutrients = {"egg": {"per_100g": {"kcal": 1, "protein": 1, "fat": 1, "carbs": 1}}}
        five = [{"image": "w.webp", "source_type": "wikimedia", "dataset": None}] + [dataset_photo(f"x{i}.webp") for i in range(4)]
        items = [recipe("full", "全", photos=five), recipe("few", "少", photos=five[:2]),
                 recipe("grams", "克", photos=five), recipe("nutrient", "營", photos=five)]
        items[2]["ingredients"][0]["grams"] = 0
        items[3]["ingredients"][0]["nutrient_id"] = "missing"
        rows = coverage_report.coverage(items, nutrients)
        self.assertEqual([row["complete"] for row in rows], [True, False, False, False])
        self.assertEqual(rows[0]["by_source"], {"tw-dataset-2024": 4, "Wikimedia": 1})
        text = coverage_report.report_markdown(rows, {("food101", "未知食物"): 3})
        self.assertIn("完整料理 1 道**，離 100 道還差 99 道", text)
        self.assertIn("≥ 3 張時，完整料理 1 道", text)
        self.assertEqual([row["complete_loose"] for row in rows], [True, False, False, False])
        self.assertIn("| Wikimedia | 4 | 4 | 4 |", text)
        self.assertIn("| tw-dataset-2024 | 13 | 4 | 0 |", text)
        self.assertIn("| food101 | 0 | 3 |", text)
        self.assertIn("還缺照片的菜（1 道", text)
        self.assertIn("少 2 張", text)
        empty = coverage_report.coverage([recipe("none", "無", photos=[])], nutrients)
        text = coverage_report.report_markdown(empty, {})
        self.assertIn("#### 還沒有照片（1 道）", text)
        self.assertIn("無（none）", text)


if __name__ == "__main__":
    unittest.main()
