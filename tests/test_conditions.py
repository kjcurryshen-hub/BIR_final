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
    check_recipe,
    AVOID, apply_conditions, clean_query, condition_labels, embedded_text, food_words, has_food, has_named_food, named_foods,
    only_conditions, only_foods,
    pantry_coverage, pantry_match, parse_conditions, parse_number,
    preferences,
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

    def test_traits(self):
        cases = {"辣的": (["辣"], []), "想吃甜不辣": ([], []), "不要太辣": ([], ["辣"]), "不要太甜的點心": ([], []),
                 "怕辣": ([], ["辣"]), "天氣很冷想喝湯": (["湯", "暖身"], []), "湯圓": ([], []), "不要炸物": ([], []),
                 "清淡不油膩": (["清淡"], []), "crispy": (["酥脆"], []), "下雨天想吃熱的": (["暖身"], []),
                 "來碗熱的": (["暖身"], []), "天氣熱的時候": (["冰涼"], []), "不想吃熱的": ([], ["暖身"]),
                 "鹹的點心": ([], ["甜"]), "不要太鹹的": ([], []), "鹹的甜的都可以": (["甜"], []),
                 "有沒有辣的": (["辣"], [])}
        for query, expected in cases.items():
            with self.subTest(query=query):
                found = parse_conditions(query)
                self.assertEqual((found["prefer_traits"], found["exclude_traits"]), expected)

    def test_limits_in_everyday_words(self):
        minutes = {"1小時內的牛肉料理": 60, "半小時可以做好的菜": 30, "一個半小時以內": 90, "兩小時內": 120, "20分鐘內能完成的湯": 20,
                   "燉了兩小時的牛肉": None, "放了30分鐘的麵": None, "半小時": None}
        for query, expected in minutes.items():
            with self.subTest(query=query):
                self.assertEqual(parse_conditions(query)["max_minutes"], expected)
        for query, kcal, rest in (("低於 300 kcal 的甜點", 300, "甜點"), ("不要超過600大卡的麵", 600, "麵"), ("500大卡以上的飯", None, "500大卡以上的飯")):
            with self.subTest(query=query):
                found = parse_conditions(query)
                self.assertEqual((found["max_kcal"], clean_query(query, found)), (kcal, rest))
        for query, vegetarian in (("沒有肉的湯", True), ("全素的點心", True), ("有沒有肉", False), ("不要肉鬆的飯糰", False), ("沒有肉燥的麵", False)):
            with self.subTest(query=query):
                self.assertEqual("素食" in parse_conditions(query)["require_tags"], vegetarian)
        self.assertEqual(parse_conditions("冰箱只有蛋和番茄")["pantry"], ["蛋", "番茄"])

    def test_kinds_of_dishes(self):
        cases = {"不吃牛肉的麵": (["麵"], ["牛肉"]), "清淡的湯": (["湯"], []), "有飯的": (["飯"], []), "不要湯麵": (["麵"], []),
                 "好吃的麵包": ([], []), "會爆湯汁的小包子": ([], []), "沒有飯的": ([], ["飯"]), "不要麵條": ([], ["麵"]),
                 "想喝湯": (["湯"], []), "湯圓": ([], [])}
        for query, expected in cases.items():
            with self.subTest(query=query):
                found = parse_conditions(query)
                self.assertEqual((found["prefer_tags"], found["exclude_tags"]), expected)

    def test_foods_to_leave_out(self):
        cases = {"不要花生": ["花生"], "不要雞蛋": ["蛋"], "不要牛奶的飲料": ["奶"], "對蝦過敏": ["蝦"], "不吃蔥": ["蔥"],
                 "不要洋蔥": ["洋蔥"], "沒有加花生的甜點": ["花生"], "不要花生和香菜、蛋的小吃": ["花生", "香菜", "蛋"],
                 "不要牛肉": ["牛肉"], "不吃海鮮和牛肉": ["海鮮", "牛肉"], "我不吃牛跟豬": ["牛肉", "豬肉"], "不吃麵": ["麵"],
                 "不要辣的牛肉料理": [], "不想吃太甜的雞肉": [], "除了海鮮以外": ["海鮮"], "不要鴨血": ["鴨血"],
                 "有沒有雞肉料理": [], "要不要加蛋": [], "不要蛋糕": [], "不要奶茶": [], "對蝦有興趣": [],
                 "有花生的甜點": []}
        for query, expected in cases.items():
            with self.subTest(query=query):
                self.assertEqual(parse_conditions(query)["exclude_tags"], expected)
        self.assertEqual(parse_conditions("有沒有雞肉料理")["prefer_tags"], ["雞肉"])
        found = parse_conditions("不要辣的牛肉料理")
        self.assertEqual((found["prefer_tags"], found["exclude_traits"]), (["牛肉"], ["辣"]))
        self.assertEqual(parse_conditions("不吃麵")["prefer_tags"], [])
        kept = kept_ids("不要花生的甜點")
        self.assertNotIn("peanut-mochi", kept)
        self.assertIn("sun-cake", kept)
        self.assertNotIn("花生", clean_query("不要花生的甜點", parse_conditions("不要花生的甜點")))

    def test_every_food_to_leave_out_is_in_some_recipe(self):
        for food in AVOID:
            with self.subTest(food=food):
                count = sum(has_food(recipe, food) for recipe in RECIPES)
                self.assertTrue(0 < count < len(RECIPES))

    def test_warm_and_cold_are_opposites(self):
        found = parse_conditions("下雨天想吃熱的")
        self.assertEqual(preferences({"tags": [], "traits": ["暖身"]}, found), (0, 1))
        self.assertEqual(preferences({"tags": [], "traits": ["冰涼"]}, found), (0, -1))

    def test_no_seafood_also_means_no_dried_shrimp(self):
        by_id = {recipe["id"]: recipe for recipe in RECIPES}
        self.assertNotIn("海鮮", by_id["fried-rice-noodles"]["tags"])  # only a little 蝦米
        for query in ("不要海鮮", "對海鮮過敏", "不吃海產的小吃"):
            found = parse_conditions(query)
            self.assertEqual(found["exclude_tags"], ["海鮮"], query)
            self.assertFalse(check_recipe(by_id["fried-rice-noodles"], found)[0])
            self.assertFalse(check_recipe(by_id["clam-soup"], found)[0])
            self.assertTrue(check_recipe(by_id["tomato-egg"], found)[0])

    def test_chili_and_protein_move_dishes(self):
        by_id = {recipe["id"]: recipe for recipe in RECIPES}
        mild = parse_conditions("不要辣")
        self.assertEqual(preferences(by_id["three-cup-chicken"], mild), (0, -1))
        self.assertEqual(preferences(by_id["steamed-egg"], mild), (0, 0))
        protein = parse_conditions("高蛋白")
        more, less = (preferences(by_id[name], protein)[1] for name in ("stewed-pig-trotters", "clam-soup"))
        self.assertEqual((more, less), (2, 0))

    def test_recipe_traits(self):
        traits = {recipe["id"]: recipe["traits"] for recipe in RECIPES}
        self.assertIn("辣", traits["mapo-tofu"])
        self.assertNotIn("辣", traits["tempura-tianbula"])  # 甜不辣 is not hot
        self.assertIn("湯", traits["clam-soup"])
        self.assertIn("伴手禮", traits["pineapple-cake"])
        self.assertEqual(preferences({"tags": ["湯"], "traits": ["湯", "辣"]}, parse_conditions("辣的湯品")), (1, 2))

    def test_clean_query_keeps_food_words(self):
        query = "希望找一道有雞肉、蔬菜，且熱量不要太高的料理"
        cleaned = clean_query(query, parse_conditions(query))
        self.assertIn("雞肉", cleaned)
        self.assertNotIn("熱量", cleaned)
        pantry = "冰箱有雞蛋、小白菜"
        self.assertIn("小白菜", clean_query(pantry, parse_conditions(pantry)))
        for query, expected in (("500 大卡以下的湯", "湯"), ("200大卡以下的飲料", "飲料"), ("好吃的飯", "好吃的飯")):
            self.assertEqual(clean_query(query, parse_conditions(query)), expected)

    def test_only_conditions(self):
        for query in ("素食", "吃素", "不要辣", "不辣的小吃", "30 分鐘內", "推薦 500 大卡以下的料理", "不要牛肉", "30分鐘內不要辣的素食", "快速料理", "鹹的",
                      "幫我列出500kcal以下沒有海鮮", "有哪些 30 分鐘內的", "列出全部素食"):
            self.assertTrue(only_conditions(query, parse_conditions(query)), query)
        for query in ("", "素食的麵", "不要辣的牛肉麵", "辣的", "湯", "30 分鐘內的蛋料理", "不要太甜", "冰箱有蛋和番茄", "蚵仔煎", "含牛肉", "好吃的"):
            self.assertFalse(only_conditions(query, parse_conditions(query)), query)

    def test_refused_tastes_are_not_compared(self):
        for query, text in (("不要辣的湯", "湯"), ("不要辣", "台灣小吃"), ("30 分鐘內", "台灣小吃"), ("不要牛肉", "台灣小吃"), ("快速料理", "台灣小吃"),
                            ("素食", "素食"), ("不要辣的素食", "素食"), ("高蛋白", "高蛋白"), ("清爽", "清爽"), ("鹹的", "鹹的"),
                            ("甜不辣", "甜不辣"), ("蚵仔煎", "蚵仔煎"), ("辣的牛肉麵", "辣的牛肉麵")):
            self.assertEqual(embedded_text(query, parse_conditions(query)), text)
        # 「特別辣」 and 「不怕辣」 ask for something hot.
        for query in ("特別辣的麵", "不怕辣"):
            self.assertEqual((parse_conditions(query)["prefer_traits"], parse_conditions(query)["exclude_traits"]), (["辣"], []))

    def test_soup_means_savoury_soup(self):
        by_title = {recipe["title"]: recipe for recipe in RECIPES}
        for query, sweet in (("湯", 0), ("甜湯", 2), ("熱湯", 1)):
            found = parse_conditions(query)
            self.assertEqual(preferences(by_title["紅豆湯"], found)[1], sweet, query)
        self.assertEqual(preferences(by_title["蛤蜊湯"], parse_conditions("湯"))[1], 1)

    def test_pantry_keeps_similar_foods_apart(self):
        cover = lambda title, *pantry: pantry_coverage(next(r for r in RECIPES if r["title"] == title), list(pantry))[0]
        self.assertEqual(cover("地瓜粥", "雞蛋", "小白菜", "地瓜粉"), [])
        self.assertEqual(cover("地瓜粥", "地瓜"), ["地瓜"])
        self.assertEqual(cover("魚丸湯", "小白菜"), [])
        for food, name, same in (("地瓜粉", "地瓜", False), ("地瓜", "地瓜粉", False), ("豆腐", "豆腐乳", False), ("豆腐", "嫩豆腐", True),
                                 ("鮮奶油", "鮮奶", False), ("雞", "雞腿肉", True), ("雞", "雞蛋", False), ("雞蛋", "雞", False),
                                 ("蛋", "蛋黃", True), ("雞腿肉", "雞腿", True), ("紅蘿蔔", "蘿蔔", False), ("地瓜粉", "地瓜粉", True)):
            self.assertEqual(pantry_match(food, name), same, (food, name))

    def test_pantry_ignores_staples(self):
        oyster = next(r for r in RECIPES if r["id"] == "oyster-omelette")
        have, missing = pantry_coverage(oyster, ["蛋", "蚵仔"])
        self.assertEqual(sorted(have), sorted(["蚵仔", "雞蛋"]))
        self.assertNotIn("砂糖", missing)
        self.assertNotIn("水", missing)

    def test_pantry_knows_food_from_seasoning(self):
        by_title = {r["title"]: r for r in RECIPES}
        self.assertEqual(pantry_coverage(by_title["蛋花湯"], ["雞蛋", "番茄", "蔥"])[1], [])  # stock is not missing
        self.assertIn("油條", pantry_coverage(by_title["鹹豆漿"], ["油條", "豆漿"])[0])
        self.assertIn("豆漿（無糖）", pantry_coverage(by_title["鹹豆漿"], ["油條", "豆漿"])[0])
        self.assertIn("油豆腐", pantry_coverage(by_title["米粉湯"], ["油豆腐"])[0])
        for title in ("蛋花湯", "鹹豆漿"):
            self.assertFalse({"沙拉油", "香油", "鹽"} & set(pantry_coverage(by_title[title], [])[1]))

    def test_pantry_example_of_the_assignment(self):
        # The assignment expects 番茄炒蛋 and 蛋花湯 for eggs, tomatoes and spring onions.
        found = parse_conditions("冰箱有雞蛋、番茄、蔥")
        ranked = apply_conditions([{"id": r["id"], "score": 1.0} for r in RECIPES], RECIPES, found)
        titles = {r["id"]: r["title"] for r in RECIPES}
        self.assertEqual(titles[ranked[0]["id"]], "番茄炒蛋")
        self.assertIn("蛋花湯", [titles[r["id"]] for r in ranked[:3]])

    def test_pantry_ranks_by_coverage(self):
        found = parse_conditions("冰箱有蚵仔、雞蛋、小白菜")
        results = [{"id": r["id"], "score": 1.0} for r in RECIPES]
        ranked = apply_conditions(results, RECIPES, found)
        self.assertIn("蚵仔", ranked[0]["pantry"]["have"])
        self.assertIn("oyster-omelette", [r["id"] for r in ranked[:5]])
        self.assertEqual(ranked[0]["id"], "oyster-omelette")  # 3 of 3 pantry items beats 1 of 3
        self.assertGreaterEqual(ranked[0]["pantry"]["ratio"], ranked[-1]["pantry"]["ratio"])

    def test_foods_named_in_the_text(self):
        words = food_words(RECIPES)
        for text, foods, only in (("有蛋 有蚵仔", ["蛋", "蚵仔"], True), ("番茄和雞蛋", ["番茄", "蛋"], True), ("有牡蠣的", ["蚵仔"], True),
                                  ("雞蛋料理", ["蛋"], True), ("好吃的蛋糕", [], False), ("想喝湯", [], False),
                                  ("虱目魚肚煮的粥", ["虱目魚肚"], False)):
            with self.subTest(text=text):
                self.assertEqual(named_foods(text, words), foods)
                self.assertEqual(only_foods(text, foods), only)
        self.assertEqual(named_foods("雞蛋糕 加 花生", words, ["雞蛋糕"]), ["花生"])  # the egg belongs to the dish name
        by_title = {recipe["title"]: recipe for recipe in RECIPES}
        self.assertTrue(has_named_food(by_title["蚵仔煎"], "蛋"))
        self.assertTrue(has_named_food(by_title["虱目魚粥"], "虱目魚肚"))
        self.assertFalse(has_named_food(by_title["雞排"], "蚵仔"))

    def test_foods_with_similar_names_are_different(self):
        words = food_words(RECIPES)
        self.assertEqual(named_foods("地瓜粉", words), ["地瓜粉"])
        by_title = {recipe["title"]: recipe for recipe in RECIPES}
        for title, food, has in (("雞排", "地瓜粉", True), ("地瓜粥", "地瓜粉", False), ("地瓜粥", "地瓜", True), ("雞排", "地瓜", False),
                                 ("芋圓", "芋頭", True), ("剉冰", "芋頭", False), ("麻婆豆腐", "豆腐", True), ("臭豆腐", "豆腐", False),
                                 ("杏仁豆腐", "豆腐", False), ("烤魷魚", "魚", False), ("紅燒魚", "魚", True), ("碗粿", "在來米粉", True),
                                 ("炒米粉", "在來米粉", False), ("豆花", "花生粉", False), ("烤玉米", "玉米粉", False)):
            with self.subTest(title=title, food=food):
                self.assertEqual(has_named_food(by_title[title], food), has)

    def test_words_after_a_time_limit_belong_to_it(self):
        for query, rest in (("有蛋 有蚵仔 三十分鐘內可解決", "有蛋 有蚵仔"), ("30 分鐘可以做好的湯", "湯")):
            found = parse_conditions(query)
            self.assertEqual(found["max_minutes"], 30)
            self.assertEqual(clean_query(query, found), rest)

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_javascript_mirror_matches_python(self):
        script = f"""
        const QC = require({json.dumps(str(ROOT / "web" / "conditions.js"))});
        const recipes = JSON.parse(require("fs").readFileSync(0, "utf8"));
        const cases = {json.dumps(CASES, ensure_ascii=False)};
        const pantry = ["雞蛋", "番茄", "蔥", "油條", "油豆腐", "豆漿", "水餃皮", "地瓜粉", "小白菜", "雞", "豆腐"];
        const cover = recipes.map((recipe) => QC.pantryCoverage(recipe, pantry));
        const out = cases.map(({{ query }}) => {{
          const found = QC.parse(query);
          const kept = QC.apply(recipes.map(({{ id }}) => ({{ id, score: 1 }})), recipes, found).map(({{ id }}) => id).sort();
          return {{ labels: QC.labels(found), ids: kept, clean: QC.clean(query, found) }};
        }});
        console.log(JSON.stringify({{ out, cover }}));
        """
        result = subprocess.run(["node", "-e", script], input=json.dumps(RECIPES, ensure_ascii=False),
                                capture_output=True, text=True, check=True, encoding="utf-8")
        result = json.loads(result.stdout)
        pantry = ["雞蛋", "番茄", "蔥", "油條", "油豆腐", "豆漿", "水餃皮", "地瓜粉", "小白菜", "雞", "豆腐"]
        for recipe, got in zip(RECIPES, result["cover"]):
            self.assertEqual((got["have"], got["missing"]), pantry_coverage(recipe, pantry), recipe["title"])
        for case, got in zip(CASES, result["out"]):
            with self.subTest(query=case["query"]):
                self.assertEqual(got["labels"], case["labels"])
                self.assertEqual(got["ids"], kept_ids(case["query"]))
                self.assertEqual(got["clean"], clean_query(case["query"], parse_conditions(case["query"])))

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_javascript_mirror_finds_the_same_conditions(self):
        # Every judged sentence of the text evaluation, so that a rule changed in only one of the two files is noticed.
        queries = [item["query"] for item in json.loads((ROOT / "data" / "search_queries.json").read_text(encoding="utf-8"))["queries"]]
        queries += ["不吃牛肉的麵", "清淡的湯", "有飯的", "不要湯麵", "好吃的麵包", "會爆湯汁的小包子", "沒有飯的", "不要麵條", "想喝湯",
                    "不要辣", "高蛋白", "三十分鐘內的高蛋白料理", "1小時內的牛肉料理", "半小時可以做好的菜", "一個半小時以內",
                    "燉了兩小時的牛肉", "有蛋 有蚵仔 三十分鐘內可解決", "低於 300 kcal 的甜點", "500大卡以上的飯", "沒有肉的湯", "全素的點心", "不要肉鬆的飯糰", "冰箱只有蛋和番茄",
                    "地瓜粉", "豆腐乳", "花生粉和蛋", "豆腐皮蛋", "在來米粉", "魚", "番茄", "蛤蠣", "芋頭", "素食", "吃素", "不辣的小吃", "不要太辣", "30 分鐘內", "推薦 500 大卡以下的料理", "不要牛肉", "快速料理", "鹹的", "湯", "熱湯", "甜湯",
                    "天氣熱想喝湯", "不要太甜", "不要炸的", "想吃不油膩的", "不要湯也不要甜的", "沒有肉的", "適合晚餐的素食",
                    "幫我列出500kcal以下沒有海鮮", "有哪些 30 分鐘內的", "特別辣的麵", "不怕辣", "怕辣", "不要辣的牛肉麵", "不要甜點", "不要炸物也不要太辣"]
        keys = ("max_minutes", "max_kcal", "min_protein", "people", "prefer_tags", "require_tags", "exclude_tags", "prefer_traits", "exclude_traits", "pantry")
        script = f"""
        const QC = require({json.dumps(str(ROOT / "web" / "conditions.js"))});
        const {{ queries, recipes }} = JSON.parse(require("fs").readFileSync(0, "utf8"));
        const words = QC.foodWords(recipes);
        console.log(JSON.stringify(queries.map((query) => {{
          const found = QC.parse(query);
          const text = QC.clean(query, found);
          const foods = QC.namedFoods(text, words);
          return {{ ...found, foods, only: QC.onlyFoods(text, foods), bare: QC.onlyConditions(query, found), has: foods.map((food) => recipes.filter((recipe) => QC.hasNamedFood(recipe, food)).length),
            scores: recipes.map((recipe) => QC.preferences(recipe, found)) }};
        }})));
        """
        data = json.dumps({"queries": queries, "recipes": RECIPES}, ensure_ascii=False)
        result = subprocess.run(["node", "-e", script], input=data,
                                capture_output=True, text=True, check=True, encoding="utf-8")
        words = food_words(RECIPES)
        for query, got in zip(queries, json.loads(result.stdout)):
            with self.subTest(query=query):
                found = parse_conditions(query)
                self.assertEqual({key: got[key] for key in keys}, {key: found[key] for key in keys})
                foods = named_foods(clean_query(query, found), words)
                self.assertEqual((got["foods"], got["only"]), (foods, only_foods(clean_query(query, found), foods)))
                self.assertEqual(got["bare"], only_conditions(query, found))
                self.assertEqual(got["has"], [sum(has_named_food(recipe, food) for recipe in RECIPES) for food in foods])
                for recipe, scores in zip(RECIPES, got["scores"]):
                    for value, expected in zip(scores, preferences(recipe, found)):
                        self.assertAlmostEqual(value, expected, msg=recipe["title"])


if __name__ == "__main__":
    unittest.main()
