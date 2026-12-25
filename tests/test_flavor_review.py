# Tests for tools/flavor_review.py: the proposed recipe is calculated correctly and the list only names real dishes.

import json
import unittest

from catalog import DATA, load_catalog
from tools.flavor_review import PROPOSALS, kcal, per_serving, proposed, trace_seafood

NUTRIENTS = {"rice": {"per_100g": {"kcal": 100}}, "pork": {"per_100g": {"kcal": 400}},
             "shrimp": {"per_100g": {"kcal": 50}}, "water": {"per_100g": {"kcal": 0}}}


def recipe(**changes):
    result = {"title": "測試飯", "servings": 2, "tags": ["海鮮", "飯"], "ingredients": [
        {"name": "白飯", "grams": 400, "nutrient_id": "rice"},
        {"name": "蝦米", "grams": 10, "nutrient_id": "shrimp"},
        {"name": "水", "grams": 300, "nutrient_id": "water"}]}
    result.update(changes)
    return result


class FlavorReviewTest(unittest.TestCase):
    def test_proposal_removes_changes_and_adds_per_serving(self):
        dish = recipe()
        after = proposed(dish, {"remove": ["蝦米"], "set": {"白飯": [150, "rice"], "肉燥": [20, "pork"]}})
        self.assertEqual(after, [("白飯", 150, "rice"), ("水", 150, "water"), ("肉燥", 20, "pork")])
        self.assertAlmostEqual(kcal(per_serving(dish), NUTRIENTS), 202.5)
        self.assertAlmostEqual(kcal(after, NUTRIENTS), 230)

    def test_scale_applies_only_to_the_ingredients_that_stay(self):
        after = proposed(recipe(), {"remove": [], "scale": 0.5, "set": {"肉燥": [20, "pork"]}})
        self.assertEqual(after[0], ("白飯", 100, "rice"))
        self.assertEqual(after[-1], ("肉燥", 20, "pork"))

    def test_unknown_ingredient_to_remove_is_an_error(self):
        with self.assertRaises(ValueError):
            proposed(recipe(), {"remove": ["魷魚"], "set": {}})

    def test_trace_seafood_only_for_a_small_share(self):
        found, share = trace_seafood(recipe())
        self.assertEqual([name for name, _ in found], ["蝦米"])
        self.assertLess(share, 10)
        self.assertIsNone(trace_seafood(recipe(tags=["飯"])))
        self.assertIsNone(trace_seafood(recipe(ingredients=[{"name": "蝦仁", "grams": 100, "nutrient_id": "shrimp"}])))

    def test_proposals_name_real_dishes_and_nutrients(self):
        ids = {dish["id"] for dish in load_catalog()["recipes"]}
        nutrients = json.loads((DATA / "nutrients.json").read_text(encoding="utf-8"))
        for recipe_id, change in json.loads(PROPOSALS.read_text(encoding="utf-8")).items():
            self.assertIn(recipe_id, ids)
            self.assertTrue(change["problem"])
            for name, (grams, nutrient) in change["set"].items():
                self.assertGreater(grams, 0, name)
                self.assertIn(nutrient, nutrients, name)


if __name__ == "__main__":
    unittest.main()
