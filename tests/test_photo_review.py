# The photo review page (tools/photo_review.py) and the Wikimedia photo fetcher (tools/fetch_photos.py), with fake
# encoders and without network access.

import io
import json
import sys
import tempfile
import threading
import unittest
from contextlib import redirect_stdout
from http.client import HTTPConnection
from pathlib import Path
from unittest import mock

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests import fake_models  # noqa: E402

fake_models.install()

import encoders  # noqa: E402
from tools import fetch_photos  # noqa: E402
from tools import photo_review as review  # noqa: E402


def write_photo(path, color, size=(64, 48)):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", size, color).save(path, "WEBP" if path.suffix == ".webp" else "JPEG")


class ScoreEncoder:
    # Similarity decided by the photo colour: red photos are far from every name, the others close.
    name = "fake"
    fingerprint = ["fake-score"]
    dimension = 2

    def encode_texts(self, texts):
        return encoders.normalize([[1.0, 0.0] for _ in texts])

    def encode_images(self, images):
        return encoders.normalize([[0.1, 1.0] if image.getpixel((0, 0))[0] > 200 and image.getpixel((0, 0))[1] < 50
                                   else [1.0, 0.2] for image in images])


class ReviewPageTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        self.external, self.eval, self.web, self.raw = (self.root / name for name in ("external", "eval", "web", "raw"))
        sources = {}
        for number, color in enumerate(("green", "red", "blue")):
            relative = f"tw-dataset-2024/oyster-omelette/蚵仔煎-{number}.webp"
            write_photo(self.external / relative, color)
            sources["index/" + relative] = f"dataset/tw-dataset-2024/蚵仔煎/蚵仔煎-{number}.jpg"
        write_photo(self.eval / "oyster-omelette" / "tw-dataset-2024-蚵仔煎-9.webp", "green")
        sources["eval/oyster-omelette/tw-dataset-2024-蚵仔煎-9.webp"] = "dataset/tw-dataset-2024/蚵仔煎/蚵仔煎-9.jpg"
        write_photo(self.eval / "_unknown" / "food101-hot_dog-1.webp", "green")
        sources["eval/_unknown/food101-hot_dog-1.webp"] = "dataset/food101/hot_dog/1.jpg"
        (self.external / "imported.json").write_text(json.dumps({"sources": sources}, ensure_ascii=False), encoding="utf-8")
        write_photo(self.web / "images" / "dishes" / "aiyu-jelly" / "abc.webp", "red")
        write_photo(self.raw / "tw-dataset-2024" / "foods" / "蚵仔煎" / "蚵仔煎-7.jpg", "green")
        self.recipes = [
            {"id": "oyster-omelette", "title": "蚵仔煎"},
            {"id": "aiyu-jelly", "title": "愛玉", "photos": [{
                "image": "images/dishes/aiyu-jelly/abc.webp", "source_type": "wikimedia", "file": "Aiyu plant.jpg",
                "url": "https://commons.wikimedia.org/wiki/File:Aiyu_plant.jpg"}]},
        ]
        self.excluded = {"dataset/tw-dataset-2024/蚵仔煎/蚵仔煎-7.jpg", "wikimedia/aiyu-jelly/Gone photo.jpg"}

    def tearDown(self):
        self.folder.cleanup()

    def items(self):
        found = review.review_items(self.recipes, self.external, self.eval, self.web, self.raw, self.excluded)
        return review.mark_suspicious(review.score_items(found, ScoreEncoder()))

    def test_every_dataset_and_wikimedia_photo_is_listed(self):
        items = self.items()
        kinds = sorted(item["kind"] for item in items)
        self.assertEqual(kinds, ["eval", "excluded", "excluded", "index", "index", "index", "unknown", "wikimedia"])
        unknown = next(item for item in items if item["kind"] == "unknown")
        self.assertEqual((unknown["prompt"], unknown["group"]), ("熱狗堡", "未知：熱狗堡"))
        wiki = next(item for item in items if item["kind"] == "wikimedia")
        self.assertEqual(wiki["line"], "wikimedia/aiyu-jelly/Aiyu plant.jpg")
        gone = next(item for item in items if item["line"] == "wikimedia/aiyu-jelly/Gone photo.jpg")
        self.assertIsNone(gone["path"])
        raw = next(item for item in items if item["line"].endswith("蚵仔煎-7.jpg"))
        self.assertTrue(raw["path"].is_file())

    def test_lowest_similarity_first_marked_red_and_exclusions_checked(self):
        items = self.items()
        red = [item["line"] for item in items if item.get("red")]
        self.assertIn("dataset/tw-dataset-2024/蚵仔煎/蚵仔煎-1.jpg", red)
        self.assertNotIn("dataset/tw-dataset-2024/蚵仔煎/蚵仔煎-0.jpg", red)
        page = self.root / "docs" / "photo_review.html"
        text = review.render(items, self.excluded, page)
        oyster = text.index("蚵仔煎（oyster-omelette）")
        lowest = text.index("蚵仔煎-1.jpg", oyster)
        self.assertLess(lowest, text.index("蚵仔煎-0.jpg", oyster))
        self.assertIn('class="card is-red"', text)
        self.assertIn('data-line="dataset/tw-dataset-2024/蚵仔煎/蚵仔煎-7.jpg" checked', text)
        self.assertIn("檔案已刪除", text)
        self.assertIn("../external/tw-dataset-2024/oyster-omelette/", text)
        self.assertIn("py tools/import_dataset.py apply --unknown-per-class 3 --rebuild-index", text)
        self.assertLess(text.index("愛玉（aiyu-jelly）"), text.index("已排除（取消勾選就會恢復）"))

    def test_commons_file_from_page_address(self):
        self.assertEqual(review.commons_file("https://commons.wikimedia.org/wiki/File:Food_%E7%B4%85_(1).jpg"), "Food 紅 (1).jpg")
        self.assertEqual(review.commons_file(""), "")


class ReviewServerTest(unittest.TestCase):
    def test_export_writes_the_exclusion_file_and_only_project_photos_are_served(self):
        with tempfile.TemporaryDirectory() as folder:
            exclude = Path(folder) / "photo_exclude.txt"
            server = review.ThreadingHTTPServer(("127.0.0.1", 0), review.ReviewHandler)
            server.exclude = exclude
            server.quarantine = Path(folder) / "photo_quarantine.txt"
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                connection = HTTPConnection("127.0.0.1", server.server_port)
                body = "# 清單\ndataset/food101/hot_dog/1.jpg\nwikimedia/aiyu-jelly/Aiyu plant.jpg\n".encode("utf-8")
                connection.request("POST", "/save-exclude", body, {"Content-Type": "text/plain; charset=utf-8"})
                self.assertEqual(connection.getresponse().status, 204)
                self.assertIn("wikimedia/aiyu-jelly/Aiyu plant.jpg", exclude.read_text(encoding="utf-8"))
                connection.request("POST", "/save-exclude", b"rm -rf /\n", {"Content-Type": "text/plain"})
                response = connection.getresponse()
                response.read()
                self.assertEqual(response.status, 400)
                connection.request("GET", "/config.json")
                response = connection.getresponse()
                response.read()
                self.assertEqual(response.status, 404)
            finally:
                server.shutdown()
                server.server_close()


class FetchPhotosTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.web = Path(self.folder.name) / "web"
        write_photo(self.web / "images" / "dishes" / "aiyu-jelly.webp", "orange")
        write_photo(self.web / "images" / "dishes" / "aiyu-jelly" / "old.webp", "red")
        self.recipe = {
            "id": "aiyu-jelly", "title": "愛玉", "english": "aiyu jelly", "aliases": [],
            "image": "images/dishes/aiyu-jelly.webp",
            "photo_source": {"url": "https://commons.wikimedia.org/wiki/File:Aiyu_jelly_by_abon.jpg", "credit": "abon"},
            "photos": [{"image": "images/dishes/aiyu-jelly/old.webp", "source_type": "wikimedia", "file": "Aiyu plant.jpg"},
                       {"image": "external/x.webp", "source_type": "dataset"}],
        }

    def tearDown(self):
        self.folder.cleanup()

    def candidate(self, name):
        return {"file": name, "page": f"https://commons.wikimedia.org/wiki/File:{name}", "thumb": "https://example.org/x",
                "license": "CC BY-SA 4.0", "license_url": "https://creativecommons.org/licenses/by-sa/4.0", "credit": "someone"}

    def test_excluded_photo_is_deleted_and_replaced_by_the_best_candidates(self):
        excluded = {"wikimedia/aiyu-jelly/Aiyu plant.jpg", "wikimedia/aiyu-jelly/Bad.jpg"}
        self.assertEqual(fetch_photos.drop_excluded(self.recipe, excluded, self.web), 1)
        self.assertFalse((self.web / "images" / "dishes" / "aiyu-jelly" / "old.webp").exists())
        self.assertEqual(len(fetch_photos.wikimedia_photos(self.recipe, self.web)), 1)
        pool = [self.candidate(name) for name in ("Bad.jpg", "Used.jpg", "A.jpg", "B.jpg", "C.jpg", "D.jpg", "E.jpg")]
        colors = {"A.jpg": "blue", "B.jpg": "green", "C.jpg": "navy", "D.jpg": "teal", "E.jpg": "gray"}
        scores = {"A.jpg": 0.1, "B.jpg": 0.9, "C.jpg": 0.5, "D.jpg": 0.7, "E.jpg": 0.3}
        order = []

        def download(item):
            order.append(item["file"])
            photo = Image.new("RGB", (900, 600), colors[item["file"]])
            photo.info["file"] = item["file"]
            return photo

        def scorer(recipe, photos):
            return [scores[photo.info["file"]] for photo in photos]

        used = {"Used.jpg"}
        with mock.patch.object(fetch_photos, "candidates", return_value=pool), \
                mock.patch.object(fetch_photos, "download", download), mock.patch.object(fetch_photos, "PAUSE", 0):
            added = fetch_photos.fill_recipe(self.recipe, {}, excluded, used, 3, scorer, web=self.web)
        self.assertEqual(added, 2)
        self.assertEqual(sorted(order), ["A.jpg", "B.jpg", "C.jpg", "D.jpg"])
        new = [photo for photo in self.recipe["photos"] if photo["source_type"] == "wikimedia"]
        self.assertEqual([photo["file"] for photo in new], ["B.jpg", "D.jpg"])
        self.assertEqual(new[0]["license"], "CC BY-SA 4.0")
        with Image.open(self.web / new[0]["image"]) as saved:
            self.assertEqual((saved.format, max(saved.size)), ("WEBP", 720))
        self.assertIn("B.jpg", used)
        self.assertEqual(fetch_photos.fill_recipe(self.recipe, {}, excluded, used, 3, scorer, web=self.web), 0)

    def test_excluded_main_photo_clears_the_credit(self):
        excluded = {"wikimedia/aiyu-jelly/Aiyu jelly by abon.jpg"}
        fetch_photos.drop_excluded(self.recipe, excluded, self.web)
        self.assertIsNone(self.recipe["photo_source"])
        self.assertFalse((self.web / "images" / "dishes" / "aiyu-jelly.webp").exists())

    def test_used_files_and_categories(self):
        self.assertEqual(fetch_photos.used_files([self.recipe]), {"Aiyu jelly by abon.jpg", "Aiyu plant.jpg"})
        answer = {"query": {"pages": [{"categories": [
            {"title": "Category:Aiyu"}, {"title": "Category:Jelly"}, {"title": "Category:Food in Taipei"},
            {"title": "Category:Aiyu jelly shops"}, {"title": "Category:愛玉冰"}]}]}}
        with mock.patch.object(fetch_photos, "api", return_value=answer):
            found = fetch_photos.dish_categories(self.recipe, ["Aiyu jelly by abon.jpg"])
        self.assertEqual(found, ["Category:Aiyu", "Category:Aiyu jelly shops", "Category:愛玉冰"])
        self.assertEqual(fetch_photos.search_terms("愛玉"), '"愛玉"')
        self.assertEqual(fetch_photos.search_terms("aiyu jelly"), "aiyu jelly")

    def test_image_items_keep_free_bitmaps_with_credits(self):
        answer = {"query": {"pages": [
            {"index": 2, "title": "File:B.jpg", "imageinfo": [{"mime": "image/jpeg", "width": 800, "height": 600,
             "thumburl": "https://t/B", "descriptionurl": "https://c/B", "extmetadata": {
                 "LicenseShortName": {"value": "CC0"}, "Artist": {"value": "<a href='x'>Ann &amp; Bo</a>"}}}]},
            {"index": 1, "title": "File:A.png", "imageinfo": [{"mime": "image/png", "width": 900, "height": 700,
             "thumburl": "https://t/A", "extmetadata": {"LicenseShortName": {"value": "CC BY 4.0"}}}]},
            {"index": 3, "title": "File:small.jpg", "imageinfo": [{"mime": "image/jpeg", "width": 100, "height": 80,
             "extmetadata": {"LicenseShortName": {"value": "CC0"}}}]},
            {"index": 4, "title": "File:Logo.svg", "imageinfo": [{"mime": "image/svg+xml", "width": 900, "height": 900,
             "extmetadata": {"LicenseShortName": {"value": "CC0"}}}]}]}}
        items = fetch_photos.image_items(answer)
        self.assertEqual([item["file"] for item in items], ["A.png", "B.jpg"])
        self.assertEqual(items[1]["credit"], "Ann & Bo")
        self.assertEqual(items[0]["credit"], "Wikimedia Commons")

    def test_rate_limit_stops_without_waiting(self):
        import urllib.error
        from email.message import Message
        headers = Message()
        headers["Retry-After"] = "600"
        error = urllib.error.HTTPError("https://upload.wikimedia.org/x.jpg", 429, "Too Many Requests", headers, None)
        with mock.patch("urllib.request.urlopen", side_effect=error) as opened, \
                mock.patch.object(fetch_photos.time, "sleep") as slept:
            with self.assertRaises(fetch_photos.Limited) as raised:
                fetch_photos.fetch("https://upload.wikimedia.org/x.jpg")
        self.assertEqual(opened.call_count, 1)
        slept.assert_not_called()
        self.assertIn("600", str(raised.exception))
        # --wait-when-limited honours a short Retry-After once before trying again.
        headers.replace_header("Retry-After", "3")
        answers = [error, mock.MagicMock(__enter__=lambda self: mock.Mock(read=lambda: b"ok"), __exit__=lambda *a: None)]
        with mock.patch("urllib.request.urlopen", side_effect=answers), \
                mock.patch.object(fetch_photos.time, "sleep") as slept, \
                mock.patch.object(fetch_photos, "WAIT_WHEN_LIMITED", True):
            self.assertEqual(fetch_photos.fetch("https://upload.wikimedia.org/x.jpg"), b"ok")
        slept.assert_called_once_with(3)

    def test_busy_api_stops_after_the_allowed_tries(self):
        busy = json.dumps({"error": {"code": "cirrussearch-too-busy-error"}}).encode()
        with mock.patch.object(fetch_photos, "fetch", return_value=busy) as fetched, \
                mock.patch.object(fetch_photos.time, "sleep"), mock.patch.object(fetch_photos, "SEARCH_TRIES", 3):
            with self.assertRaises(fetch_photos.Limited):
                fetch_photos.commons_search("蚵仔煎")
            self.assertEqual(fetched.call_count, 3)
            with self.assertRaises(fetch_photos.Limited):
                fetch_photos.candidates({"id": "x", "title": "蚵仔煎", "english": "oyster omelette"}, {})
        other = json.dumps({"error": {"code": "badvalue"}}).encode()
        with mock.patch.object(fetch_photos, "fetch", return_value=other):
            with self.assertRaises(RuntimeError) as raised:
                fetch_photos.api({"list": "x"})
        self.assertNotIsInstance(raised.exception, fetch_photos.Limited)

    def test_a_limited_download_stops_the_recipe(self):
        recipe = {"id": "x", "title": "蚵仔煎", "photos": []}
        pool = [{"file": "A.jpg", "thumb": "a"}, {"file": "B.jpg", "thumb": "b"}]
        with mock.patch.object(fetch_photos, "candidates", return_value=pool), \
                mock.patch.object(fetch_photos, "download", side_effect=fetch_photos.Limited("HTTP 429")), \
                mock.patch.object(fetch_photos, "PAUSE", 0), redirect_stdout(io.StringIO()), \
                tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(fetch_photos.Limited):
                fetch_photos.fill_recipe(recipe, {}, set(), set(), 2, web=Path(folder))
        self.assertEqual(recipe["photos"], [])

    def test_reject_adds_the_main_photo_to_the_exclusion_list(self):
        exclude = Path(self.folder.name) / "photo_exclude.txt"
        exclude.write_text("dataset/food101/hot_dog/1.jpg\n", encoding="utf-8")
        with mock.patch.object(fetch_photos, "wikimedia_photos", return_value=[("images/x.webp", "Main.jpg", None)]):
            lines = fetch_photos.add_rejections([self.recipe], {"aiyu-jelly"}, exclude)
        self.assertEqual(lines, ["wikimedia/aiyu-jelly/Main.jpg"])
        self.assertEqual(exclude.read_text(encoding="utf-8").splitlines(),
                         ["dataset/food101/hot_dog/1.jpg", "wikimedia/aiyu-jelly/Main.jpg"])


if __name__ == "__main__":
    unittest.main()
