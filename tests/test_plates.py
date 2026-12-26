# Several foods in one photo (plates.py): cutting, naming, portions and the wiring in app.py. A fake segmenter and a fake
# encoder stand in for the models; the stored examples (data/plate_regions.npz) are the real ones.

import base64
import io
import json
import logging
import sys
import unittest
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import app  # noqa: E402
import catalog  # noqa: E402
import evaluate  # noqa: E402
import plates  # noqa: E402

RECIPES = catalog.load_catalog()["recipes"]
SIDE_DISHES = catalog.load_side_dishes(RECIPES)
SIDES = {side["id"]: side for side in SIDE_DISHES["sides"]}
SIZE = plates.MASK


def box_mask(left, top, right, bottom, size=SIZE):
    # A rectangle given in parts of the photo (0 to 1).
    mask = np.zeros((size, size), dtype=bool)
    mask[round(top * size):round(bottom * size), round(left * size):round(right * size)] = True
    return mask


class CuttingTest(unittest.TestCase):
    def test_distinct_masks(self):
        half, nearly, other = box_mask(0, 0, .5, 1), box_mask(0, 0, .52, 1), box_mask(.6, 0, .9, .5)
        masks = np.stack([nearly, half, other, box_mask(0, 0, 1, 1), box_mask(0, 0, .02, .02)])
        quality = np.array([.8, .9, .7, .99, .95], dtype=np.float32)
        # The better of two equal regions, without the whole photo and without crumbs; best first.
        self.assertEqual(plates.distinct_masks(masks, quality), [1, 2])
        self.assertEqual(plates.distinct_masks(masks[:0], quality[:0]), [])

    def test_cut_out(self):
        image = Image.new("RGB", (400, 200), "red")
        ImageDraw.Draw(image).rectangle((100, 50, 199, 149), fill="blue")
        box, grey = plates.cut_out(image, box_mask(.25, .25, .5, .75))
        self.assertEqual(box.size, grey.size)
        self.assertEqual(box.size, (116, 116))   # the region and 8 % of its longer side around it
        middle = (box.width // 2, box.height // 2)
        self.assertEqual((box.getpixel((0, 0)), box.getpixel(middle)), ((255, 0, 0), (0, 0, 255)))
        self.assertEqual((grey.getpixel((0, 0)), grey.getpixel(middle)), ((235, 235, 235), (0, 0, 255)))

    def test_outline(self):
        points = plates.outline(box_mask(.25, .5, .75, 1))
        self.assertEqual({tuple(point) for point in points}, {(250, 500), (750, 500), (750, 1000), (250, 1000)})
        self.assertEqual(plates.outline(np.zeros((SIZE, SIZE), dtype=bool)), [])
        # Only the largest part; a ring is drawn by its outer edge.
        ring = box_mask(.1, .1, .6, .6) & ~box_mask(.2, .2, .5, .5) | box_mask(.8, .8, .9, .9)
        self.assertEqual({tuple(point) for point in plates.outline(ring)}, {(102, 102), (602, 102), (602, 602), (102, 602)})

    def test_outline_of_a_round_food_is_short_and_close(self):
        rows, columns = np.mgrid[:SIZE, :SIZE]
        circle = (rows - 128) ** 2 + (columns - 128) ** 2 <= 60 ** 2
        points = plates.outline(circle)
        self.assertLess(len(points), 30)
        drawn = Image.new("1", (SIZE, SIZE))
        ImageDraw.Draw(drawn).polygon([(x * SIZE / 1000, y * SIZE / 1000) for x, y in points], fill=1)
        drawn = np.array(drawn)
        self.assertGreater((drawn & circle).sum() / (drawn | circle).sum(), .95)

    def test_touching_corners_do_not_trap_the_outline(self):
        mask = np.zeros((8, 8), dtype=bool)
        mask[1:4, 1:4] = mask[4:7, 4:7] = True
        mask[3, 4] = True
        self.assertTrue(all(0 <= value <= 1000 for point in plates.outline(mask, .1) for value in point))
        noise = np.random.default_rng(3).random((40, 40)) > .45
        self.assertGreater(len(plates.outline(noise, .1)), 3)


class ChoosingTest(unittest.TestCase):
    def test_surest_regions_first_without_covering_each_other(self):
        masks = np.stack([box_mask(0, 0, .4, .4), box_mask(0, 0, .5, .5), box_mask(.6, 0, .9, .4), box_mask(.6, .6, .9, .9), box_mask(0, 0, 1, .7)])
        shares = np.array([[.9, .1, 0, 0], [.6, .3, 0, .1], [.7, .2, .1, 0], [.3, .3, 0, .4], [0, 0, 1, 0]])
        chosen = plates.choose_regions(masks, np.ones(5), shares)
        # Region 1 is covered by region 0, region 3 is not sure enough and region 4 is too large for one food.
        self.assertEqual(chosen, {0: [0, 2]})

    def test_examples_and_names_together(self):
        names = np.array([[.40, .41, .30]])
        none = np.full((1, 3), np.nan)
        self.assertEqual(plates.region_shares(names, none).argmax(), 1)
        examples = np.array([[.9, .2, .1]])
        shares = plates.region_shares(names, examples)
        self.assertEqual(shares.argmax(), 0)
        self.assertAlmostEqual(shares.sum(), 1)

    def test_portions(self):
        self.assertEqual([plates.portion_of(share, .2) for share in (.05, .2, .5)], ["small", "medium", "large"])
        self.assertEqual(plates.portion_of(.2, 0), "medium")
        self.assertEqual([plates.egg_count(number) for number in (1, 2, 3, 4)], [1, 1, 2, 2])


class SideDishesTest(unittest.TestCase):
    def test_every_food_has_what_the_chat_needs(self):
        raw = json.loads((catalog.DATA / "side_dishes.json").read_text(encoding="utf-8"))
        self.assertEqual(len(SIDES), len(raw["sides"]))
        ids = {recipe["id"] for recipe in RECIPES}
        names = Counter(name for side in SIDES.values() for name in [side["title"], *side["aliases"]])
        self.assertEqual([name for name, number in names.items() if number > 1], [])
        for side in SIDES.values():
            with self.subTest(side=side["id"]):
                self.assertTrue(side["id"].startswith("side-") and side["id"] not in ids)
                self.assertIn(side["group"], ("主食", "主菜", "配菜", "青菜", "湯"))
                self.assertTrue(side["names"] and 0 < side["cover"] <= .3)
                self.assertTrue(side["recipe_id"] is None or side["recipe_id"] in ids)
                nutrition = side["nutrition"]
                self.assertGreater(nutrition["kcal"], 0)
                self.assertLess(nutrition["kcal"], 600)
                # The energy of protein, fat and carbohydrates adds up to about the kcal (fibre and organic acids differ).
                energy = 4 * nutrition["protein"] + 9 * nutrition["fat"] + 4 * nutrition["carbs"]
                self.assertLess(abs(energy - nutrition["kcal"]), max(12, .2 * nutrition["kcal"]))

    def test_shares_of_a_recipe(self):
        # 120 g of the 炸排骨 recipe: the nutrition of the recipe by weight.
        recipe = next(recipe for recipe in RECIPES if recipe["id"] == "fried-pork-chop")
        side = SIDES["side-pork-chop"]
        want = recipe["nutrition"]["kcal"] * side["grams"] / catalog.recipe_grams(recipe)
        self.assertAlmostEqual(side["nutrition"]["kcal"], want, delta=1)

    def test_foods_are_not_search_results(self):
        self.assertFalse(set(SIDES) & {recipe["id"] for recipe in catalog.load_catalog()["recipes"]})
        page = catalog.render_page(catalog.load_catalog(), "clip")
        self.assertNotIn("side-rice", page)
        self.assertIn("side-rice", catalog.render_chat_page(catalog.load_catalog(), "clip"))


class ExamplesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.examples = plates.Examples([side["id"] for side in SIDE_DISHES["sides"]])

    def test_regions_and_photos_match(self):
        examples = self.examples
        counted = np.bincount(examples.photo, minlength=len(examples.photos))
        self.assertEqual(counted.tolist(), [len(photo["regions"]) for photo in examples.photos])
        self.assertEqual(len(examples.whole), len(examples.photos))
        for rows in (examples.grey, examples.masks, examples.quality, examples.label):
            self.assertEqual(len(rows), len(examples.box))
        known = {*SIDES, plates.BACKGROUND, "-"}
        for photo in examples.photos:
            with self.subTest(photo=photo["title"]):
                self.assertLessEqual(set(photo["regions"]), known)
                self.assertLessEqual({name for food in photo["foods"] for name in food["names"]}, set(SIDES))
                self.assertTrue(photo["foods"])
                self.assertIn(photo["set"], evaluate.PLATE_SETS)

    def test_photos_have_free_licences_and_credits(self):
        for photo in self.examples.photos:
            with self.subTest(photo=photo["title"]):
                self.assertRegex(photo["license"], r"^(CC0|CC BY(-SA)? [234]\.0|Public domain)$")
                self.assertTrue(photo["author"] and "<" not in photo["author"])
                self.assertTrue(photo["page"].startswith("https://commons.wikimedia.org/wiki/File:"))

    def test_all_names_are_stored(self):
        # A new or changed name needs py tools/plate_regions.py, else the first bento photo encodes it again.
        names = [name for side in SIDES.values() for name in side["names"]] + SIDE_DISHES["background"]
        self.assertLessEqual({*plates.prompts(names), *plates.BENTO_TEXTS}, set(self.examples.texts))

    def test_closest_examples(self):
        examples = self.examples
        rice = int(np.nonzero(examples.label == examples.foods.index("side-rice"))[0][0])
        row = examples.closest(examples.box[[rice]], examples.grey[[rice]])
        self.assertEqual(np.nanargmax(row), examples.foods.index("side-rice"))
        self.assertAlmostEqual(float(np.nanmax(row)), 1, places=3)
        # Without the regions of the same photo the same region is no longer its own example.
        skip = (examples.photo == examples.photo[rice])[None]
        self.assertLess(float(np.nanmax(examples.closest(examples.box[[rice]], examples.grey[[rice]], skip))), .999)


class FakeSegmenter:
    def __init__(self, masks):
        self.found = masks

    def masks(self, image):
        return np.stack(self.found), np.linspace(.95, .8, len(self.found)).astype(np.float32)


class FakeEncoder:
    # Gives every region the vectors of a stored example: the reader asks for all boxes, then for all grey pictures.
    name = plates.MODEL
    dimension = 512

    def __init__(self, examples, regions):
        self.answers = [examples.box[regions], examples.grey[regions]]

    def encode_images(self, images):
        return self.answers.pop(0)[:len(images)]


class PlateReaderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.examples = plates.Examples([side["id"] for side in SIDE_DISHES["sides"]])

    def example(self, food, number=0):
        position = len(self.examples.foods) if food == plates.BACKGROUND else self.examples.foods.index(food)
        return int(np.nonzero(self.examples.label == position)[0][number])

    def reader(self, foods, masks):
        encoder = FakeEncoder(self.examples, [self.example(*food) if isinstance(food, tuple) else self.example(food) for food in foods])
        index = SimpleNamespace(encoder=SimpleNamespace(parts=[encoder]), model="chinese-clip-mix")
        return plates.PlateReader(index, SIDE_DISHES, FakeSegmenter(masks), self.examples)

    MASKS = [box_mask(0, 0, .5, .8), box_mask(.55, 0, .95, .45), box_mask(.55, .5, .7, .65), box_mask(.8, .5, .95, .65), box_mask(.55, .7, .95, .95)]

    def test_read(self):
        foods = ["side-rice", "side-pork-chop", "side-braised-egg", ("side-braised-egg", 1), plates.BACKGROUND]
        found = self.reader(foods, self.MASKS).read(Image.new("RGB", (640, 480), "white"))
        items = {item["id"]: item for item in found["items"]}
        self.assertEqual(found["regions"], 5)
        self.assertEqual(set(items), {"side-rice", "side-pork-chop", "side-braised-egg"})
        self.assertEqual((items["side-braised-egg"]["count"], len(items["side-braised-egg"]["outlines"])), (1.0, 2))
        self.assertEqual(items["side-rice"]["outlines"], [[[0, 0], [500, 0], [500, 801], [0, 801]]])
        for item in items.values():
            self.assertNotIn(item["id"], item["others"])
            self.assertLessEqual(set(item["others"]), set(SIDES))
            self.assertTrue(item["sure"])
        json.dumps(found)   # goes to the page as it is

    def test_rice_below_the_food_is_added(self):
        found = self.reader(["side-pork-chop", "side-braised-egg"], self.MASKS[1:3]).read(Image.new("RGB", (640, 480)))
        self.assertEqual([(item["id"], bool(item.get("hidden"))) for item in found["items"]][-1], (plates.RICE, True))
        found = self.reader(["side-pork-chop"], self.MASKS[1:2]).read(Image.new("RGB", (640, 480)))
        self.assertEqual([item["id"] for item in found["items"]], ["side-pork-chop"])

    def test_nothing_to_cut(self):
        found = self.reader([], [box_mask(0, 0, 1, 1)]).read(Image.new("RGB", (640, 480)))
        self.assertEqual(found, {"items": [], "regions": 0})
        found = self.reader([plates.BACKGROUND], self.MASKS[:1]).read(Image.new("RGB", (640, 480)))
        self.assertEqual(found["items"], [])

    def test_portion_follows_the_area(self):
        # Rice on a tenth of the food: a small portion. Eggs are counted, never made larger.
        masks = [box_mask(0, 0, .15, .2), box_mask(.2, 0, .8, .55), box_mask(0, .6, .7, .95)]
        items = {item["id"]: item for item in self.reader(["side-rice", "side-pork-chop", "side-braised-egg"], masks).read(Image.new("RGB", (640, 480)))["items"]}
        self.assertEqual((items["side-rice"]["portion"], items["side-braised-egg"]["portion"]), ("small", "medium"))

    def several_reader(self, model="chinese-clip-mix"):
        rng = np.random.default_rng(0)
        extra = rng.normal(size=(3, 1280)).astype(np.float32)
        index = SimpleNamespace(model=model, photo_vectors=extra, dish_prompt_vectors=extra)
        return plates.PlateReader(index, SIDE_DISHES, examples=self.examples), extra

    def test_several_foods_or_one_dish(self):
        reader, dishes = self.several_reader()
        bento = np.concatenate([self.examples.whole[0], np.zeros(768, dtype=np.float32)])
        self.assertTrue(reader.several({"vectors": np.stack([bento, dishes[0]])}))
        self.assertFalse(reader.several({"vectors": np.stack([dishes[0], bento])}))
        self.assertFalse(reader.several({}))
        self.assertFalse(self.several_reader("openai-clip")[0].several({"vectors": bento[None]}))

    def test_evaluation(self):
        reader = plates.PlateReader(None, SIDE_DISHES, examples=self.examples)
        numbers, lines = evaluate.run_plates(reader)
        self.assertEqual(sum(row["photos"] for row in numbers.values()), len(self.examples.photos))
        self.assertEqual(len(lines), numbers["test"]["photos"])
        for row in numbers.values():
            # Clearly better than the names alone (0.45); a change of the rules or the data that breaks it shows up here.
            self.assertGreater(row["regions_right"] / row["regions"], .55)
            self.assertLess(row["background_wrong"] / row["background"], .1)
            self.assertGreater(row["right"] / row["listed"], .65)
            self.assertLess(row["kcal_error"], .25)
        text = "\n".join(evaluate.plate_section(numbers, lines, None, {}))
        self.assertIn("只拿來測試", text)


class AppTest(unittest.TestCase):
    ONE_DISH = {"results": [{"id": "chicken-leg-rice", "score": 0.8, "photo": None}], "unknown": None, "uncertain": False, "threshold": 0.7}

    def ask(self, message, plate_reader):
        picture = io.BytesIO()
        Image.new("RGB", (8, 8)).save(picture, "PNG")
        photo = "data:image/png;base64," + base64.b64encode(picture.getvalue()).decode()
        index = mock.Mock()
        index.recognize.return_value = self.ONE_DISH
        return app.chat_answer(index, RECIPES, message, photo, {}, SIDE_DISHES["sides"], plate_reader)

    def test_only_photos_with_several_foods_are_cut(self):
        plate = {"items": [{"id": "side-rice", "portion": "medium", "count": 1.0, "outlines": [], "others": [], "sure": False, "hidden": True},
                           {"id": "side-pork-chop", "portion": "medium", "count": 1.0, "outlines": [], "others": [], "sure": True}], "regions": 3}
        reader = mock.Mock()
        reader.read.return_value = plate
        for several in (False, True):
            reader.several.return_value = several
            answer = self.ask("這是什麼？", reader)
            self.assertEqual(answer["cards"][0]["type"], "plate" if several else "dish")
        self.assertEqual(reader.read.call_count, 1)
        self.assertIn("沒看到飯", answer["reply"])
        self.assertIn("認出 1 樣", answer["reply"])
        # 「這是便當」 cuts it without looking first.
        reader.several.reset_mock()
        self.assertEqual(self.ask("這是便當，分開算每樣菜", reader)["cards"][0]["type"], "plate")
        reader.several.assert_not_called()

    def test_model_is_loaded_in_the_background(self):
        reader = mock.Mock()
        app.load_plates(reader)
        reader.load.assert_called_once_with()
        reader.load.side_effect = OSError("offline")
        with self.assertLogs(level="WARNING") as logs:   # the site keeps running
            app.load_plates(reader)
        self.assertIn("offline", logs.output[0])

    def test_photo_that_cannot_be_cut_is_one_dish(self):
        reader = mock.Mock()
        reader.read.return_value = {"items": [], "regions": 0}
        answer = self.ask("這是便當，分開算每樣菜", reader)
        self.assertIn("切不出分開的菜", answer["reply"])
        self.assertEqual(answer["cards"][0]["id"], "chicken-leg-rice")
        logging.disable(logging.CRITICAL)
        try:
            reader.read.side_effect = OSError("offline")
            answer = self.ask("這是便當，分開算每樣菜", reader)
        finally:
            logging.disable(logging.NOTSET)
        self.assertIn("沒有載入成功", answer["reply"])
        self.assertEqual(answer["cards"][0]["id"], "chicken-leg-rice")


if __name__ == "__main__":
    unittest.main()
