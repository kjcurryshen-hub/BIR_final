# Adding reviewed photos (tools/add_photos.py) in a temporary project, with a fake hash instead of imagehash.

import csv
import io
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from catalog import SOURCE_TYPES, photo_line, recipe_photos  # noqa: E402
from tools import add_photos  # noqa: E402

COLORS = {"red": (200, 0, 0), "green": (0, 200, 0), "blue": (0, 0, 200), "white": (250, 250, 250)}


def color_hash(path):
    # Photos of the same colour count as the same picture.
    with Image.open(path) as image:
        pixel = image.convert("RGB").getpixel((5, 5))
    return sum((0xFFFF if value > 100 else 0) << (16 * place) for place, value in enumerate(pixel))


def row(file, **values):
    base = {"recipe_id": "shrimp-roll", "file": file, "source_type": "openverse", "source_file": file, "url": "https://example.org/p",
            "credit": "someone", "license": "CC BY 2.0", "license_url": "https://creativecommons.org/licenses/by/2.0/"}
    return {**base, **values}


class AddPhotosTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.folder, self.web, self.eval_dir = self.root / "new", self.root / "web", self.root / "eval_photos"
        self.data = {"recipes": [{"id": "shrimp-roll", "title": "蝦捲"}, {"id": "aiyu", "title": "愛玉"}]}
        for name in COLORS:
            self.picture(self.folder / f"{name}.jpg", name, "JPEG")

    def tearDown(self):
        self.temp.cleanup()

    def picture(self, path, color, kind="WEBP", size=(900, 600)):
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", size, COLORS[color]).save(path, kind)

    def add(self, rows, switched_off=frozenset(), **options):
        with open(self.folder / "photos.csv", "w", encoding="utf-8-sig", newline="") as file:
            writer = csv.DictWriter(file, add_photos.COLUMNS)
            writer.writeheader()
            writer.writerows(rows)
        return add_photos.add_photos(self.folder, self.data, self.web, self.eval_dir, switched_off, hasher=color_hash,
                                     out=io.StringIO(), **options)

    def test_photo_is_saved_with_author_and_license(self):
        result = self.add([row("red.jpg"), row("green.jpg", source_type="opendata", recipe_id="aiyu")])
        self.assertEqual(result["added"], {"shrimp-roll": 1, "aiyu": 1})
        photo = self.data["recipes"][0]["photos"][0]
        self.assertEqual((photo["source_type"], photo["credit"], photo["license"]), ("openverse", "someone", "CC BY 2.0"))
        with Image.open(self.web / photo["image"]) as saved:
            self.assertEqual((saved.format, max(saved.size)), ("WEBP", 720))
        self.assertIn(photo["source_type"], SOURCE_TYPES)
        self.assertEqual(photo_line("shrimp-roll", photo, {}), "openverse/shrimp-roll/red.jpg")

    def test_adding_the_same_list_again_changes_nothing(self):
        self.add([row("red.jpg")])
        self.assertEqual(self.add([row("red.jpg")])["added"], {})
        self.assertEqual(len(self.data["recipes"][0]["photos"]), 1)

    def test_photos_without_rights_or_dish_are_skipped(self):
        rows = [row("red.jpg", license="CC BY-NC-ND 2.0"), row("green.jpg", credit=""), row("blue.jpg", recipe_id="pizza"),
                row("missing.jpg"), row("../red.jpg"), row("white.jpg", source_type="web")]
        reasons = [reason for _, reason in self.add(rows)["skipped"]]
        self.assertEqual(reasons, ["授權不允許改作", "缺少作者、授權或網址", "沒有這道菜", "找不到檔案", "找不到檔案", "來源類型不對"])
        self.assertEqual(self.add([row("red.jpg")], {"openverse/shrimp-roll/red.jpg"})["skipped"][0][1], "在排除或停用清單裡")

    def test_copies_of_test_photos_and_site_photos_are_skipped(self):
        self.picture(self.eval_dir / "shrimp-roll" / "1.webp", "red")
        self.picture(self.web / "images" / "dishes" / "aiyu.webp", "green")
        self.picture(self.folder / "small.jpg", "white", "JPEG", (200, 200))
        rows = [row("red.jpg"), row("green.jpg"), row("small.jpg"), row("blue.jpg"), row("blue.jpg", recipe_id="aiyu")]
        reasons = [reason for _, reason in self.add(rows)["skipped"]]
        self.assertEqual(reasons, ["和測試照片重複", "和網站的照片重複", "照片太小", "清單裡重複的照片"])

    def test_dry_run_writes_nothing(self):
        self.assertEqual(self.add([row("red.jpg")], dry_run=True)["added"], {"shrimp-roll": 1})
        self.assertNotIn("photos", self.data["recipes"][0])
        self.assertFalse((self.web / "images").exists())

    def test_added_photo_counts_as_a_photo_of_the_dish(self):
        records = [{"image": "images/tea.webp", "source_type": kind, "dataset": None} for kind in ("dataset", "openimages")]
        kinds = [photo["source_type"] for photo in recipe_photos({"id": "x", "photos": records}, self.root)]
        self.assertEqual(kinds, ["openimages", "dataset"])


if __name__ == "__main__":
    unittest.main()
