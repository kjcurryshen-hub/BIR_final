import json
import unittest
from urllib.parse import urlsplit

from catalog import DATA, load_stories


class StoryTests(unittest.TestCase):
    def test_every_story_belongs_to_a_dish_and_names_its_source(self):
        catalog = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
        ids = {recipe["id"] for recipe in catalog["recipes"]}
        stories = load_stories()
        self.assertGreater(len(stories), 150)
        for recipe_id, story in stories.items():
            with self.subTest(recipe=recipe_id):
                self.assertIn(recipe_id, ids)
                self.assertTrue(20 <= len(story["text"]) <= 200)
                self.assertTrue(story["source"])
                self.assertEqual("https", urlsplit(story["url"]).scheme)

    def test_a_missing_story_file_gives_no_stories(self):
        self.assertEqual({}, load_stories(DATA / "no-such-stories.json"))


if __name__ == "__main__":
    unittest.main()
