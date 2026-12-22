"""Data checks: ingredients, portions and nutrition of every dish must describe the same food."""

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
