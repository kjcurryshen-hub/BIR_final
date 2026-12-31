# 「今天」 on the 算這一餐 page (web/day.js), run with Node.js.

import json
import shutil
import subprocess
import unittest
from pathlib import Path

import catalog

ROOT = Path(__file__).resolve().parents[1]
RECIPES = catalog.load_catalog()["recipes"]
FOOD = {"id": "x", "title": "滷肉飯", "portion_label": "中份", "count": 1, "kcal": 600, "protein": 20.1, "fat": 30, "carbs": 60}


def run(code):
    script = f"""
        const D = require({json.dumps(str(ROOT / "web" / "day.js"))});
        const recipes = JSON.parse(require("fs").readFileSync(0, "utf8"));
        const food = {json.dumps(FOOD)};
        const at = (hour, minute = 0) => new Date(2026, 11, 29, hour, minute);
        const day = "2026-12-29";
        const empty = D.clean(null);
        console.log(JSON.stringify((() => {{ {code} }})()));
    """
    result = subprocess.run(["node", "-e", script], input=json.dumps(RECIPES), capture_output=True, encoding="utf-8", check=True)
    return json.loads(result.stdout)


@unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
class DayTest(unittest.TestCase):
    def test_dates_and_meals_of_the_day(self):
        self.assertEqual(run('return [D.dateKey(at(0, 5)), D.dateKey(at(23, 55)), D.daysBefore("2027-01-02", 3)];'),
                         ["2026-12-29", "2026-12-29", "2026-12-30"])
        self.assertEqual(run("return [8, 12, 16, 18, 22, 2].map((hour) => D.slotOf(at(hour)));"),
                         ["breakfast", "lunch", "snack", "dinner", "snack", "snack"])

    def test_add_and_remove(self):
        result = run("""
            const log = D.add(D.add(empty, day, "lunch", [food, food]), day, "dinner", [food]);
            const less = D.remove(log, day, 0);
            return [empty.days, D.summary(log, day), D.summary(less, day), D.remove(D.remove(less, day, 0), day, 0).days, D.week(log, day)];""")
        self.assertEqual(result[0], {})
        self.assertEqual((result[1]["total"], result[1]["left"], result[1]["count"]),
                         ({"kcal": 1800, "protein": 60.3, "fat": 90, "carbs": 180}, 200, 3))
        self.assertEqual([slot["kcal"] for slot in result[1]["slots"]], [0, 1200, 600, 0])
        self.assertEqual([slot["kcal"] for slot in result[2]["slots"]], [0, 600, 600, 0])
        self.assertEqual(result[3], {})
        self.assertEqual([(item["day"], item["kcal"]) for item in result[4]][::6], [("2026-12-23", 0), ("2026-12-29", 1800)])

    def test_broken_storage(self):
        good = {"slot": "lunch", **FOOD}
        raw = {"goal": 99999, "days": {"x": [good], "2026-12-28": [good, None, {**good, "kcal": "1"}, {**good, "slot": "x"}, {**good, "title": 3}]}}
        self.assertEqual(run(f"return D.clean({json.dumps(raw)});"), {"goal": 4000, "days": {"2026-12-28": [good]}})
        for raw in ("null", "5", '{"days": []}', '{"goal": "x", "days": "y"}'):
            self.assertEqual(run(f"return D.clean({raw});"), {"goal": 2000, "days": {}})

    def test_suggested_meal_fits(self):
        result = run("""
            const log = D.add(empty, day, "lunch", [food]);
            const full = D.add(log, day, "breakfast", [food, food, food]);
            return [D.suggest(log, day, at(13), recipes), D.suggest(log, day, at(22), recipes), D.suggest(full, day, at(13), recipes),
                    D.suggest(empty, day, at(8), recipes)];""")
        self.assertEqual(result[0]["slot"], "dinner")
        self.assertLessEqual(result[0]["kcal"], 1400)
        self.assertEqual(result[1:3], [None, None])
        self.assertEqual(result[3]["slot"], "breakfast")
        self.assertLessEqual(result[3]["kcal"], 667)


if __name__ == "__main__":
    unittest.main()
