"""Data checks: ingredients, portions and nutrition of every dish must describe the same food."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from catalog import load_catalog  # noqa: E402

RECIPES = {recipe["id"]: recipe for recipe in load_catalog()["recipes"]}


class DataTests(unittest.TestCase):
    def test_cotton_candy_is_spun_sugar(self):
        recipe = RECIPES["cotton-candy"]
        self.assertEqual([item["name"] for item in recipe["ingredients"]], ["砂糖"])
        self.assertNotIn("nutrition_reference", recipe)
        self.assertAlmostEqual(recipe["nutrition"]["kcal"], 116, delta=2)

    def test_finished_dish_sample_is_close_to_ingredient_sum(self):
        # A large gap means the servings, a weight or the source recipe is wrong.
        for recipe in RECIPES.values():
            if recipe.get("nutrition_reference"):
                ratio = recipe["nutrition_ingredients"]["kcal"] / recipe["nutrition"]["kcal"]
                with self.subTest(recipe=recipe["title"]):
                    self.assertTrue(0.4 <= ratio <= 1.7, f"食材加總／成品樣本 = {ratio:.2f}")

    def test_bubble_tea_adds_the_pearls_to_the_tea_sample(self):
        recipe = RECIPES["bubble-tea"]
        self.assertEqual([part["nutrient_id"] for part in recipe["nutrition_reference"]["items"]], ["O0702201", "R4100201"])
        self.assertEqual(recipe["nutrition"]["kcal"], 744)

    def test_sweet_dishes_count_the_syrup(self):
        # A shop bowl or cup: grams of sugar per serving, and a sensible range of kcal.
        expected = {"mango-shaved-ice": (25, 400, 520), "shaved-ice": (25, 300, 420), "douhua": (25, 300, 400),
                    "aiyu-jelly": (35, 120, 160), "green-bean-soup": (35, 220, 280), "red-bean-soup": (35, 280, 350),
                    "burning-grass-jelly": (45, 380, 490), "taro-balls": (25, 380, 470), "milk-tea": (48, 320, 400),
                    "fruit-tea": (53, 230, 290)}
        for recipe_id, (sugar, low, high) in expected.items():
            recipe = RECIPES[recipe_id]
            with self.subTest(recipe=recipe["title"]):
                total = sum(item["grams"] for item in recipe["ingredients"] if item["nutrient_id"] in ("N0100201", "N0100401"))
                self.assertAlmostEqual(total / recipe["servings"], sugar, delta=1)
                self.assertTrue(low <= recipe["nutrition"]["kcal"] <= high, recipe["nutrition"]["kcal"])

    def test_added_oil_matches_its_note(self):
        noted = [recipe for recipe in RECIPES.values() if any("原食譜沒有寫油量" in note for note in recipe["adjustments"])]
        self.assertEqual(len(noted), 32)
        for recipe in noted:
            with self.subTest(recipe=recipe["title"]):
                oil = [item for item in recipe["ingredients"] if item["nutrient_id"] == "M1800101"]
                self.assertEqual(len(oil), 1)
                self.assertIn(f"（共 {oil[0]['grams']:g} g）", recipe["adjustments"][-1])

    def test_fried_shallots_use_the_fried_sample(self):
        for recipe in RECIPES.values():
            for item in recipe["ingredients"]:
                if item["name"] in ("油蔥酥", "紅蔥酥", "蔥油酥", "油蔥"):
                    self.assertEqual(item["nutrient_id"], "P0200601", recipe["title"])

    def test_main_ingredients_are_in_the_ingredient_list(self):
        for recipe in RECIPES.values():
            names = {item["name"] for item in recipe["ingredients"]}
            self.assertLessEqual(set(recipe["main_ingredients"]), names, recipe["title"])

    def test_changed_ingredients_say_so(self):
        # Recipes adjusted to the plain Taiwanese version: the note is there and the taken out food is gone from the steps.
        changed = [recipe for recipe in RECIPES.values() if recipe["adjustments"] and recipe["adjustments"][0].startswith("配料依台灣原味調整")]
        self.assertEqual(len(changed), 80)
        for recipe in changed:
            note = recipe["adjustments"][0]
            if "拿掉" not in note or recipe["id"] == "four-herb-soup":
                continue
            names = [name for item in recipe["ingredients"] for name in (item["name"], *item.get("aliases", []))]
            for food in re.split("[：；。]", note.split("拿掉", 1)[1])[0].split("、"):
                food = re.sub("（.*", "", food)
                if any(food in name for name in names) or food in ("蔥", "鹽"):
                    continue
                with self.subTest(recipe=recipe["title"], food=food):
                    self.assertNotIn(food, "".join(recipe["steps"]) + recipe["description"])

    def test_corrected_times(self):
        # The minutes follow the steps of the source recipe, so 「30 分鐘內」 does not list dishes that need hours.
        self.assertEqual({key: RECIPES[key]["minutes"] for key in ("douhua", "grass-jelly", "winter-melon-tea")},
                         {"douhua": 190, "grass-jelly": 80, "winter-melon-tea": 80})
        self.assertIn("小火熬約 1 小時", "".join(RECIPES["winter-melon-tea"]["steps"]))

    def test_every_recipe_is_complete(self):
        for recipe in RECIPES.values():
            with self.subTest(recipe=recipe["title"]):
                self.assertGreaterEqual(len(recipe["steps"]), 3)
                self.assertGreater(recipe["servings"], 0)
                self.assertTrue(recipe["source"]["url"].startswith("https://"))
                self.assertTrue(all(item["grams"] > 0 for item in recipe["ingredients"]))
                self.assertLessEqual(recipe["nutrition"]["kcal"], 1100)


if __name__ == "__main__":
    unittest.main()
