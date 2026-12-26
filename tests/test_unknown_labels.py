# Rejecting photos of food the database does not have (data/unknown_labels.json): zero-shot prompts in retrieval.py,
# the chat reply, the photo search response and the evaluation, with a small fake encoder (no model is downloaded).

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests import fake_models  # noqa: E402

fake_models.install()

import catalog  # noqa: E402
import chat  # noqa: E402
import evaluate  # noqa: E402
import retrieval  # noqa: E402

# Every key is one direction of the vector space: a text or photo is the sum of the keys it contains.
KEYS = ("熱狗堡", "蚵仔煎", "牛肉麵", "奶茶")
COLORS = {"red": "熱狗堡", "orange": "蚵仔煎", "brown": "牛肉麵", "beige": "奶茶"}


class KeyEncoder:
    name = "fake"
    cache_name = "fake"
    label = "fake"
    dimension = len(KEYS) + 1
    fingerprint = ["keys"]

    def __init__(self):
        self.texts = []

    def encode_texts(self, texts):
        self.texts += list(texts)
        rows = np.zeros((len(texts), self.dimension), dtype=np.float32)
        for row, text in zip(rows, texts):
            for number, key in enumerate(KEYS):
                row[number] += text.count(key)
            row[-1] = 0.1
        return rows / np.linalg.norm(rows, axis=1, keepdims=True)

    def encode_images(self, images):
        rows = np.zeros((len(images), self.dimension), dtype=np.float32)
        for row, image in zip(rows, images):
            color = image.getpixel((0, 0))
            name = next(name for name, value in COLORS.items() if Image.new("RGB", (1, 1), name).getpixel((0, 0)) == color)
            row[KEYS.index(COLORS[name])] = 1.0
            row[-1] = 0.2
        return rows / np.linalg.norm(rows, axis=1, keepdims=True)


LABELS = {"template": "一張{name}的照片", "min_share": 0.7,
          "labels": [{"name": "熱狗堡", "class": "hot_dog", "dataset": "food101", "prompts": ["一張熱狗堡的照片"]}]}


def write_photo(path, color):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (40, 30), color).save(path, "WEBP", lossless=True)


class TempIndex(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        self.patch = mock.patch.multiple(catalog, WEB=self.root / "web", DATA=self.root / "data")
        self.patch.start()
        self.cache_dir = retrieval.CACHE_DIR
        retrieval.CACHE_DIR = self.root / "cache"
        self.recipes = []
        for recipe_id, title, color in (("oyster", "蚵仔煎", "orange"), ("beef", "牛肉麵", "brown"), ("tea", "奶茶", "beige")):
            image = f"images/dishes/{recipe_id}.webp"
            write_photo(self.root / "web" / image, color)
            self.recipes.append({"id": recipe_id, "title": title, "english": recipe_id, "description": title,
                                 "aliases": [], "search_terms": [], "tags": [], "minutes": 20, "servings": 1,
                                 "nutrition": {"kcal": 300, "protein": 10, "fat": 10, "carbs": 40},
                                 "ingredients": [{"name": "雞蛋", "grams": 50, "nutrient_id": "egg"}], "image": image,
                                 "photos": [{"image": image, "source_type": "wikimedia", "dataset": None}]})

    def tearDown(self):
        retrieval.CACHE_DIR = self.cache_dir
        self.patch.stop()
        self.folder.cleanup()

    def index(self, labels=LABELS, encoder=None):
        return retrieval.ClipIndex(self.recipes, encoder=encoder or KeyEncoder(), threshold=0.5, unknown_labels=labels)


class UnknownMatchTest(TempIndex):
    def test_photo_of_unknown_food_is_named_but_dishes_are_still_ranked(self):
        index = self.index()
        result = index.recognize(Image.new("RGB", (40, 30), "red"))
        self.assertEqual(result["unknown"]["name"], "熱狗堡")
        self.assertEqual(result["unknown"]["class"], "hot_dog")
        self.assertGreater(result["unknown"]["score"], result["unknown"]["dish_score"])
        self.assertEqual(result["unknown"]["candidates"], 4)
        self.assertEqual(len(result["results"]), 3)
        self.assertIsNone(index.recognize(Image.new("RGB", (40, 30), "orange"))["unknown"])

    def test_min_share_and_empty_labels(self):
        photo = Image.new("RGB", (40, 30), "red")
        self.assertIsNone(self.index(dict(LABELS, min_share=1.0)).recognize(photo)["unknown"])
        index = self.index({"labels": []})
        self.assertIsNone(index.recognize(photo)["unknown"])
        self.assertEqual(index.dish_prompt_vectors.shape[0], 0)

    def test_many_foreign_foods_that_fit_a_little_reject_together(self):
        # A food nobody listed: the closest listed food is only just ahead of the closest dish, but several fit.
        names = ["熱狗堡", "漢堡", "披薩", "薯條"]
        index = self.index(dict(LABELS, labels=[{"name": name, "class": "", "dataset": "", "prompts": [name]} for name in names]))
        index.photo_vectors, index.photo_owner = np.zeros((0, 2), dtype=np.float32), np.array([], dtype=int)
        index.dish_prompt_vectors = np.array([[0.400, 0], [0.30, 0], [0.30, 0]], dtype=np.float32)
        vector = np.array([1.0, 0.0], dtype=np.float32)
        index.unknown_prompt_vectors = np.array([[0.402, 0], [0.30, 0], [0.30, 0], [0.30, 0]], dtype=np.float32)
        self.assertIsNone(index.unknown_match(vector))
        index.unknown_prompt_vectors = np.array([[0.402, 0], [0.400, 0], [0.399, 0], [0.398, 0]], dtype=np.float32)
        self.assertEqual(index.unknown_match(vector)["name"], "熱狗堡")
        # The closest name must be a listed food, however large the share is.
        index.dish_prompt_vectors = np.array([[0.403, 0], [0.30, 0], [0.30, 0]], dtype=np.float32)
        self.assertIsNone(index.unknown_match(vector))

    def test_a_photo_of_the_index_is_never_rejected(self):
        index = self.index()
        vector = index.encoder.encode_images([Image.new("RGB", (40, 30), "red")])[0]
        self.assertIsNotNone(index.unknown_match(vector))
        index.photo_vectors = np.vstack([index.photo_vectors, vector])
        index.photo_owner = np.append(index.photo_owner, 0)
        self.assertIsNone(index.unknown_match(vector))

    def test_usual_similarity_of_the_index(self):
        # Pairs of photos 0.3 rad apart, every pair on its own two axes: the nearest other photo has similarity cos(0.3).
        pairs = 30
        vectors = np.zeros((2 * pairs, 2 * pairs))
        for pair in range(pairs):
            for photo, angle in enumerate((0.0, 0.3)):
                vectors[2 * pair + photo, 2 * pair:2 * pair + 2] = np.cos(angle), np.sin(angle)
        # Copies of one picture (similarity 1) are not neighbours, and a small index keeps the strict limit.
        self.assertAlmostEqual(retrieval.usual_similarity(vectors), np.cos(0.3))
        self.assertAlmostEqual(retrieval.usual_similarity(np.concatenate([vectors, vectors])), np.cos(0.3))
        self.assertEqual(retrieval.usual_similarity(vectors[:retrieval.ENOUGH_PHOTOS - 1]), retrieval.SAME_PHOTO)
        self.assertEqual(retrieval.usual_similarity(np.zeros((0, 4))), retrieval.SAME_PHOTO)

    def test_labels_are_never_search_results(self):
        index = self.index()
        recipe_ids = {recipe["id"] for recipe in self.recipes}
        for query in ("熱狗堡", "一張熱狗堡的照片", "hot_dog"):
            for target in ("recipe", "photo"):
                response = index.search("text", target, query, None)
                self.assertTrue({item["id"] for item in response["results"]} <= recipe_ids)
                self.assertIsNone(response["unknown"])
        photo = Image.new("RGB", (40, 30), "red")
        response = index.search("image", "recipe", "", photo)
        self.assertEqual(response["unknown"]["name"], "熱狗堡")
        self.assertTrue({item["id"] for item in response["results"]} <= recipe_ids)
        self.assertIsNone(index.search("hybrid", "recipe", "蚵仔煎", photo)["unknown"])

    def test_prompts_are_cached_with_the_index(self):
        self.index()
        encoder = KeyEncoder()
        self.index(encoder=encoder)
        self.assertEqual(encoder.texts, [])
        changed = KeyEncoder()
        self.index(dict(LABELS, labels=[dict(LABELS["labels"][0], prompts=["熱狗堡"])]), encoder=changed)
        self.assertIn("熱狗堡", changed.texts)
        self.assertIn("一張蚵仔煎的照片", changed.texts)

    def test_load_unknown_labels(self):
        path = self.root / "labels.json"
        self.assertEqual(retrieval.load_unknown_labels(path)["labels"], [])
        path.write_text(json.dumps({"labels": [{"name": "薯條"}, {"name": " "}, {"name": "拉麵", "prompts": ["日式拉麵"]}]},
                                   ensure_ascii=False), encoding="utf-8")
        loaded = retrieval.load_unknown_labels(path)
        self.assertEqual([label["prompts"] for label in loaded["labels"]], [["一張薯條的照片"], ["日式拉麵"]])
        path.write_text(json.dumps({"template": "沒有名稱", "labels": []}), encoding="utf-8")
        with self.assertRaises(ValueError):
            retrieval.load_unknown_labels(path)


class PhotoNameTest(TempIndex):
    # Photo search with the dish name (name_weight > 0).
    def named(self, labels=None, weight=3.0):
        return retrieval.ClipIndex(self.recipes, encoder=KeyEncoder(), threshold=0.5,
                                   unknown_labels=labels or {"labels": []}, name_weight=weight)

    def test_a_similar_photo_of_another_dish_no_longer_wins(self):
        # The photo is 0.90 similar to a photo of 牛肉麵 and 0.85 to a photo of 奶茶, but it looks like 「奶茶」.
        index = self.named()
        photos = np.zeros((3, 5), dtype=np.float32)
        photos[0, 1] = photos[1, 2] = photos[2, 3] = 1.0
        index.photo_vectors, index.photo_owner = photos, np.array([0, 1, 2])
        vector = np.array([0, 0, 0.90, 0.85, 0], dtype=np.float32)
        index.dish_prompt_vectors = np.eye(5, dtype=np.float32)[[1, 0, 3]] * 0.4
        scores, similarity = index.photo_ranking(vector)
        self.assertEqual((int(np.argmax(similarity)), int(np.argmax(scores))), (1, 2))
        self.assertAlmostEqual(float(scores[2]), 0.85, places=5)
        # The same picture as a photo in the index keeps its dish.
        index.photo_vectors[1, 2] = 1.1
        self.assertEqual(int(np.argmax(index.photo_ranking(vector)[0])), 1)

    def test_the_middle_of_the_photo_counts_as_well(self):
        # A plate in the middle of a brown table: the whole photo looks like 牛肉麵, its middle like 蚵仔煎.
        photo = Image.new("RGB", (40, 30), "brown")
        photo.paste(Image.new("RGB", (30, 22), "orange"), (5, 4))
        index = self.index(labels={"labels": []})
        self.assertEqual(index.encode_query(photo).shape[0], 1)
        self.assertEqual(index.recognize(photo)["results"][0]["id"], "beef")
        index = retrieval.ClipIndex(self.recipes, encoder=KeyEncoder(), threshold=0.5, unknown_labels={"labels": []},
                                    center_weight=0.7)
        with mock.patch.object(retrieval, "SAME_PHOTO", 1.01):
            self.assertEqual(index.encode_query(photo).shape[0], 2)
            result = index.recognize(photo)
            self.assertEqual([item["id"] for item in result["results"][:2]], ["oyster", "beef"])
            ranked = index.search("image", "recipe", "", photo)["results"]
            self.assertEqual([item["id"] for item in ranked[:2]], ["oyster", "beef"])
        # A photo of the index itself is recognised by the whole picture.
        self.assertEqual(index.recognize(photo)["results"][0]["id"], "beef")

    def test_a_dish_without_photos_is_found_by_its_name(self):
        self.recipes[0].update(image=None, photos=[])
        photo = Image.new("RGB", (40, 30), "orange")
        self.assertNotIn("oyster", [item["id"] for item in self.named(weight=0).recognize(photo)["results"]])
        first = self.named().recognize(photo)["results"][0]
        self.assertEqual((first["id"], first["photo"], first["photo_similarity"]), ("oyster", None, None))

    def test_photo_prompt_replaces_a_misleading_name(self):
        self.recipes[0].update(title="獅子頭", photo_prompt="蚵仔煎", image=None, photos=[])
        first = self.named().recognize(Image.new("RGB", (40, 30), "orange"))["results"][0]
        self.assertEqual(first["id"], "oyster")

    def test_unknown_food_is_still_rejected(self):
        index = self.named(LABELS)
        self.assertEqual(index.recognize(Image.new("RGB", (40, 30), "red"))["unknown"]["name"], "熱狗堡")
        self.assertIsNone(index.recognize(Image.new("RGB", (40, 30), "orange"))["unknown"])


class ProjectLabelsTest(unittest.TestCase):
    def test_every_unknown_class_of_the_mapping_has_a_label(self):
        labels = retrieval.load_unknown_labels(ROOT / "data" / "unknown_labels.json")["labels"]
        with open(ROOT / "data" / "dataset_mapping.csv", encoding="utf-8-sig", newline="") as file:
            unknown = {(row["dataset"], row["dataset_class"]) for row in csv.DictReader(file) if row["role"] == "unknown"}
        raw = json.loads((ROOT / "data" / "unknown_labels.json").read_text(encoding="utf-8"))["labels"]
        listed = {(label["dataset"], label["class"]) for label in raw if "dataset" in label and "similar_to" not in label}
        self.assertEqual(listed, unknown)
        # The other labels are foreign food that looks like one dish of the database, or only a name (common food of other
        # countries that belongs to no dataset).
        ids = {recipe["id"] for recipe in json.loads((ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))["recipes"]}
        self.assertTrue({label["similar_to"] for label in raw if "similar_to" in label} <= ids)
        self.assertIn("墨西哥捲餅", {label["name"] for label in labels})
        self.assertEqual(len({label["name"] for label in labels}), len(labels))

    def test_label_names_are_not_dishes_of_the_database(self):
        recipes = json.loads((ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))["recipes"]
        names = {name for recipe in recipes for name in [recipe["title"], *recipe.get("aliases", [])]}
        labels = retrieval.load_unknown_labels(ROOT / "data" / "unknown_labels.json")["labels"]
        self.assertEqual([label["name"] for label in labels if label["name"] in names], [])


class ChatReplyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.recipes = catalog.load_catalog()["recipes"]
        cls.ids = [recipe["id"] for recipe in cls.recipes if recipe.get("image")][:5]

    def recognize(self, photo):
        results = [{"id": recipe_id, "score": 0.7 - number / 100, "photo": None} for number, recipe_id in enumerate(self.ids)]
        return {"results": results, "uncertain": True, "threshold": 0.77, "margin": 0.01, "model": "fake",
                "unknown": {"name": "熱狗堡", "class": "hot_dog", "dataset": "food101", "score": 0.41,
                            "dish": self.ids[0], "dish_score": 0.33, "candidates": 241}}

    def test_reply_names_the_food_and_lists_three_dishes_as_reference(self):
        answer = chat.respond("這是什麼？", "data:image/jpeg;base64,xx", {}, self.recipes, None, self.recognize)
        self.assertEqual(answer["intent"], "photo")
        self.assertTrue(answer["reply"].startswith("這看起來像<b>熱狗堡</b>，不是資料庫裡的台灣小吃。"))
        self.assertEqual([card["id"] for card in answer["cards"]], self.ids[:3])
        self.assertEqual(answer["interpreted"], ["資料庫沒有：熱狗堡"])
        self.assertEqual(answer["context"]["results"], self.ids[:3])
        why = chat.respond("為什麼這樣判斷？", None, answer["context"], self.recipes, None, None)
        self.assertEqual(why["intent"], "why")
        self.assertIn("最像的是「熱狗堡」0.41", why["reply"])
        self.assertIn("241 句", why["reply"])
        second = chat.respond("第二個呢", None, answer["context"], self.recipes, None, None)
        self.assertEqual(second["cards"][0]["id"], self.ids[1])

    def test_a_changed_context_falls_back_to_the_photo_explanation(self):
        answer = chat.respond("", "data:image/jpeg;base64,xx", {}, self.recipes, None, self.recognize)
        context = json.loads(json.dumps(answer["context"]))
        context["explain"][self.ids[0]]["unknown"]["score"] = "很高"
        why = chat.respond("為什麼？", None, context, self.recipes, None, None)
        self.assertIn("門檻是 0.77", why["reply"])


class EvaluateUnknownTest(unittest.TestCase):
    def rows(self):
        known = [{"top": top, "unknown": unknown, "metrics": {"Top-1": hit}}
                 for top, unknown, hit in ((0.9, None, 1.0), (0.85, None, 1.0), (0.8, "西式牛排", 1.0), (0.75, None, 0.0),
                                           (0.7, None, 1.0))]
        unknown = [{"top": top, "unknown": name, "label": f"food101-{label}-1.webp"}
                   for top, name, label in ((0.88, "熱狗堡", "hot_dog"), (0.76, None, "ramen"), (0.6, "薯條", "hot_dog"))]
        return known, unknown

    def test_outcome_before_and_after_the_labels(self):
        known, unknown = self.rows()
        before = evaluate.outcome(known, unknown, 0.77, use_labels=False)
        after = evaluate.outcome(known, unknown, 0.77, use_labels=True)
        self.assertAlmostEqual(before["已知料理答對率"], 0.6)
        self.assertAlmostEqual(before["已知料理誤拒率"], 0.4)
        self.assertAlmostEqual(before["未知食物拒答率"], 2 / 3)
        self.assertAlmostEqual(after["已知料理答對率"], 0.4)
        self.assertAlmostEqual(after["已知料理誤拒率"], 0.6)
        self.assertAlmostEqual(after["未知食物拒答率"], 1.0)

    def test_threshold_for_a_false_reject_rate_counts_label_rejections(self):
        known, _ = self.rows()
        self.assertAlmostEqual(evaluate.threshold_at_false_reject(known, 0.0), 0.7)
        # One of five known photos is already rejected by its label: 20% leaves no room for the threshold.
        threshold = evaluate.threshold_at_false_reject(known, 0.2, use_labels=True)
        self.assertAlmostEqual(evaluate.outcome(known, [], threshold, use_labels=True)["已知料理誤拒率"], 0.2)
        self.assertIsNone(evaluate.threshold_at_false_reject(known, 0.1, use_labels=True))

    def test_holdout_photos_come_from_classes_without_labels(self):
        labels = {label["class"] for label in retrieval.load_unknown_labels(ROOT / "data" / "unknown_labels.json")["labels"]}
        self.assertFalse(set(evaluate.HOLDOUT_CLASSES) & labels)
        with tempfile.TemporaryDirectory() as folder:
            raw = Path(folder)
            for name in ("scallops", "falafel"):
                for number in range(5):
                    write_photo(raw / name / f"{number:05d}.jpg", "red")
            photos = evaluate.holdout_photos(raw, per_class=3)
            self.assertEqual(len(photos), 6)
            self.assertEqual(photos[0]["label"], "food101-falafel-00000.jpg")
            self.assertEqual(evaluate.holdout_photos(raw / "missing"), [])


if __name__ == "__main__":
    unittest.main()
