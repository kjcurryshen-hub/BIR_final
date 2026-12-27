# Dataset download helpers and the class → recipe mapping of tools/import_dataset.py (no network, no models).

import io
import json
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import download_datasets as download  # noqa: E402
from tools import import_dataset as mapper  # noqa: E402

RECIPES = [
    {"id": "gua-bao", "title": "台式刈包", "english": "Taiwanese pork belly gua bao", "aliases": ["刈包", "割包", "gua bao"],
     "search_terms": ["夜市"]},
    {"id": "salty-crispy-chicken", "title": "鹽酥雞", "english": "salt and pepper popcorn chicken", "aliases": ["台式鹽酥雞"],
     "search_terms": []},
    {"id": "fried-spring-roll", "title": "炸春捲", "english": "fried spring rolls", "aliases": ["春捲", "spring roll"],
     "search_terms": []},
    {"id": "spring-roll", "title": "潤餅", "english": "run bing spring roll", "aliases": ["潤餅捲", "popiah"],
     "search_terms": []},
    {"id": "sausage-sticky-rice", "title": "大腸包小腸", "english": "sausage in sticky rice", "aliases": ["糯米腸夾香腸"],
     "search_terms": []},
    {"id": "fried-bun", "title": "水煎包", "english": "pan-fried buns", "aliases": ["煎包"], "search_terms": []},
    {"id": "shengjian-bao", "title": "生煎包", "english": "pan-fried pork buns", "aliases": ["煎包"], "search_terms": []},
    {"id": "roast-duck", "title": "烤鴨", "english": "roast duck", "aliases": ["北京烤鴨"], "search_terms": []},
]


def make_raw(root, classes):
    # classes: {dataset: {class: number of photos}} → fake photo files under root.
    for dataset, items in classes.items():
        for name, count in items.items():
            folder = root / download.SOURCES[dataset]["folder"] / name
            folder.mkdir(parents=True, exist_ok=True)
            for i in range(count):
                (folder / f"{i}.jpg").write_bytes(b"\xff\xd8\xff fake")
            (folder / "notes.txt").write_text("not a photo", encoding="utf-8")


class GuessTest(unittest.TestCase):
    def test_exact_names_fill_the_row(self):
        for name, expected in (("刈包", "gua-bao"), ("割包", "gua-bao"), ("鹽酥雞", "salty-crispy-chicken"), ("炸春捲", "fried-spring-roll")):
            with self.subTest(name=name):
                recipe_id, role, note = mapper.guess("tw-dataset-2024", name, RECIPES)
                self.assertEqual((recipe_id, role), (expected, "dish"))
                self.assertIn("相同", note)

    def test_english_plural_and_chinese_name_of_food101(self):
        self.assertEqual(mapper.guess("food101", "spring_rolls", RECIPES)[:2], ("fried-spring-roll", "dish"))
        recipe_id, role, note = mapper.guess("food101", "peking_duck", RECIPES)
        self.assertEqual((recipe_id, role), ("roast-duck", "dish"))
        self.assertIn("北京烤鴨", note)

    def test_uncertain_rows_stay_blank_with_candidates(self):
        cases = {
            "鹹酥雞": "salty-crispy-chicken",   # one character apart
            "糯米腸": "sausage-sticky-rice",    # inside a longer alias
            "煎包": "fried-bun",               # the same alias on two recipes
        }
        for name, candidate in cases.items():
            with self.subTest(name=name):
                recipe_id, role, note = mapper.guess("tw-dataset-2024", name, RECIPES)
                self.assertEqual((recipe_id, role), ("", ""))
                self.assertIn(candidate, note)

    def test_unmatched_class_depends_on_the_dataset(self):
        # Food-101 is mostly food we do not have; an unmatched Taiwanese food is left for a person to decide.
        self.assertEqual(mapper.guess("food101", "pizza", RECIPES)[1], "unknown")
        self.assertIn("披薩", mapper.guess("food101", "pizza", RECIPES)[2])
        self.assertEqual(mapper.guess("tw-dataset-2024", "咖哩魚蛋", RECIPES)[:2], ("", ""))

    def test_places_are_skipped(self):
        self.assertEqual(mapper.guess("tw-dataset-2024", "士林夜市", RECIPES)[1], "skip")

    def test_real_catalog_samples(self):
        recipes = mapper.load_recipes()
        self.assertEqual(mapper.guess("tw-dataset-2024", "魯肉飯", recipes)[:2], ("braised-pork-rice", "dish"))
        self.assertEqual(mapper.guess("food101", "hot_and_sour_soup", recipes)[:2], ("hot-sour-soup", "dish"))
        self.assertEqual(mapper.guess("food101", "hamburger", recipes)[1], "unknown")


class MappingCsvTest(unittest.TestCase):
    def test_map_writes_both_csv_files_and_keeps_edits(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            raw, mapping, ids = root / "raw", root / "dataset_mapping.csv", root / "recipe_ids.csv"
            catalog = root / "catalog.json"
            catalog.write_text(json.dumps({"recipes": RECIPES}, ensure_ascii=False), encoding="utf-8")
            make_raw(raw, {"tw-dataset-2024": {"刈包": 3, "咖哩魚蛋": 2}, "food101": {"pizza": 4}})
            out = io.StringIO()
            rows = mapper.run_map(raw=raw, mapping=mapping, recipe_ids_path=ids, catalog=catalog, out=out)
            self.assertEqual(len(rows), 3)
            self.assertTrue(mapping.read_bytes().startswith(b"\xef\xbb\xbf"))
            saved = mapper.read_csv(mapping)
            self.assertEqual(list(saved[0]), mapper.COLUMNS)
            by_class = {row["dataset_class"]: row for row in saved}
            self.assertEqual(by_class["刈包"]["image_count"], "3")
            self.assertEqual(by_class["刈包"]["recipe_title"], "台式刈包")
            self.assertIn("咖哩魚蛋", out.getvalue())   # listed as a row to confirm
            self.assertEqual(len(mapper.read_csv(ids)), len(RECIPES))

            # A person fills in the blank row; a new class appears; map runs again.
            for row in saved:
                if row["dataset_class"] == "咖哩魚蛋":
                    row.update(role="unknown", note="我確認過")
            mapper.write_csv(mapping, saved, mapper.COLUMNS)
            make_raw(raw, {"tw-dataset-2024": {"割包": 1}})
            rows = mapper.run_map(raw=raw, mapping=mapping, recipe_ids_path=ids, catalog=catalog, out=io.StringIO())
            by_class = {row["dataset_class"]: row for row in rows}
            self.assertEqual((by_class["咖哩魚蛋"]["role"], by_class["咖哩魚蛋"]["note"]), ("unknown", "我確認過"))
            self.assertEqual(by_class["割包"]["recipe_id"], "gua-bao")
            self.assertEqual(mapper.problems(rows, {r["id"] for r in RECIPES}), [])

            # --reset guesses again and drops the edit.
            rows = mapper.run_map(reset=True, raw=raw, mapping=mapping, recipe_ids_path=ids, catalog=catalog, out=io.StringIO())
            self.assertEqual({row["dataset_class"]: row for row in rows}["咖哩魚蛋"]["role"], "")

    def test_problems_lists_rows_apply_cannot_use(self):
        rows = [
            {"role": "", "recipe_id": ""},
            {"role": "dish", "recipe_id": "no-such-dish"},
            {"role": "dish", "recipe_id": ""},
            {"role": "food", "recipe_id": ""},
            {"role": "dish", "recipe_id": "gua-bao"},
            {"role": "unknown", "recipe_id": ""},
        ]
        found = mapper.problems(rows, {"gua-bao"})
        self.assertEqual([number for number, _ in found], [2, 3, 4, 5])

    def test_vanished_classes_keep_their_row(self):
        existing = [{"dataset": "food101", "dataset_class": "pizza", "image_count": "4", "recipe_id": "", "role": "unknown", "note": "x"}]
        rows, added = mapper.build_mapping(RECIPES, {"food101": {}}, existing)
        self.assertEqual((added, rows[0]["image_count"], rows[0]["role"]), (0, 0, "unknown"))

    def test_without_downloads_map_explains_what_to_do(self):
        with tempfile.TemporaryDirectory() as folder:
            out = io.StringIO()
            result = mapper.run_map(raw=Path(folder) / "raw", mapping=Path(folder) / "m.csv",
                                    recipe_ids_path=Path(folder) / "ids.csv", out=out)
            self.assertIsNone(result)
            self.assertIn("py tools/download_datasets.py", out.getvalue())
            self.assertFalse((Path(folder) / "m.csv").exists())


class DownloadTest(unittest.TestCase):
    def test_counts_and_inventory_come_from_disk(self):
        with tempfile.TemporaryDirectory() as folder:
            raw = Path(folder)
            make_raw(raw, {"tw-dataset-2024": {"刈包": 3, "蚵仔煎": 2}})
            self.assertEqual(download.class_counts("tw-dataset-2024", raw), {"刈包": 3, "蚵仔煎": 2})
            self.assertEqual(download.class_counts("food101", raw), {})
            text = download.inventory_markdown(raw)
            self.assertIn("| 刈包 | 3 |", text)
            self.assertIn("| tw-dataset-2024 |", text)
            self.assertIn("--only food101", text)   # not downloaded yet

    def test_a_gated_dataset_prints_how_to_get_access_and_the_next_one_still_runs(self):
        class GatedRepoError(Exception):
            pass

        calls = []

        def gated(**_):
            calls.append("tw")
            raise GatedRepoError("403")

        def fine(**_):
            calls.append("food101")

        out = io.StringIO()
        failed = download.run(["tw-dataset-2024", "food101"], out=out,
                              downloaders={"tw-dataset-2024": gated, "food101": fine})
        self.assertEqual((failed, calls), (["tw-dataset-2024"], ["tw", "food101"]))
        self.assertIn("Agree and access repository", out.getvalue())
        self.assertIn("login()", out.getvalue())

    def test_missing_package_is_explained(self):
        def missing(**_):
            raise ModuleNotFoundError("No module named 'datasets'", name="datasets")

        out = io.StringIO()
        self.assertEqual(download.run(["food101"], out=out, downloaders={"food101": missing}), ["food101"])
        self.assertIn("pip install huggingface_hub datasets", out.getvalue())

    def test_uec_download_fetches_only_the_listed_photos(self):
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w") as file:
            for name in ("247/1.jpg", "247/2.jpg", "9/1.jpg"):
                file.writestr("images/UECFOOD256/" + name, name)
        with tempfile.TemporaryDirectory() as folder:
            raw, extra = Path(folder) / "raw", Path(folder) / "photo_extra.txt"
            extra.write_text("dataset/uec-food256/three_cup_chicken/2.jpg = three-cup-chicken  # 三杯雞\n"
                             "dataset/uec-food256/fried_rice/1.jpg = fried-rice\n"
                             "dataset/tw-dataset-2024/刈包/刈包-1.jpg  # 刈包\n", encoding="utf-8")
            download.download_uec(raw, out=io.StringIO(), extra=extra, open_zip=lambda: archive)
            self.assertEqual(download.class_counts("uec-food256", raw), {"fried_rice": 1, "three_cup_chicken": 1})
            self.assertEqual((raw / "uec-food256" / "three_cup_chicken" / "2.jpg").read_text(), "247/2.jpg")
            # Nothing is opened when every photo is already on disk.
            download.download_uec(raw, out=io.StringIO(), extra=extra, open_zip=None)

    def test_isia_download_keeps_only_the_listed_photos(self):
        with tempfile.TemporaryDirectory() as folder:
            raw = Path(folder)
            extra = raw / "extra.txt"
            extra.write_text("dataset/isia-food500/Pig_s_trotters/Pig_s_trotters_0071.jpg = pork-knuckle  # 豬腳\n"
                             "dataset/isia-food500/Zongzi/Zongzi_0009.jpg = zongzi\n", encoding="utf-8")
            asked, out = [], io.StringIO()

            def read(wanted):
                asked.append(wanted)
                return [("Pig_s_trotters_0071", b"photo"), ("Pig_s_trotters_0072", b"other")]

            download.download_isia(raw, out=out, extra=extra, read_photos=read)
            self.assertEqual(asked, [{"Pig_s_trotters_0071", "Zongzi_0009"}])
            self.assertEqual(download.class_counts("isia-food500", raw), {"Pig_s_trotters": 1})
            self.assertIn("找不到 1 張：Zongzi_0009", out.getvalue())
            # Photos on disk are not asked for again.
            download.download_isia(raw, out=io.StringIO(), extra=extra, read_photos=read)
            self.assertEqual(asked[1], {"Zongzi_0009"})

    def test_isia_parts_that_can_hold_a_photo(self):
        groups = [("Pig's_trotters_0001.jpg", "Pig's_trotters_0100.jpg"), ("Pig's_trotters_0101.jpg", "Zongzi_0050.jpg"),
                  ("Zongzi_0051.jpg", "Zongzi_0150.png")]
        self.assertEqual(download.isia_parts(groups, {"Pig_s_trotters_0071"}), [0])
        self.assertEqual(download.isia_parts(groups, {"Zongzi_0051", "Zongzi_0009"}), [1, 2])

    def test_listed_uec_photos_name_a_known_class_and_recipe(self):
        ids = {recipe["id"] for recipe in json.loads((ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))["recipes"]}
        photos = download.read_photo_list(ROOT / "data" / "photo_extra.txt")
        listed = {photo: recipe_id for photo, recipe_id in photos.items() if "/uec-food256/" in photo}
        self.assertTrue(listed)
        for photo, recipe_id in listed.items():
            self.assertIn(photo.split("/")[2], download.UEC_CLASSES)
        # A photo of a dataset without rows in dataset_mapping.csv must name its recipe.
        for photo, recipe_id in photos.items():
            if download.SOURCES[photo.split("/")[1]].get("picked"):
                self.assertIn(recipe_id, ids, photo)
            if "/isia-food500/" in photo:
                self.assertEqual(download.isia_name(photo.split("/")[3]).rsplit("_", 1)[0], photo.split("/")[2])

    def test_image_suffix_from_bytes(self):
        self.assertEqual(download.image_suffix(b"\xff\xd8\xff\xe0rest"), ".jpg")
        self.assertEqual(download.image_suffix(b"\x89PNG\r\n\x1a\nrest"), ".png")
        self.assertEqual(download.image_suffix(b"RIFF1234WEBPrest"), ".webp")


def block_hash(path):
    # Stand-in for imagehash.phash: 64 bits from an 8 x 8 grey thumbnail compared with its mean.
    from PIL import Image
    import numpy as np
    with Image.open(path) as image:
        small = np.asarray(image.convert("L").resize((8, 8)), dtype=np.float32).ravel()
    return int("".join("1" if value > small.mean() else "0" for value in small), 2)


def write_photo(path, seed, size=(160, 120)):
    # A photo of random coloured blocks: different seeds give clearly different hashes.
    from PIL import Image
    import numpy as np
    blocks = np.random.default_rng(seed).integers(0, 256, size=(6, 8, 3), dtype=np.uint8)
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(blocks).resize(size, Image.NEAREST).save(path, "JPEG", quality=95)


class ApplyTest(unittest.TestCase):
    # tools/import_dataset.py apply on a small fake download, with block_hash instead of imagehash.

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        self.raw = self.root / "raw"
        self.web = self.root / "web"
        self.external = self.root / "external"
        self.eval = self.root / "eval_photos"
        self.report = self.root / "import_report.md"
        self.catalog = self.root / "catalog.json"
        catalog = json.loads((ROOT / "data" / "catalog.json").read_text(encoding="utf-8"))
        # Photos already in the real catalog would change the counts below.
        for recipe in catalog["recipes"]:
            recipe["photos"] = []
        self.catalog.write_bytes(json.dumps(catalog, ensure_ascii=False, indent=1).replace("\n", "\r\n").encode("utf-8"))
        tw = self.raw / download.SOURCES["tw-dataset-2024"]["folder"]
        food = self.raw / download.SOURCES["food101"]["folder"]
        seed = iter(range(1000))
        for i in range(22):
            write_photo(tw / "蚵仔煎" / f"蚵仔煎-{i}.jpg", next(seed), (1000, 800) if i == 0 else (160, 120))
        for i in range(8):
            write_photo(tw / "雞排" / f"雞排-{i}.jpg", next(seed))
        for i in range(4):
            write_photo(tw / "鹽酥雞" / f"鹽酥雞-{i}.jpg", next(seed))
        for i in range(7):
            write_photo(food / "hot_dog" / f"{100 + i}.jpg", next(seed))
        write_photo(food / "pizza" / "500.jpg", next(seed))
        # Copies: within one class (one is kept), across two recipes (both dropped), of an existing photo (dropped).
        (tw / "蚵仔煎" / "蚵仔煎-90.jpg").write_bytes((tw / "蚵仔煎" / "蚵仔煎-1.jpg").read_bytes())
        (tw / "雞排" / "雞排-90.jpg").write_bytes((tw / "蚵仔煎" / "蚵仔煎-2.jpg").read_bytes())
        write_photo(self.web / "images" / "dishes" / "existing.jpg", next(seed))
        (tw / "蚵仔煎" / "蚵仔煎-91.jpg").write_bytes((self.web / "images" / "dishes" / "existing.jpg").read_bytes())
        self.mapping = self.root / "dataset_mapping.csv"
        rows = [
            {"dataset": "tw-dataset-2024", "dataset_class": "蚵仔煎", "recipe_id": "oyster-omelette", "role": "dish"},
            {"dataset": "tw-dataset-2024", "dataset_class": "雞排", "recipe_id": "fried-chicken-cutlet", "role": "dish"},
            {"dataset": "tw-dataset-2024", "dataset_class": "鹽酥雞", "recipe_id": "salty-crispy-chicken", "role": "dish"},
            {"dataset": "food101", "dataset_class": "hot_dog", "recipe_id": "", "role": "unknown"},
            {"dataset": "food101", "dataset_class": "pizza", "recipe_id": "", "role": "skip"},
        ]
        mapper.write_csv(self.mapping, rows, mapper.COLUMNS)

    def tearDown(self):
        self.folder.cleanup()

    def apply(self, **options):
        settings = dict(index_per_dish=10, eval_per_dish=5, unknown_per_class=3, raw=self.raw, mapping=self.mapping,
                        catalog=self.catalog, external=self.external, eval_dir=self.eval, web=self.web,
                        report=self.report, hasher=block_hash, exclude=self.root / "no_exclude.txt",
                        extra=self.root / "photo_extra.txt", labels=self.root / "eval_labels.txt", out=io.StringIO())
        settings.update(options)
        return mapper.run_apply(**settings)

    def names(self, records):
        return sorted(Path(record["path"]).name for record in records)

    def test_duplicates_split_and_unknown(self):
        result = self.apply()
        reasons = {}
        for record, reason in result["dropped"]:
            reasons.setdefault(reason, []).append(Path(record["path"]).name)
        self.assertEqual(sorted(reasons["同一張照片出現在不同的類別"]), ["蚵仔煎-2.jpg", "雞排-90.jpg"])
        self.assertEqual(reasons["和現有的照片重複"], ["蚵仔煎-91.jpg"])
        self.assertEqual(len(reasons["重複的照片"]), 1)

        oyster = result["dishes"]["oyster-omelette"]
        self.assertEqual((len(oyster["index"]), len(oyster["eval"]), oyster["short"]), (10, 5, False))
        self.assertFalse(set(self.names(oyster["index"])) & set(self.names(oyster["eval"])))
        cutlet = result["dishes"]["fried-chicken-cutlet"]
        self.assertEqual((len(cutlet["index"]), len(cutlet["eval"]), cutlet["short"]), (5, 3, True))
        crispy = result["dishes"]["salty-crispy-chicken"]
        self.assertEqual((len(crispy["index"]), len(crispy["eval"]), crispy["short"]), (4, 0, True))
        self.assertEqual(len(result["unknown"][("food101", "hot_dog")]["eval"]), 3)
        self.assertNotIn(("food101", "pizza"), result["unknown"])

        index_files = sorted(self.external.glob("tw-dataset-2024/oyster-omelette/*.webp"))
        self.assertEqual(len(index_files), 10)
        self.assertEqual(len(list((self.eval / "oyster-omelette").glob("tw-dataset-2024-蚵仔煎-*.webp"))), 5)
        self.assertEqual(len(list((self.eval / "_unknown").glob("food101-hot_dog-*.webp"))), 3)
        from PIL import Image
        for path in [*self.external.rglob("*.webp"), *self.eval.rglob("*.webp")]:
            with Image.open(path) as image:
                self.assertEqual(image.format, "WEBP")
                self.assertLessEqual(max(image.size), 720)
        big = self.external / "tw-dataset-2024" / "oyster-omelette" / "蚵仔煎-0.webp"
        if big.is_file():
            with Image.open(big) as image:
                self.assertEqual(image.size, (720, 576))

        report = self.report.read_text(encoding="utf-8")
        self.assertIn("鹽酥雞（salty-crispy-chicken）：4 張", report)
        self.assertIn("| food101 | hot_dog | 7 | 3 |", report)
        self.assertIn("沒有任何照片的菜", report)

    def test_catalog_records_and_line_endings(self):
        self.apply()
        raw = self.catalog.read_bytes().decode("utf-8")
        self.assertIn("\r\n", raw)
        recipes = {recipe["id"]: recipe for recipe in json.loads(raw)["recipes"]}
        photos = recipes["oyster-omelette"]["photos"]
        self.assertEqual(len(photos), 10)
        self.assertEqual({photo["source_type"] for photo in photos}, {"dataset"})
        self.assertEqual({photo["dataset"] for photo in photos}, {"tw-dataset-2024"})
        self.assertTrue(all(photo["image"].startswith("external/tw-dataset-2024/oyster-omelette/") for photo in photos))
        self.assertTrue(all(photo["license"] for photo in photos))
        self.assertEqual(recipes["oyster-omelette"]["photo_source"]["source_type"], "wikimedia")
        self.assertFalse([photo for photo in recipes["beef-noodles"].get("photos", []) if photo["source_type"] == "dataset"])

    def test_same_seed_same_photos_and_rerun_replaces_files(self):
        first = self.apply()
        own = self.eval / "oyster-omelette" / "own_kitchen.jpg"
        own.write_bytes(b"own photo")
        again = self.apply()
        self.assertEqual(first["written"], again["written"])
        other = self.apply(seed=7, index_per_dish=6, eval_per_dish=2)
        self.assertEqual(len(list(self.external.glob("tw-dataset-2024/oyster-omelette/*.webp"))), 6)
        self.assertEqual(len(list((self.eval / "oyster-omelette").glob("tw-dataset-2024-*.webp"))), 2)
        self.assertTrue(own.is_file())
        self.assertNotEqual(first["written"]["index"], other["written"]["index"])
        recipes = {recipe["id"]: recipe for recipe in json.loads(self.catalog.read_text(encoding="utf-8"))["recipes"]}
        self.assertEqual(len(recipes["oyster-omelette"]["photos"]), 6)

    def test_importing_the_same_photos_again_leaves_the_repository_files_unchanged(self):
        self.apply()
        data = json.loads(self.catalog.read_text(encoding="utf-8"))
        recipe = next(recipe for recipe in data["recipes"] if len(recipe.get("photos", [])) > 5)
        recipe["photos"].reverse()
        mapper.write_catalog_json(self.catalog, data)
        report = self.report.read_text(encoding="utf-8")
        self.report.write_text(re.sub("產生日期：[0-9-]+", "產生日期：2026-01-02", report), encoding="utf-8")
        before = self.catalog.read_bytes(), self.report.read_bytes()
        self.apply()
        self.assertEqual((self.catalog.read_bytes(), self.report.read_bytes()), before)

    def test_a_listed_photo_with_a_copy_elsewhere_is_imported(self):
        # 蚵仔煎-91 is a copy of a photo in web/images/, 雞排-90 of a photo in the class 蚵仔煎.
        (self.root / "photo_extra.txt").write_text("dataset/tw-dataset-2024/蚵仔煎/蚵仔煎-91.jpg  # 蚵仔煎\n"
                                                   "dataset/tw-dataset-2024/雞排/雞排-90.jpg  # 雞排\n", encoding="utf-8")
        result = self.apply()
        self.assertIn("蚵仔煎-91.jpg", self.names(result["dishes"]["oyster-omelette"]["index"]))
        self.assertIn("雞排-90.jpg", self.names(result["dishes"]["fried-chicken-cutlet"]["index"]))
        self.assertEqual([record["path"].name for record, reason in result["dropped"] if reason == "同一張照片出現在不同的類別"], ["蚵仔煎-2.jpg"])
        self.assertEqual(mapper.run_extra(raw=self.raw, mapping=self.mapping, catalog=self.catalog, external=self.external,
                                          eval_dir=self.eval, web=self.web, exclude=self.root / "no_exclude.txt",
                                          extra=self.root / "photo_extra.txt", labels=self.root / "eval_labels.txt",
                                          hasher=block_hash, out=io.StringIO()), 0)

    def test_excluded_photos_are_replaced_and_the_rest_stays(self):
        first = self.apply()
        oyster = first["dishes"]["oyster-omelette"]
        index_names, eval_names = self.names(oyster["index"]), self.names(oyster["eval"])
        hot_dog = self.names(first["unknown"][("food101", "hot_dog")]["eval"])
        exclude = self.root / "photo_exclude.txt"
        exclude.write_text("# 標錯的照片\n"
                           f"dataset/tw-dataset-2024/蚵仔煎/{index_names[0]}\n"
                           f"dataset\\tw-dataset-2024\\蚵仔煎\\{eval_names[0]}  # 反斜線也可以\n\n"
                           f"dataset/food101/hot_dog/{hot_dog[0]}\n", encoding="utf-8")
        second = self.apply(exclude=exclude)
        oyster = second["dishes"]["oyster-omelette"]
        new_index, new_eval = self.names(oyster["index"]), self.names(oyster["eval"])
        self.assertEqual((len(new_index), len(new_eval), oyster["excluded"]), (10, 5, 2))
        self.assertNotIn(index_names[0], new_index + new_eval)
        self.assertNotIn(eval_names[0], new_index + new_eval)
        self.assertEqual(len(set(index_names) & set(new_index)), 9)
        self.assertEqual(len(set(eval_names) & set(new_eval)), 4)
        self.assertFalse(set(new_index) & set(new_eval))
        unknown = self.names(second["unknown"][("food101", "hot_dog")]["eval"])
        self.assertEqual(len(unknown), 3)
        self.assertNotIn(hot_dog[0], unknown)
        self.assertEqual(set(hot_dog[1:]), set(unknown) & set(hot_dog))
        self.assertIn("排除：3 張", self.report.read_text(encoding="utf-8"))
        sources = second["written"]["sources"]
        self.assertTrue(all(key.startswith(("index/", "eval/")) for key in sources))
        self.assertIn(f"dataset/tw-dataset-2024/蚵仔煎/{new_index[0]}", sources.values())

    def test_extra_photos_join_the_index_and_never_a_test_photo(self):
        plan = self.apply()["dishes"]["oyster-omelette"]
        used = {mapper.exclusion_key(record) for record in plan["index"] + plan["eval"]}
        test_photo = mapper.exclusion_key(plan["eval"][0])
        free = [f"dataset/tw-dataset-2024/蚵仔煎/蚵仔煎-{i}.jpg" for i in range(22)
                if i != 2 and f"dataset/tw-dataset-2024/蚵仔煎/蚵仔煎-{i}.jpg" not in used][:3]
        (self.root / "photo_extra.txt").write_text("\n".join(["# 看過的照片", *free[:2], test_photo]), encoding="utf-8")
        options = dict(raw=self.raw, mapping=self.mapping, catalog=self.catalog, external=self.external,
                       exclude=self.root / "no_exclude.txt", extra=self.root / "photo_extra.txt", eval_dir=self.eval,
                       labels=self.root / "eval_labels.txt", out=io.StringIO())
        self.assertEqual(mapper.run_extra(**options), 2)
        self.assertEqual(mapper.run_extra(**options), 0)  # nothing new the second time
        recipe = next(r for r in json.loads(self.catalog.read_text(encoding="utf-8"))["recipes"] if r["id"] == "oyster-omelette")
        added = [photo["image"] for photo in recipe["photos"] if photo["source_type"] == "dataset"]
        self.assertEqual(len(added), len(plan["index"]) + 2)
        # A new import gives the same photos: the picked ones, the extra ones and the same test photos.
        again = self.apply()["dishes"]["oyster-omelette"]
        self.assertEqual({mapper.exclusion_key(r) for r in again["index"]}, {mapper.exclusion_key(r) for r in plan["index"]} | set(free[:2]))
        self.assertEqual(self.names(again["eval"]), self.names(plan["eval"]))

    def test_wrong_test_labels_are_corrected(self):
        plan = self.apply()["dishes"]["oyster-omelette"]
        wrong, other = (mapper.exclusion_key(record) for record in plan["eval"][:2])
        labels = self.root / "eval_labels.txt"
        labels.write_text(f"# 看過的照片\n{wrong} = three-cup-chicken  # 三杯雞\n{other}  # 招牌\n", encoding="utf-8")
        out = io.StringIO()
        options = dict(raw=self.raw, mapping=self.mapping, catalog=self.catalog, external=self.external, eval_dir=self.eval,
                       exclude=self.root / "no_exclude.txt", extra=self.root / "photo_extra.txt", labels=labels, out=out)

        def files():
            return sorted(path.relative_to(self.eval).as_posix() for path in self.eval.rglob("*.webp"))

        before = files()
        # Photos that were imported earlier: extra moves one test photo and deletes the other one.
        self.assertEqual(mapper.run_extra(**options), 0)
        self.assertIn("1 張改到正確的菜，1 張標籤錯誤不再使用", out.getvalue())
        after = files()
        self.assertEqual(len(after), len(before) - 1)
        self.assertEqual([name for name in after if name.startswith("three-cup-chicken/")],
                         [f"three-cup-chicken/tw-dataset-2024-{Path(wrong).stem}.webp"])
        written = json.loads((self.external / "imported.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(written["eval"]), after)
        self.assertEqual({key.removeprefix("eval/") for key in written["sources"] if key.startswith("eval/")}, set(after))
        mapper.run_extra(**options)
        self.assertEqual(files(), after)   # nothing left to correct
        # A new import gives the same test photos, and the index does not change.
        again = self.apply()["dishes"]
        self.assertEqual(files(), after)
        self.assertEqual(self.names(again["oyster-omelette"]["index"]), self.names(plan["index"]))

    def test_picked_photos_name_their_recipe(self):
        # UEC-Food256 photos are not in dataset_mapping.csv: the line in photo_extra.txt names the recipe.
        folder = self.raw / "uec-food256" / "three_cup_chicken"
        for i in range(3):
            write_photo(folder / f"{i}.jpg", 500 + i)
        test_photo = self.apply()["dishes"]["oyster-omelette"]["eval"][0]
        (folder / "9.jpg").write_bytes(Path(test_photo["path"]).read_bytes())
        lines = [f"dataset/uec-food256/three_cup_chicken/{i}.jpg = three-cup-chicken" for i in (0, 1, 9, 77)]
        (self.root / "photo_extra.txt").write_text("\n".join(lines), encoding="utf-8")
        out = io.StringIO()
        added = mapper.run_extra(raw=self.raw, mapping=self.mapping, catalog=self.catalog, external=self.external,
                                 web=self.web, exclude=self.root / "no_exclude.txt", hasher=block_hash, out=out,
                                 extra=self.root / "photo_extra.txt", eval_dir=self.eval, labels=self.root / "eval_labels.txt")
        self.assertEqual(added, 2)  # 9 is a copy of a test photo, 77 is not on disk
        self.assertIn("9.jpg：和現有的照片重複", out.getvalue())
        self.assertIn("1 張還沒下載", out.getvalue())
        recipe = next(r for r in json.loads(self.catalog.read_text(encoding="utf-8"))["recipes"] if r["id"] == "three-cup-chicken")
        images = [photo["image"] for photo in recipe["photos"] if photo.get("dataset") == "uec-food256"]
        self.assertEqual(images, [f"external/uec-food256/three-cup-chicken/three_cup_chicken-{i}.webp" for i in (0, 1)])
        # A new import adds the same photos and leaves the test photos as they were.
        again = self.apply()["dishes"]
        self.assertEqual(self.names(again["three-cup-chicken"]["index"]), ["0.jpg", "1.jpg"])
        self.assertIn(Path(test_photo["path"]).name, self.names(again["oyster-omelette"]["eval"]))

    def test_black_bars_are_cut(self):
        from PIL import Image
        photo = Image.new("RGB", (100, 100))
        photo.paste((200, 120, 40), (0, 20, 100, 80))
        self.assertEqual(mapper.cut_bars(photo).size, (100, 56))
        self.assertEqual(mapper.cut_bars(Image.new("RGB", (40, 30), "white")).size, (40, 30))
        self.assertEqual(mapper.cut_bars(Image.new("RGB", (40, 30))).size, (40, 30))

    def test_unconfirmed_rows_stop_the_import(self):
        rows = mapper.read_csv(self.mapping)
        rows[0]["role"] = ""
        mapper.write_csv(self.mapping, rows, mapper.COLUMNS)
        out = io.StringIO()
        self.assertIsNone(self.apply(out=out))
        self.assertIn("第 2 列", out.getvalue())
        self.assertFalse(self.external.exists())

    def test_duplicate_groups_follow_chains(self):
        groups = mapper.duplicate_groups([0b0, 0b111, 0b111111, 0xFFFF_0000_0000_0000], bits=3)
        self.assertEqual(groups[:3], [0, 0, 0])
        self.assertEqual(groups[3], 3)

    def test_split_counts(self):
        self.assertEqual(mapper.split_counts(40, 10, 5), (10, 5, False))
        self.assertEqual(mapper.split_counts(14, 10, 5), (5, 9, True))
        self.assertEqual(mapper.split_counts(6, 10, 5), (5, 1, True))
        self.assertEqual(mapper.split_counts(5, 10, 5), (5, 0, True))


if __name__ == "__main__":
    unittest.main()
