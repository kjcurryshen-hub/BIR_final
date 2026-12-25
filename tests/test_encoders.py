# Model choice (config.json, encoders.py), Chinese-CLIP with Traditional → Simplified text, per-model index caches,
# 「無法確定」 and the evaluation script, all with fake encoders (no model is downloaded).

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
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
import evaluate  # noqa: E402
import retrieval  # noqa: E402

COLORS = {"oyster": "orange", "beef": "brown", "tea": "beige", "rice": "white"}


def write_photo(path, color, size=(64, 48)):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", size, color).save(path, "WEBP")


def small_recipes(root):
    recipes = []
    for recipe_id, title in (("oyster", "蚵仔煎"), ("beef", "紅燒牛肉麵"), ("tea", "珍珠奶茶"), ("rice", "滷肉飯")):
        image = f"images/dishes/{recipe_id}.webp"
        write_photo(root / "web" / image, COLORS[recipe_id])
        recipes.append({"id": recipe_id, "title": title, "english": recipe_id, "description": title, "aliases": [],
                        "search_terms": [], "tags": [], "minutes": 20, "servings": 1,
                        "nutrition": {"kcal": 300, "protein": 10, "fat": 10, "carbs": 40},
                        "ingredients": [{"name": "雞蛋", "grams": 50, "nutrient_id": "egg"}],
                        "image": image, "photos": [{"image": image, "source_type": "wikimedia", "dataset": None}]})
    return recipes


class TempProject(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        self.patch = mock.patch.multiple(catalog, WEB=self.root / "web", DATA=self.root / "data")
        self.patch.start()
        self.cache_dir = retrieval.CACHE_DIR
        retrieval.CACHE_DIR = self.root / "cache"
        self.recipes = small_recipes(self.root)

    def tearDown(self):
        retrieval.CACHE_DIR = self.cache_dir
        self.patch.stop()
        self.folder.cleanup()


class ConfigTest(unittest.TestCase):
    def test_defaults_and_overrides(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "config.json"
            defaults = encoders.load_config(path)
            self.assertEqual((defaults["model"], defaults["chinese_clip_simplified"]), ("chinese-clip", False))
            path.write_text(json.dumps({"model": "openai-clip", "uncertain_threshold": {"chinese-clip": 0.4}}), encoding="utf-8")
            config = encoders.load_config(path)
            self.assertEqual(config["model"], "openai-clip")
            self.assertEqual(config["uncertain_threshold"], {"openai-clip": 0.8, "chinese-clip": 0.4})
            for stored in ({"model": "gpt"}, {"chinese_clip_simplified": "no"}):
                path.write_text(json.dumps(stored), encoding="utf-8")
                with self.assertRaises(ValueError):
                    encoders.load_config(path)

    def test_project_config_uses_chinese_clip_with_traditional_text(self):
        config = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(config["model"], "chinese-clip")
        self.assertIs(config["chinese_clip_simplified"], False)
        self.assertEqual(config["uncertain_threshold"]["chinese-clip"], 0.72)
        self.assertEqual(encoders.load_config(), encoders.load_config(ROOT / "config.json"))

    def test_make_encoder_reads_the_text_setting_from_config(self):
        with mock.patch.object(encoders, "load_config", return_value={"chinese_clip_simplified": False}):
            self.assertFalse(encoders.make_encoder("chinese-clip").simplified)
            self.assertTrue(encoders.make_encoder("chinese-clip", simplified=True).simplified)
        with mock.patch.object(encoders, "load_config", return_value={"chinese_clip_simplified": True}):
            self.assertTrue(encoders.make_encoder("chinese-clip").simplified)

    def test_unknown_model_name(self):
        with self.assertRaises(ValueError):
            encoders.make_encoder("gpt")


class ChineseClipTest(unittest.TestCase):
    def test_text_is_converted_to_simplified_and_vectors_are_normalised(self):
        encoder = encoders.make_encoder("chinese-clip", simplified=True)
        self.assertEqual(encoder.prepare("滷肉飯、臺灣"), "卤肉饭、台湾".replace("湾", "灣"))
        fake_models.FakeChineseClipProcessor.texts_seen.clear()
        vectors = encoder.encode_texts(["滷肉飯", "蝦仁"])
        self.assertEqual(fake_models.FakeChineseClipProcessor.texts_seen, ["卤肉饭", "虾仁"])
        self.assertEqual(vectors.shape, (2, fake_models.DIM))
        self.assertTrue(np.allclose(np.linalg.norm(vectors, axis=1), 1))
        images = encoder.encode_images([Image.new("RGB", (32, 32), "red")])
        self.assertAlmostEqual(float(np.linalg.norm(images[0])), 1.0, places=5)
        self.assertEqual(encoder.encode_texts([]).shape, (0, fake_models.DIM))

    def test_traditional_variant_keeps_the_text(self):
        encoder = encoders.make_encoder("chinese-clip", simplified=False)
        fake_models.FakeChineseClipProcessor.texts_seen.clear()
        encoder.encode_texts(["滷肉飯"])
        self.assertEqual(fake_models.FakeChineseClipProcessor.texts_seen, ["滷肉飯"])
        self.assertNotEqual(encoder.cache_name, encoders.make_encoder("chinese-clip", simplified=True).cache_name)
        self.assertNotEqual(encoder.fingerprint, encoders.make_encoder("chinese-clip", simplified=True).fingerprint)

    def test_both_models_share_the_interface(self):
        for name in encoders.MODELS:
            encoder = encoders.make_encoder(name)
            self.assertEqual(encoder.name, name)
            self.assertEqual(encoder.encode_texts(["蚵仔煎"]).shape[1], encoder.dimension)
            self.assertEqual(encoder.encode_images([Image.new("RGB", (8, 8))]).shape[1], encoder.dimension)


class IndexCacheTest(TempProject):
    def caches(self):
        return sorted(path.name.rsplit("-", 1)[0] for path in (self.root / "cache").glob("*.npz"))

    def test_cache_file_names_carry_the_model_and_switching_rebuilds(self):
        openai = retrieval.ClipIndex(self.recipes, model="openai-clip")
        # config.json keeps Chinese-CLIP text in Traditional Chinese (chinese_clip_simplified: false).
        chinese = retrieval.ClipIndex(self.recipes, model="chinese-clip")
        self.assertEqual(self.caches(), ["chinese-clip-zh-hant", "openai-clip"])
        self.assertEqual((openai.model, chinese.model), ("openai-clip", "chinese-clip"))
        simplified = retrieval.ClipIndex(self.recipes, encoder=encoders.make_encoder("chinese-clip", simplified=True))
        self.assertEqual(self.caches(), ["chinese-clip", "chinese-clip-zh-hant", "openai-clip"])
        self.assertEqual(simplified.text_vectors.shape, chinese.text_vectors.shape)
        self.assertTrue(np.array_equal(simplified.photo_vectors, chinese.photo_vectors))
        self.assertEqual(simplified.threshold, chinese.threshold)

    def test_same_image_model_reuses_photo_vectors(self):
        retrieval.ClipIndex(self.recipes, model="chinese-clip")
        encoder = encoders.make_encoder("chinese-clip", simplified=True)
        with mock.patch.object(encoder, "encode_images", side_effect=AssertionError("photos encoded again")):
            retrieval.ClipIndex(self.recipes, encoder=encoder)
        other = encoders.make_encoder("openai-clip")
        with mock.patch.object(other, "encode_images", wraps=other.encode_images) as encode:
            retrieval.ClipIndex(self.recipes, encoder=other)
        self.assertTrue(encode.called)

    def test_changed_recipes_replace_the_old_cache_of_the_same_model(self):
        retrieval.ClipIndex(self.recipes, model="chinese-clip")
        first = {path.name for path in (self.root / "cache").glob("*.npz")}
        self.recipes[0]["description"] = "新的描述"
        retrieval.ClipIndex(self.recipes, model="chinese-clip")
        second = {path.name for path in (self.root / "cache").glob("*.npz")}
        self.assertEqual(len(second), 1)
        self.assertNotEqual(first, second)

    def test_recognize_reports_top_five_and_uncertainty(self):
        index = retrieval.ClipIndex(self.recipes, model="chinese-clip", threshold=0.5, name_weight=0)
        photo = Image.new("RGB", (80, 60), "orange")
        sure = index.recognize(photo)
        self.assertEqual(sure["results"][0]["id"], "oyster")
        self.assertEqual(sure["results"][0]["photo"], "images/dishes/oyster.webp")
        self.assertLessEqual(len(sure["results"]), 5)
        self.assertFalse(sure["uncertain"])
        self.assertGreaterEqual(sure["margin"], 0)
        self.assertTrue(index.recognize(photo, threshold=1.01)["uncertain"])
        self.assertEqual(index.recognize(photo)["model"], "chinese-clip")


class EvaluateTest(TempProject):
    def test_ranking_metrics(self):
        row = evaluate.ranking_metrics(["b", "a", "c", "d", "e"], ["a"])
        self.assertEqual((row["Top-1"], row["Top-3"], row["Top-5"], row["P@1"], row["MRR"]), (0.0, 1.0, 1.0, 0.0, 0.5))
        self.assertAlmostEqual(row["nDCG@3"], 1 / np.log2(3))
        self.assertEqual(evaluate.ranking_metrics(["x", "y", "z", "w", "a"], ["a"])["Top-3"], 0.0)

    def test_eval_photos_groups_and_limit(self):
        folder = self.root / "eval_photos"
        for name in ("tw-dataset-2024-蚵仔煎-1.webp", "tw-dataset-2024-蚵仔煎-2.webp", "own_kitchen.webp"):
            write_photo(folder / "oyster" / name, "orange")
        for name in ("food101-hot_dog-1.webp", "food101-hot_dog-2.webp", "food101-ramen-1.webp"):
            write_photo(folder / "_unknown" / name, "red")
        write_photo(folder / "not-a-recipe" / "x.webp", "red")
        known, unknown, ignored = evaluate.eval_photos(folder, {"oyster"})
        self.assertEqual((len(known), len(unknown), ignored), (3, 3, ["not-a-recipe"]))
        self.assertEqual(sum(item["own"] for item in known), 1)
        known, unknown, _ = evaluate.eval_photos(folder, {"oyster"}, limit=1)
        self.assertEqual((len(known), sorted(item["label"] for item in unknown)),
                         (1, ["food101-hot_dog-1.webp", "food101-ramen-1.webp"]))

    def test_sweep_and_false_reject_threshold(self):
        known = [{"top": value, "metrics": {"Top-1": 1.0}} for value in (0.9, 0.85, 0.8, 0.75, 0.7)]
        unknown = [{"top": value} for value in (0.72, 0.6, 0.5)]
        table, marks = evaluate.sweep(known, unknown)
        rejections = [row["未知食物拒答率"] for row in table]
        self.assertEqual(rejections, sorted(rejections))
        # The suggested threshold comes from the known photos alone (about 10% of them rejected).
        self.assertEqual(marks["threshold"], round(evaluate.threshold_at_false_reject(known), 3))
        self.assertIn(marks["threshold"], [row["門檻"] for row in table])
        self.assertEqual(marks["labels"], marks["threshold"])
        self.assertAlmostEqual(evaluate.threshold_at_false_reject(known, 0.0), 0.7)

    def run_main(self, *arguments, failing=None):
        folder = self.root / "eval_photos"
        write_photo(folder / "oyster" / "tw-dataset-2024-蚵仔煎-1.webp", "orange", (70, 50))
        write_photo(folder / "beef" / "own_bowl.webp", "brown", (70, 50))
        write_photo(folder / "_unknown" / "food101-hot_dog-1.webp", "purple")
        queries = self.root / "queries.json"
        queries.write_text(json.dumps({"queries": [
            {"mode": "text", "target": "recipe", "query": "蚵仔煎", "relevant": ["oyster"]},
            {"mode": "text", "target": "photo", "query": "奶茶", "relevant": ["tea"]}]}, ensure_ascii=False), encoding="utf-8")
        real = encoders.make_encoder

        def make(name, device=None, simplified=None):
            if failing and (name, simplified) == failing:
                raise OSError("模型下載失敗（測試）")
            return real(name, device, simplified=simplified)

        report = self.root / "report.md"
        config_before = (ROOT / "config.json").read_text(encoding="utf-8")
        with mock.patch.object(evaluate, "EVAL_PHOTOS", folder), \
                mock.patch.object(evaluate, "RAW_FOOD101", self.root / "raw"), \
                mock.patch.object(evaluate, "EXCLUDE", self.root / "photo_exclude.txt"), \
                mock.patch.object(evaluate, "load_catalog", return_value={"recipes": self.recipes}), \
                mock.patch.object(encoders, "make_encoder", make), redirect_stdout(io.StringIO()), \
                mock.patch("sys.stderr", io.StringIO()):
            evaluate.main(["--queries", str(queries), "--report", str(report), *arguments])
        self.assertEqual((ROOT / "config.json").read_text(encoding="utf-8"), config_before)
        return report.read_text(encoding="utf-8")

    def test_single_model_report(self):
        text = self.run_main("--sweep")
        self.assertIn("eval_photos 全部獨立照片 | 2 |", text)
        self.assertIn("自己拍（own_） | 1 |", text)
        self.assertIn("未知食物拒答率", text)
        self.assertIn("sanity check｜資料增強", text)
        self.assertIn("「無法確定」門檻掃描", text)
        self.assertIn("ms", text)

    def test_report_compares_the_runs_before_and_after_the_exclusions(self):
        write_photo(self.root / "raw" / "falafel" / "00001.jpg", "purple")
        (self.root / "data").mkdir(exist_ok=True)
        (self.root / "data" / "unknown_labels.json").write_text(
            json.dumps({"labels": [{"name": "熱狗堡", "class": "hot_dog", "dataset": "food101"}]}, ensure_ascii=False),
            encoding="utf-8")
        first = self.run_main()
        self.assertIn("未收錄類別候選（zero-shot 拒答）加入前後", first)
        self.assertIn("| 加入後（門檻＋候選，config.json） | 0.720 |", first)
        self.assertIn("## 排除標錯照片前後的比較", first)
        self.assertIn("還沒有排除前的數字", first)
        self.assertIn("未列入候選的未知食物 1 張", first)
        (self.root / "photo_exclude.txt").write_text("# 註解\ndataset/food101/x/1.jpg\n", encoding="utf-8")
        second = self.run_main()
        self.assertIn("這次排除 1 張照片", second)
        self.assertIn("排除前：0 張排除；排除後：1 張排除。", second)
        self.assertRegex(second, r"\| 排除前 \d{4}-\d\d-\d\d \| 4 \| 2 \| 1 \|")
        # The same exclusions again: the comparison keeps the run before the list changed.
        third = self.run_main()
        self.assertIn("排除前：0 張排除；排除後：1 張排除。", third)
        self.assertEqual(len(evaluate.SUMMARY_RE.findall(third)), 1)
        stored = json.loads(evaluate.SUMMARY_RE.search(third).group(1))
        self.assertEqual(stored["current"]["photos"], {"oyster": 1, "beef": 1, "tea": 1, "rice": 1})
        # Fewer index photos after the exclusions are listed per dish.
        stored["baseline"]["photos"]["oyster"] = 3
        lines = evaluate.exclusion_section(stored["baseline"], stored["current"])
        self.assertIn("索引照片變少的菜（1 道）：oyster 3→1", "\n".join(lines))

    def test_compare_models_skips_a_model_that_fails(self):
        text = self.run_main("--compare-models", "--limit-per-dish", "1", failing=("chinese-clip", False))
        self.assertIn("## 模型比較（同一份測試集）", text)
        self.assertIn("跳過的模型", text)
        self.assertIn("模型下載失敗（測試）", text)
        self.assertIn("Chinese-CLIP ViT-B/16（文字轉簡體）", text)
        self.assertIn("不會自動修改 config.json", text)
        self.assertIn("快速版", text)


if __name__ == "__main__":
    unittest.main()
