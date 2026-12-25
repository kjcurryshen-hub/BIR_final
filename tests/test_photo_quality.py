# Photos that are switched off (data/photo_quarantine.txt): the rules of tools/photo_quality.py, the catalog without
# them, the review page that brings them back and the photo vector cache. Fake vectors only, no model.

import json
import sys
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path
from unittest import mock

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests import fake_models  # noqa: E402

fake_models.install()

import catalog  # noqa: E402
import encoders  # noqa: E402
import retrieval  # noqa: E402
from tools import photo_quality as quality  # noqa: E402
from tools import photo_review as review  # noqa: E402

PLANT = "wikimedia/aiyu-jelly/Aiyu plant.jpg"
JELLY = "wikimedia/aiyu-jelly/Aiyu jelly.jpg"
OYSTER = "dataset/tw-dataset-2024/蚵仔煎/蚵仔煎-1.jpg"


def write_photo(path, color):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (32, 24), color).save(path, "WEBP")


class RuleTest(unittest.TestCase):
    def rows(self):
        # Ten dishes on their own axis with two good photos each, and one photo of dish 0 that looks like dish 9.
        recipes = [{"id": f"dish-{number}", "title": f"菜{number}"} for number in range(10)]
        prompts = np.eye(10, dtype=np.float32)
        owner = np.array([number for number in range(10) for _ in range(2)] + [0])
        vectors = np.stack([prompts[number] for number in owner])
        vectors[-1] = np.linspace(0, 1, 10)
        vectors = encoders.normalize(vectors)
        lines = [f"wikimedia/dish-{number}/{place}.jpg" for place, number in enumerate(owner)]
        return quality.score_photos(recipes, vectors, owner, prompts, lines)

    def test_three_scores_of_every_photo(self):
        rows = self.rows()
        self.assertEqual((rows[0]["rank"], round(rows[0]["name"], 3)), (1, 1.0))
        self.assertEqual((rows[-1]["rank"], rows[-1]["looks_like"]), (10, "菜9"))
        self.assertAlmostEqual(rows[2]["same"], 1.0, places=5)
        self.assertLess(rows[-1]["same"], 0.1)

    def test_scores_the_visual_check_and_restored_photos(self):
        rows = self.rows()
        wrong, low = rows[2]["line"], rows[-1]["line"]
        quality.judge(rows, {wrong: (False, "植物"), low: (True, "")})
        off = {row["line"]: row for row in rows if row["off"]}
        self.assertEqual(set(off), {wrong, low})
        self.assertFalse(off[wrong]["suggested"])
        self.assertIn("看圖不正確：植物", off[wrong]["reason"])
        self.assertTrue(off[low]["suggested"])
        self.assertTrue(off[low]["reason"].startswith("建議加回"))
        self.assertIn("排名第 10（最像菜9）", off[low]["reason"])
        quality.judge(rows, {wrong: (False, "植物")}, restored={wrong, low})
        self.assertFalse(any(row["off"] for row in rows))

    def test_report_lists_dishes_without_a_correct_photo(self):
        rows = self.rows()
        gone = {row["line"]: (False, "樹木") for row in rows if row["id"] == "dish-3"}
        quality.judge(rows, gone)
        for row in rows:
            row["image"] = f"images/{row['id']}.webp"
        recipes = [{"id": f"dish-{number}", "title": f"菜{number}"} for number in range(11)]
        text = quality.report(rows, recipes, gone)
        self.assertIn("### 2.1 照片全部停用（1 道）", text)
        self.assertIn("| 菜3 | dish-3 | 2 | 看圖不正確：樹木（2 張） |", text)
        self.assertIn("### 2.2 原本就沒有照片（1 道）\n\n菜10", text)
        self.assertIn('<img src="../web/images/dish-3.webp"', text)


class QuarantineTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        self.data, self.web = self.root / "data", self.root / "web"
        write_photo(self.web / "images" / "plant.webp", "green")
        write_photo(self.web / "images" / "jelly.webp", "orange")
        write_photo(self.data / "external" / "tw-dataset-2024" / "aiyu-jelly" / "蚵仔煎-1.webp", "red")
        (self.data / "external" / "imported.json").write_text(json.dumps(
            {"sources": {"index/tw-dataset-2024/aiyu-jelly/蚵仔煎-1.webp": OYSTER}}, ensure_ascii=False), encoding="utf-8")
        recipe = {
            "id": "aiyu-jelly", "title": "愛玉", "servings": 1, "ingredients": [], "image": "images/plant.webp",
            "photo_source": {"url": "https://commons.wikimedia.org/wiki/File:Aiyu_plant.jpg"},
            "photos": [{"image": "images/jelly.webp", "source_type": "wikimedia", "file": "Aiyu jelly.jpg"},
                       {"image": "external/tw-dataset-2024/aiyu-jelly/蚵仔煎-1.webp", "source_type": "dataset",
                        "dataset": "tw-dataset-2024"}]}
        (self.data / "catalog.json").write_text(json.dumps(
            {"hero": {"id": "aiyu-jelly"}, "sample": {}, "recipes": [recipe]}, ensure_ascii=False), encoding="utf-8")
        (self.data / "nutrients.json").write_text("{}", encoding="utf-8")
        self.patch = mock.patch.multiple(catalog, WEB=self.web, DATA=self.data, OWN_PHOTOS=self.web / "images" / "own")
        self.patch.start()
        self.quarantine = self.data / catalog.QUARANTINE

    def tearDown(self):
        self.patch.stop()
        self.folder.cleanup()

    def photos(self, **options):
        recipe = catalog.load_catalog(**options)["recipes"][0]
        return recipe["image"], len(recipe["photos"])

    def test_switched_off_photos_are_skipped_and_come_back(self):
        self.assertEqual(self.photos(), ("images/plant.webp", 3))
        self.quarantine.write_text(f"# 說明\n{PLANT}\t看圖不正確：植物\n{OYSTER}\t標錯\n", encoding="utf-8")
        self.assertEqual(self.photos(), ("images/jelly.webp", 1))
        self.assertEqual(self.photos(with_quarantined=True), ("images/plant.webp", 3))
        self.assertTrue((self.web / "images" / "plant.webp").is_file())
        self.quarantine.write_text(f"{PLANT}\t植物\n{JELLY}\t模糊\n{OYSTER}\t標錯\n", encoding="utf-8")
        loaded = catalog.load_catalog()
        self.assertEqual((loaded["recipes"][0]["image"], loaded["recipes"][0]["has_photo"]), (None, False))
        self.assertFalse([path for path in catalog.photo_paths(loaded) if path])
        self.quarantine.write_text(f"{catalog.RESTORED}{PLANT}\n", encoding="utf-8")
        self.assertEqual(self.photos(), ("images/plant.webp", 3))

    def test_review_page_shows_the_reason_and_saves_the_list(self):
        self.quarantine.write_text(f"{PLANT}\t看圖不正確：植物\n{JELLY}\t建議加回：分數低\n{catalog.RESTORED}{OYSTER}\n",
                                   encoding="utf-8")
        page = self.root / "docs" / "photo_review.html"
        encoder = mock.Mock(spec=["encode_texts", "encode_images", "fingerprint", "dimension"],
                            fingerprint=["fake-review"], dimension=2,
                            encode_texts=lambda texts: encoders.normalize([[1.0, 0.0] for _ in texts]),
                            encode_images=lambda images: encoders.normalize([[1.0, 0.2] for _ in images]))
        items = review.build(encoder, page, self.data / "photo_exclude.txt", self.data / "catalog.json", self.quarantine,
                             external=self.data / "external", eval_dir=self.root / "eval", web=self.web, raw=self.root / "raw")
        self.assertEqual({item["line"]: item["off"] for item in items},
                         {PLANT: "看圖不正確：植物", JELLY: "建議加回：分數低", OYSTER: None})
        text = page.read_text(encoding="utf-8")
        self.assertIn(f'data-off="{PLANT}" data-reason="看圖不正確：植物" checked>停用', text)
        self.assertIn(f'data-off="{JELLY}" data-reason="建議加回：分數低" checked data-suggested>停用', text)
        self.assertIn(f'data-off="{OYSTER}" data-reason="">停用', text)
        self.assertIn(f'new Set(["{OYSTER}"])', text)
        server = review.ThreadingHTTPServer(("127.0.0.1", 0), review.ReviewHandler)
        server.exclude, server.quarantine = self.data / "photo_exclude.txt", self.quarantine
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            connection = HTTPConnection("127.0.0.1", server.server_port)
            body = f"# 說明\n{PLANT}\t看圖不正確：植物\n{catalog.RESTORED}{JELLY}\n".encode("utf-8")
            connection.request("POST", "/save-quarantine", body, {"Content-Type": "text/plain; charset=utf-8"})
            self.assertEqual(connection.getresponse().status, 204)
        finally:
            server.shutdown()
            server.server_close()
        self.assertEqual(catalog.read_quarantine(self.quarantine), {PLANT: "看圖不正確：植物"})
        self.assertEqual(review.read_restored(self.quarantine), {JELLY})
        self.assertFalse((self.data / "photo_exclude.txt").exists())

    def test_only_new_photos_are_encoded(self):
        paths = [self.web / "images" / "plant.webp", self.web / "images" / "jelly.webp"]
        keys = [retrieval.photo_hash(path) for path in paths]
        encoder = mock.Mock(dimension=2, fingerprint=["fake"], image_fingerprint=["fake", 1])
        encoder.encode_images.side_effect = lambda images: np.ones((len(images), 2), dtype=np.float32)
        with mock.patch.object(retrieval, "CACHE_DIR", self.root / "cache"):
            retrieval.save_cache(retrieval.CACHE_DIR / "photos-fake.npz", photos=np.full((1, 2), 5, dtype=np.float32),
                                 photo_keys=np.array(keys[:1], dtype="U64"), image_model=np.array(retrieval.image_model(encoder)))
            vectors = retrieval.encode_photos(encoder, paths, keys)
            self.assertEqual(vectors.tolist(), [[5, 5], [1, 1]])
            self.assertEqual(len(encoder.encode_images.call_args.args[0]), 1)
            encoder.image_fingerprint = ["other model"]
            self.assertEqual(retrieval.encode_photos(encoder, paths, keys).tolist(), [[1, 1], [1, 1]])


if __name__ == "__main__":
    unittest.main()
