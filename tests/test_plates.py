# Several foods in one photo (plates.py): cutting, naming, portions and the wiring in app.py. A fake segmenter and a fake
# encoder stand in for the models; the stored examples (data/plate_regions.npz) are the real ones.

import base64
import io
import json
import logging
import sys
import tempfile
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
from tools import plate_regions  # noqa: E402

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


    def test_outline_of_an_enlarged_part(self):
        # The left half of the lower half of the photo.
        self.assertEqual(plates.outline(box_mask(0, 0, .5, 1), frame=(.2, .5, .6, 1)), [[200, 500], [400, 500], [400, 1000], [200, 1000]])

    def test_tidy(self):
        mask = np.full((SIZE, SIZE), -6, dtype=np.float32)
        mask[50:150, 50:150] = 6
        mask[90:100, 90:100] = -6      # a small hole
        mask[200:204, 200:204] = 6     # a crumb
        region = plates.tidy(mask)
        self.assertTrue(region[95, 95])
        self.assertFalse(region[180:].any())
        self.assertAlmostEqual(region.sum() / 100 ** 2, 1, delta=.01)
        mask[20:180, 70:80] = -6       # open to the outside: two parts, both large
        self.assertFalse(plates.tidy(mask)[60:140, 74:77].any())
        self.assertFalse(plates.tidy(np.full((SIZE, SIZE), -6, dtype=np.float32)).any())

    def test_pieces_of_one_food(self):
        touching = np.stack([box_mask(0, 0, .3, .3), box_mask(.3, 0, .5, .3), box_mask(.7, .7, .9, .9), box_mask(.98, 0, 1, .02)])
        found = plates.pieces(touching)
        self.assertEqual(len(found), 2)   # joined, the separate one, and no crumb
        self.assertGreater(found[0].sum(), found[1].sum())
        # The yolk is part of the egg.
        self.assertEqual(plates.separate(np.stack([box_mask(.1, .1, .2, .2), box_mask(0, 0, .3, .3), box_mask(.5, .5, .8, .8)])), 2)


class WindowsTest(unittest.TestCase):
    def test_windows(self):
        windows = plates.Windows((800, 400), .5, .5)
        self.assertEqual((windows.columns, windows.rows, windows.side), (8, 4, 200))
        self.assertEqual(len(windows.middle), 32)
        self.assertEqual((windows.cells[0, 0], windows.cells[-1, -1]), (0, 31))
        pictures = windows.pictures(Image.new("RGB", (800, 400)), [0, 9])
        self.assertEqual([picture.size for picture in pictures], [(150, 150), (200, 200)])   # cut off at the corner
        free = windows.free(box_mask(0, 0, .5, 1)).reshape(4, 8)
        self.assertFalse(free[:, :4].any())
        self.assertTrue(free[:, 4:].all())
        near = windows.near([0], 1)
        self.assertTrue(near[0, 0] and near[0, 60])
        self.assertFalse(near[0, 70] or near[-1, 0])
        self.assertEqual(len(windows.points([0, 1, 9], np.ones((SIZE, SIZE), dtype=bool))), 3)
        self.assertEqual(windows.points([0], np.zeros((SIZE, SIZE), dtype=bool)), [])

    def test_food_frame(self):
        # The border is a part of the longer side of the food, here 200 pixels.
        border = plates.FRAME_BORDER * 200
        frame = plates.food_frame(box_mask(.25, .25, .5, .5), (800, 400))
        np.testing.assert_allclose(frame, [(200 - border) / 800, (100 - border) / 400, (400 + border) / 800, (200 + border) / 400])
        self.assertEqual(plates.food_frame(box_mask(0, 0, .3, .3), (800, 400))[:2], (0, 0))
        # Food all over the photo, or none: nothing to enlarge.
        self.assertEqual(plates.food_frame(box_mask(.1, .1, .9, .9), (800, 400)), (0, 0, 1, 1))
        self.assertEqual(plates.food_frame(box_mask(0, 0, 0, 0), (800, 400)), (0, 0, 1, 1))
        part = plates.enlarged(box_mask(.25, .25, .5, .5), (.25, 0, .75, .5))
        self.assertTrue(part[-10:, :120].all())
        self.assertFalse(part[:120].any() or part[:, 136:].any())

    def test_inner_points(self):
        points = plates.inner_points(box_mask(.2, .2, .8, .4) | box_mask(.2, .2, .4, .9))
        self.assertEqual(len(points), plates.HINTS)
        region = box_mask(.2, .2, .8, .4) | box_mask(.2, .2, .4, .9)
        for x, y in points:
            self.assertTrue(region[int(y * SIZE), int(x * SIZE)])
        self.assertGreater(max(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a in points for b in points), .2)
        self.assertEqual(len(plates.inner_points(box_mask(.5, .5, .51, .51))), 1)   # too small for a second one

    def test_missed_foods(self):
        windows = plates.Windows((800, 400), .5, .5)
        shares = np.zeros((32, 3), dtype=np.float32)
        shares[:, 2] = 1                     # background
        shares[[0, 1, 8]] = [.6, .1, .3]
        shares[9] = [.9, 0, .1]
        shares[31] = [0, .8, .2]
        shares[20] = [.3, .2, .5]            # not sure enough
        found = plates.missed_foods(windows, shares, np.zeros((SIZE, SIZE), dtype=bool))
        self.assertEqual([(food, sorted(members)) for food, members in found], [(0, [0, 1, 8, 9]), (1, [31])])
        self.assertEqual(found[0][1][0], 9)  # the surest window first
        # What a region covers is not missed.
        self.assertEqual([food for food, _ in plates.missed_foods(windows, shares, box_mask(0, 0, .5, 1))], [1])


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
    # Cuts out the coloured areas of a drawn photo. missed: colours it only finds when it is asked for them with points.
    def __init__(self, colours, missed=()):
        self.colours, self.missed, self.asked, self.redrawn = colours, missed, [], 0

    def look(self, image):
        return np.asarray(image.resize((SIZE, SIZE), Image.NEAREST)).astype(int)

    @staticmethod
    def of_colour(seen, colour):
        return np.where((seen == colour).all(axis=2), 6, -6).astype(np.float32)

    def masks(self, seen):
        found = [self.of_colour(seen, colour) for colour in self.colours if colour not in self.missed]
        found = [mask for mask in found if (mask > 0).any()] + [np.full((SIZE, SIZE), 6, dtype=np.float32)]
        return np.stack(found), np.linspace(.95, .8, len(found)).astype(np.float32)

    def mask_of(self, seen, points, first=None):
        if first is None:
            self.asked.append(points)
        else:
            self.redrawn += 1
        x, y = points[0]
        return self.of_colour(seen, tuple(seen[int(y * SIZE), int(x * SIZE)]))


class FakeEncoder:
    # Gives a picture the vectors of the stored example that belongs to its most common colour (white: the background).
    name = plates.MODEL
    dimension = 512

    def __init__(self, examples, regions):
        self.examples, self.regions = examples, regions

    def encode_images(self, images):
        rows = []
        for image in images:
            colours = sorted(image.convert("RGB").getcolors(image.width * image.height), reverse=True)
            grey = any(colour == (235, 235, 235) for _, colour in colours)
            colour = next((colour for _, colour in colours if colour in self.regions), None)
            rows.append((self.examples.grey if grey else self.examples.box)[self.regions[colour]])
        return np.stack(rows)


class PlateReaderTest(unittest.TestCase):
    WHITE, RED, BLUE, GREEN, YELLOW = (255, 255, 255), (200, 0, 0), (0, 0, 200), (0, 160, 0), (220, 200, 0)

    @classmethod
    def setUpClass(cls):
        cls.examples = plates.Examples([side["id"] for side in SIDE_DISHES["sides"]])

    def example(self, food, number=0):
        position = len(self.examples.foods) if food == plates.BACKGROUND else self.examples.foods.index(food)
        return int(np.nonzero(self.examples.label == position)[0][number])

    def reader(self, foods, missed=()):
        # foods: {colour: side id}
        encoder = FakeEncoder(self.examples, {colour: self.example(food) for colour, food in {self.WHITE: plates.BACKGROUND, **foods}.items()})
        index = SimpleNamespace(encoder=SimpleNamespace(parts=[encoder]), model="chinese-clip-mix")
        return plates.PlateReader(index, SIDE_DISHES, FakeSegmenter(list(foods), missed), self.examples)

    def photo(self, *areas, size=(640, 480)):
        # areas: (colour, left, top, right, bottom) in parts of the photo.
        image = Image.new("RGB", size, self.WHITE)
        for colour, left, top, right, bottom in areas:
            ImageDraw.Draw(image).rectangle((left * size[0], top * size[1], right * size[0] - 1, bottom * size[1] - 1), fill=colour)
        return image

    def near(self, points, left, top, right, bottom, delta=12):
        for values, low, high in ((points[:, 0], left, right), (points[:, 1], top, bottom)):
            self.assertAlmostEqual(values.min(), low, delta=delta)
            self.assertAlmostEqual(values.max(), high, delta=delta)

    RICE_AREA, CHOP_AREA, EGG_AREA = (0, 0, .4, 1), (.4, 0, 1, .5), (.4, .5, 1, 1)

    def test_read(self):
        reader = self.reader({self.YELLOW: "side-rice", self.RED: "side-pork-chop", self.BLUE: "side-braised-egg"})
        found = reader.read(self.photo((self.YELLOW, *self.RICE_AREA), (self.RED, *self.CHOP_AREA), (self.BLUE, *self.EGG_AREA)))
        items = {item["id"]: item for item in found["items"]}
        self.assertEqual(found["regions"], 3)
        self.assertEqual(set(items), {"side-rice", "side-pork-chop", "side-braised-egg"})
        self.assertEqual((items["side-braised-egg"]["count"], len(items["side-braised-egg"]["outlines"])), (1.0, 1))
        self.near(np.array(items["side-rice"]["outlines"][0]), 0, 0, 400, 1000)
        self.near(np.array(items["side-pork-chop"]["outlines"][0]), 400, 0, 1000, 500)
        for item in items.values():
            self.assertNotIn(item["id"], item["others"])
            self.assertLessEqual(set(item["others"]), set(SIDES))
            self.assertTrue(item["sure"])
        json.dumps(found)   # goes to the page as it is

    def test_small_bento_is_enlarged(self):
        # A bento in one corner of a table: the outlines still belong to the whole photo.
        reader = self.reader({self.YELLOW: "side-rice", self.RED: "side-pork-chop"})
        looked = mock.Mock(side_effect=reader.segmenter.look)
        reader.segmenter.look = looked
        found = reader.read(self.photo((self.YELLOW, .1, .1, .3, .5), (self.RED, .3, .1, .5, .5), size=(1000, 800)))
        self.assertEqual([call[0][0].width < 700 for call in looked.call_args_list], [False, True])
        self.assertEqual(reader.segmenter.redrawn, 2)
        items = {item["id"]: item for item in found["items"]}
        self.near(np.array(items["side-rice"]["outlines"][0]), 100, 100, 300, 500, 25)
        self.near(np.array(items["side-pork-chop"]["outlines"][0]), 300, 100, 500, 500, 25)

    def test_missed_food_is_cut_out_with_several_points(self):
        foods = {self.YELLOW: "side-rice", self.GREEN: "side-greens"}
        photo = self.photo((self.YELLOW, 0, 0, .4, 1), (self.GREEN, .6, 0, 1, 1))
        reader = self.reader(foods, missed=[self.GREEN])
        items = {item["id"]: item for item in reader.read(photo)["items"]}
        self.assertEqual(set(items), {"side-rice", "side-greens"})
        self.near(np.array(items["side-greens"]["outlines"][0]), 600, 0, 1000, 1000)
        self.assertEqual(len(reader.segmenter.asked), 1)
        self.assertGreater(len(reader.segmenter.asked[0]), 1)
        # Nothing is asked when every food has a region, and only the windows between them are looked at.
        reader = self.reader(foods)
        encoder = reader.index.encoder.parts[0]
        encoder.encode_images = mock.Mock(side_effect=encoder.encode_images)
        self.assertEqual({item["id"] for item in reader.read(photo)["items"]}, {"side-rice", "side-greens"})
        self.assertEqual(reader.segmenter.asked, [])
        windows = plates.Windows(photo.size, plates.WINDOW, plates.WINDOW_STEP)
        self.assertLess(len(encoder.encode_images.call_args[0][0]), len(windows.middle) / 2)

    def test_one_food_alone_is_not_enlarged(self):
        # Nobody knows where the rest of the meal is: a missed food far away is still found.
        reader = self.reader({self.BLUE: "side-braised-egg", self.GREEN: "side-greens"}, missed=[self.GREEN])
        photo = self.photo((self.BLUE, .05, .05, .2, .25), (self.GREEN, .5, .5, 1, 1))
        self.assertEqual({item["id"] for item in reader.read(photo)["items"] if not item.get("hidden")}, {"side-braised-egg", "side-greens"})

    def test_worse_outline_is_not_used(self):
        reader = self.reader({self.YELLOW: "side-rice", self.RED: "side-pork-chop"})
        reader.segmenter.mask_of = lambda seen, points, first=None: np.full((SIZE, SIZE), 6, dtype=np.float32)   # the whole picture
        items = {item["id"]: item for item in reader.read(self.photo((self.YELLOW, *self.RICE_AREA), (self.RED, *self.CHOP_AREA)))["items"]}
        self.near(np.array(items["side-pork-chop"]["outlines"][0]), 400, 0, 1000, 500)

    def test_rice_below_the_food_is_added(self):
        photo = self.photo((self.RED, 0, 0, 1, .4), (self.BLUE, 0, .6, 1, 1))
        found = self.reader({self.RED: "side-pork-chop", self.BLUE: "side-braised-egg"}).read(photo)
        self.assertEqual([(item["id"], bool(item.get("hidden"))) for item in found["items"]][-1], (plates.RICE, True))
        found = self.reader({self.RED: "side-pork-chop"}).read(self.photo((self.RED, 0, 0, .4, .4), (self.RED, .6, .6, 1, 1)))
        self.assertEqual([item["id"] for item in found["items"]], ["side-pork-chop"])

    def test_nothing_to_cut(self):
        found = self.reader({}).read(self.photo())
        self.assertEqual(found, {"items": [], "regions": 0})
        found = self.reader({self.RED: plates.BACKGROUND}).read(self.photo((self.RED, .2, .2, .7, .7)))
        self.assertEqual(found, {"items": [], "regions": 1})

    def test_portion_follows_the_area(self):
        # Rice on a tenth of the food: a small portion. Eggs are counted, never made larger.
        photo = self.photo((self.YELLOW, 0, 0, .2, .4), (self.RED, .2, 0, 1, .6), (self.BLUE, 0, .6, 1, 1))
        items = {item["id"]: item for item in self.reader({self.YELLOW: "side-rice", self.RED: "side-pork-chop", self.BLUE: "side-braised-egg"}).read(photo)["items"]}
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


class ResultsTest(unittest.TestCase):
    # tools/plate_regions.py --results
    def test_goes_on_where_it_stopped(self):
        examples = plates.Examples([side["id"] for side in SIDE_DISHES["sides"]])
        names = [photo["id"] for photo in examples.photos]
        reader = mock.Mock(examples=examples, sides=SIDE_DISHES["sides"])
        reader.read.return_value = {"items": [{"id": "side-rice"}, {"id": "side-greens"}], "regions": 2}
        with tempfile.TemporaryDirectory() as folder:
            for name in names:
                Image.new("RGB", (8, 8)).save(Path(folder) / f"{name}.jpg")
            path = Path(folder) / "results.json"
            mark = plates.settings_mark(SIDE_DISHES["sides"])
            plate_regions.save_results(path, {names[0]: ["side-rice"], "gone": []}, mark)
            found = plate_regions.read_photos(folder, reader, path, io.StringIO())
            self.assertEqual(reader.read.call_count, len(names) - 1)
            self.assertEqual((found[names[0]], found[names[1]]), (["side-rice"], ["side-rice", "side-greens"]))
            stored = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual((set(stored["photos"]), stored["settings"]), (set(names), mark))
            # The photos of the same photographer are no examples.
            skip = reader.read.call_args[1]["skip"]
            self.assertTrue(skip[examples.photo == len(names) - 1].all())
            # Results of other settings are not used.
            plate_regions.save_results(path, {names[0]: []}, "old")
            reader.read.reset_mock()
            self.assertEqual(plate_regions.read_photos(folder, reader, path, io.StringIO())[names[0]], ["side-rice", "side-greens"])

    def test_mark_changes_with_the_settings(self):
        mark = plates.settings_mark(SIDE_DISHES["sides"])
        self.assertEqual(mark, plates.settings_mark(SIDE_DISHES["sides"]))
        with mock.patch.object(plates, "WINDOW", .3):
            self.assertNotEqual(mark, plates.settings_mark(SIDE_DISHES["sides"]))
        self.assertNotEqual(mark, plates.settings_mark(SIDE_DISHES["sides"][1:]))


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
