# 「找店家」: the request sent to Google, the shops kept from its answer and the open-data list. No network.

import io
import json
import unittest
import zipfile

import catalog
import places
from tools import fetch_overture, fetch_shops

RECIPES = [{"id": "danzai", "title": "擔仔麵", "aliases": ["担仔麵"]}, {"id": "eel", "title": "鱔魚意麵"}]


def place(name, rating, lat=22.99, lng=120.2):
    return {"displayName": {"text": name}, "formattedAddress": "台南市", "rating": rating, "userRatingCount": 10,
            "location": {"latitude": lat, "longitude": lng}, "googleMapsUri": "https://maps.google.com/?cid=1",
            "currentOpeningHours": {"openNow": True}}


class GoogleTest(unittest.TestCase):
    def search(self, data, found):
        sent = []

        def fetch(body, key):
            sent.append((body, key))
            return {"places": found}

        return places.search(data, RECIPES, "key", fetch)["shops"], sent[0][0]

    def test_city_search_with_rating(self):
        shops, body = self.search({"dish": "danzai", "city": "台南", "min_rating": 4, "open_now": True},
                                  [place("高分", 4.5), place("低分", 3.9), place("沒有評分", None)])
        self.assertEqual((body["textQuery"], body["minRating"], body["openNow"]), ("台南 擔仔麵", 4, True))
        self.assertEqual([shop["name"] for shop in shops], ["高分"])
        self.assertEqual((shops[0]["rating"], shops[0]["reviews"], shops[0]["open"]), (4.5, 10, True))

    def test_region_asks_every_city(self):
        found = {"嘉義": ["甲"], "台南": [], "高雄": ["乙", "丙"]}
        shops = places.search({"dish": "eel", "city": "嘉南高"}, RECIPES, "key",
                              lambda body, key: {"places": [place(name, 4.2) for name in found[body["textQuery"].split()[0]]]})["shops"]
        self.assertEqual([shop["name"] for shop in shops], ["甲", "乙", "丙"])

    def test_near_search_keeps_the_circle(self):
        shops, body = self.search({"dish": "eel", "lat": 22.99, "lng": 120.2, "radius": 3},
                                  [place("近", None), place("角落", 4.9, 23.015, 120.228)])
        self.assertEqual(body["textQuery"], "鱔魚意麵")
        self.assertNotIn("minRating", body)
        self.assertIn("rectangle", body["locationRestriction"])
        self.assertEqual([shop["name"] for shop in shops], ["近"])

    def test_permanently_closed_is_left_out(self):
        gone = {**place("舊店", 4.8), "businessStatus": "CLOSED_PERMANENTLY"}
        shops, _ = self.search({"dish": "eel", "city": "台南"}, [gone, {**place("新店", 4.2), "businessStatus": "OPERATIONAL"}])
        self.assertEqual([shop["name"] for shop in shops], ["新店"])
        self.assertIn("places.businessStatus", places.FIELDS)

    def test_bad_requests(self):
        for data in ([], {"dish": "nothing", "city": "台南"}, {"dish": "eel"}, {"dish": "eel", "city": "東京"},
                     {"dish": "eel", "city": ["嘉南高"]},
                     {"dish": "eel", "city": "台南", "min_rating": 9}, {"dish": "eel", "lat": "a", "lng": 1, "radius": 3},
                     {"dish": "eel", "lat": 23, "lng": 120, "radius": 500}):
            with self.subTest(data=data), self.assertRaises(places.PlacesError):
                places.search(data, RECIPES, "key", lambda body, key: {})
        with self.assertRaises(places.PlacesError):
            places.search({"dish": "eel", "city": "台南"}, RECIPES, "")


class OpenDataTest(unittest.TestCase):
    ROWS = [
        {"RestaurantName": "阿明担仔麵", "Description": "也賣鱔魚意麵", "PositionLat": 22.99, "PositionLon": 120.2,
         "PostalAddress": {"City": "臺南市", "Town": "中西區", "StreetAddress": "民族路1號", "ZipCode": "700"},
         "Telephones": [{"Tel": "886-6-1234567"}], "ServiceTimeInfo": "11:00-20:00"},
        {"RestaurantName": "義大利餐廳", "Description": "披薩", "PostalAddress": {"City": "臺南市"}},
        {"RestaurantName": "沒有地址的擔仔麵", "Description": None, "PostalAddress": None}]

    def test_shops_name_their_dishes(self):
        shops = fetch_shops.build(self.ROWS, RECIPES, "2026-12-25")["shops"]
        self.assertEqual(shops, [{"name": "阿明担仔麵", "address": "台南市中西區民族路1號", "city": "台南", "dishes": ["danzai", "eel"],
                                  "lat": 22.99, "lng": 120.2, "phone": "06-1234567", "hours": "11:00-20:00"}])

    def test_reads_json_and_zip(self):
        raw = ("\ufeff" + json.dumps({"UpdateTime": "x", "Restaurants": self.ROWS}, ensure_ascii=False)).encode("utf-8")
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("readme.txt", "x")
            archive.writestr("RestaurantList.json", raw)
        self.assertEqual(len(fetch_shops.read_records(raw)), 3)
        self.assertEqual(len(fetch_shops.read_records(buffer.getvalue())), 3)


class OvertureTest(unittest.TestCase):
    def row(self, name, confidence=.9, lat=22.992, lng=120.2, kind="food_and_drink", street="民族路1號"):
        return {"names": {"primary": name}, "confidence": confidence, "taxonomy": {"hierarchy": [kind, "restaurant"]},
                "operating_status": None, "addresses": [{"freeform": street}], "bbox": {"xmin": lng, "ymin": lat}}

    def build(self, rows, known=()):
        return fetch_overture.build(rows, RECIPES, known, fetch_overture.town_finder(places.load_map()))

    def test_only_certain_food_places_that_name_a_dish(self):
        shops = self.build([self.row("阿明擔仔麵"), self.row("小美擔仔麵", .5), self.row("擔仔麵五金行", kind="shopping"),
                            self.row("阿明小吃"), self.row("海上擔仔麵", lng=119.96)])
        self.assertEqual([shop["name"] for shop in shops], ["阿明擔仔麵"])
        self.assertEqual((shops[0]["city"], shops[0]["dishes"]), ("台南", ["danzai"]))
        self.assertRegex(shops[0]["address"], "^台南市.+區民族路1號$")

    def test_same_shop_is_kept_once(self):
        rows = [self.row("阿明擔仔麵", .8), self.row("阿明 擔仔麵店", .9), self.row("阿明擔仔麵", .75, lat=23.05)]
        self.assertEqual([shop["lat"] for shop in self.build(rows)], [22.992, 23.05])
        self.assertEqual(len(self.build(rows, [{"name": "阿明擔仔麵", "lat": 22.992, "lng": 120.2}])), 1)

    def test_only_landlines(self):
        row = self.row("阿明擔仔麵")
        self.assertEqual(self.build([{**row, "phones": ["+886912345678", "+88662221234"]}])[0]["phone"], "06-2221234")
        self.assertNotIn("phone", self.build([{**row, "phones": ["+886912345678"]}])[0])

    def test_romanised_street_is_left_out(self):
        self.assertNotIn("Rd", self.build([self.row("阿明擔仔麵", street="No. 1號, Minzu Rd")])[0]["address"])


class DataTest(unittest.TestCase):
    def test_regions_cover_every_city_once(self):
        cities = [city for region in places.REGIONS.values() for city in region]
        self.assertEqual(sorted(cities), sorted(places.CITIES))

    def test_shop_file(self):
        ids = {recipe["id"] for recipe in catalog.load_catalog()["recipes"]}
        for shop in places.load_shops()["shops"] + places.load_shops(places.MORE_SHOPS_FILE)["shops"]:
            self.assertIn(shop["city"], places.CITIES)
            self.assertTrue(set(shop["dishes"]) <= ids and shop["dishes"], shop["name"])

    def test_page_is_light(self):
        page = catalog.render_places_page(catalog.load_catalog(), "clip", google=True)
        data = json.loads(page.split('id="places-data" type="application/json">', 1)[1].split("</script>", 1)[0])
        self.assertTrue(data["google"])
        self.assertEqual((data["area"], data["area_cities"]), ("嘉南高", ["嘉義", "台南", "高雄"]))
        self.assertEqual({shop["city"] for shop in data["open_data"]["shops"]}, {"嘉義", "台南", "高雄"})
        self.assertEqual({town["city"] for town in data["map"]["towns"]}, {"嘉義", "台南", "高雄"})
        self.assertNotIn("steps", data["recipes"][0])
        self.assertIn('aria-current="page">找店家</a>', page)

    def test_best_known_shops_come_first(self):
        shops = places.region_shops()["shops"]
        tier = [0 if shop.get("awards") else 1 if shop.get("listed") else 2 for shop in shops]
        self.assertEqual(tier, sorted(tier))
        names = [shop["name"] for shop in shops if "shrimp-roll" in shop["dishes"] and "黃家蝦捲" in shop["name"] and shop["address"].startswith("台南市中西區")]
        self.assertEqual(names, ["黃家蝦捲"])
        ids = {recipe["id"] for recipe in catalog.load_catalog()["recipes"]}
        awarded = places.load_shops(places.AWARDS_FILE)
        for shop in awarded["shops"]:
            self.assertTrue(set(shop["dishes"]) <= ids, shop["name"])
            self.assertTrue(set(shop["awards"]) <= {item["award"] for item in awarded["sources"]}, shop["name"])

    def test_closed_shops_are_left_out(self):
        closed = places.load_shops(places.CLOSED_FILE)["shops"]
        raw = [shop for path in (places.AWARDS_FILE, places.SHOPS_FILE, places.MORE_SHOPS_FILE) for shop in places.load_shops(path)["shops"]]
        shown = places.region_shops()["shops"]
        for item in closed:
            same = lambda shop: (shop["name"], shop["address"]) == (item["name"], item["address"])
            self.assertTrue(any(map(same, raw)), item["name"])
            self.assertFalse(any(map(same, shown)), item["name"])
        self.assertFalse([shop["name"] for shop in shown if "歇業" in shop["name"] or "暫停營業" in shop["name"]])
        self.assertTrue(places.is_closed({"name": "吉利肉圓（已歇業）", "address": ""}, []))
        self.assertFalse(places.is_closed({"name": closed[0]["name"], "address": "別的分店"}, closed))

    def test_dish_page_has_its_shops(self):
        eat = places.dish_shops()
        beef = eat["dishes"]["beef-soup-tainan"]
        self.assertGreater(beef["cities"]["台南"], 100)
        self.assertEqual(len(beef["shops"]), 4)
        self.assertTrue(set(beef["cities"]) <= set(eat["cities"]))
        self.assertGreater(len(eat["dishes"]), 130)

    def test_wheel_plates(self):
        dishes = catalog.load_catalog()
        plates = catalog.wheel_plates(dishes)
        self.assertEqual([plate["id"] for plate in plates], list(catalog.WHEEL))
        self.assertTrue({plate["image"] for plate in plates} <= catalog.photo_paths(dishes))
        data = json.loads(catalog.render_page(dishes, "preview", standalone=True)
                          .split('id="app-data" type="application/json">', 1)[1].split("</script>", 1)[0])
        self.assertTrue(all(plate["image"].startswith("data:image/webp") for plate in data["wheel"]))


if __name__ == "__main__":
    unittest.main()
