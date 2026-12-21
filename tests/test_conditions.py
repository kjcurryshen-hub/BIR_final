"""Condition parsing and filtering. The JS mirror is checked against the same fixture when Node is installed."""

import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from catalog import load_catalog  # noqa: E402
from conditions import (  # noqa: E402
    apply_conditions, clean_query, condition_labels, pantry_coverage, parse_conditions, parse_number,
)

CASES = json.loads((ROOT / "data" / "condition_cases.json").read_text(encoding="utf-8"))
RECIPES = load_catalog()["recipes"]


def kept_ids(query):
    found = parse_conditions(query)
    results = [{"id": recipe["id"], "score": 1.0} for recipe in RECIPES]
    return sorted(result["id"] for result in apply_conditions(results, RECIPES, found))


class ConditionTests(unittest.TestCase):
    def test_numbers(self):
        self.assertEqual([parse_number(t) for t in ("30", "十", "十五", "三十", "二十五", "兩")], [30, 10, 15, 30, 25, 2])

    def test_fixture_labels_and_filters(self):
        for case in CASES:
            with self.subTest(query=case["query"]):
                self.assertEqual(condition_labels(parse_conditions(case["query"])), case["labels"])
                kept = set(kept_ids(case["query"]))
                self.assertLessEqual(set(case["includes"]), kept)
                self.assertFalse(set(case["excludes"]) & kept)

    def test_clean_query_keeps_food_words(self):
        query = "希望找一道有雞肉、蔬菜，且熱量不要太高的料理"
        cleaned = clean_query(query, parse_conditions(query))
        self.assertIn("雞肉", cleaned)
        self.assertNotIn("熱量", cleaned)
        pantry = "冰箱有雞蛋、小白菜"
        self.assertIn("小白菜", clean_query(pantry, parse_conditions(pantry)))

    def test_pantry_ignores_staples(self):
        oyster = next(r for r in RECIPES if r["id"] == "oyster-omelette")
        have, missing = pantry_coverage(oyster, ["蛋", "蚵仔"])
        self.assertEqual(sorted(have), sorted(["蚵仔", "雞蛋"]))
        self.assertNotIn("砂糖", missing)
        self.assertNotIn("水", missing)

    def test_pantry_ranks_by_coverage(self):
        found = parse_conditions("冰箱有蚵仔、雞蛋、小白菜")
        results = [{"id": r["id"], "score": 1.0} for r in RECIPES]
        ranked = apply_conditions(results, RECIPES, found)
        self.assertIn("蚵仔", ranked[0]["pantry"]["have"])
        self.assertIn("oyster-omelette", [r["id"] for r in ranked[:5]])
        self.assertEqual(ranked[0]["id"], "oyster-omelette")  # 3 of 3 pantry items beats 1 of 3
        self.assertGreaterEqual(ranked[0]["pantry"]["ratio"], ranked[-1]["pantry"]["ratio"])

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_javascript_mirror_matches_python(self):
        script = f"""
        const QC = require({json.dumps(str(ROOT / "web" / "conditions.js"))});
        const recipes = JSON.parse(require("fs").readFileSync(0, "utf8"));
        const cases = {json.dumps(CASES, ensure_ascii=False)};
        const out = cases.map(({{ query }}) => {{
          const found = QC.parse(query);
          const kept = QC.apply(recipes.map(({{ id }}) => ({{ id, score: 1 }})), recipes, found).map(({{ id }}) => id).sort();
          return {{ labels: QC.labels(found), ids: kept, clean: QC.clean(query, found) }};
        }});
        console.log(JSON.stringify(out));
        """
        result = subprocess.run(["node", "-e", script], input=json.dumps(RECIPES, ensure_ascii=False),
                                capture_output=True, text=True, check=True, encoding="utf-8")
        for case, got in zip(CASES, json.loads(result.stdout)):
            with self.subTest(query=case["query"]):
                self.assertEqual(got["labels"], case["labels"])
                self.assertEqual(got["ids"], kept_ids(case["query"]))
                self.assertEqual(got["clean"], clean_query(case["query"], parse_conditions(case["query"])))


if __name__ == "__main__":
    unittest.main()
