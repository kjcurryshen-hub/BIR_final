# Where to eat a dish (「找店家」 page).
#
# Four sources:
# - data/shop_awards.json: shops on the 必比登推介 and 500碗 lists that sell a dish of the catalog, checked by hand.
# - data/shops.json: restaurants of the Tourism Administration's open data that name a dish of the catalog
#   (tools/fetch_shops.py builds it). The page filters them itself; they have no rating.
# - data/shops_overture.json: places of the open Overture Maps data whose name says they sell a dish, only for the
#   region of the page (tools/fetch_overture.py). No rating either.
# - Google Places Text Search, only when the environment variable GOOGLE_MAPS_API_KEY is set. It adds the rating, the
#   number of reviews and 「營業中」. The results are shown and never stored, as Google's terms require.

import json
import math
import os
import re
from concurrent.futures import ThreadPoolExecutor
from itertools import zip_longest
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
SHOPS_FILE = ROOT / "data" / "shops.json"
AWARDS_FILE = ROOT / "data" / "shop_awards.json"
MORE_SHOPS_FILE = ROOT / "data" / "shops_overture.json"
CLOSED_FILE = ROOT / "data" / "shops_closed.json"
MAP_FILE = ROOT / "data" / "south_map.json"
KEY_NAME = "GOOGLE_MAPS_API_KEY"
SEARCH_URL = "https://places.googleapis.com/v1/places:searchText"
FIELDS = ("places.displayName", "places.formattedAddress", "places.location", "places.rating", "places.userRatingCount",
          "places.googleMapsUri", "places.nationalPhoneNumber", "places.currentOpeningHours.openNow",
          "places.businessStatus")
CITIES = ("台北", "新北", "基隆", "桃園", "新竹", "苗栗", "台中", "彰化", "南投", "雲林", "嘉義", "台南", "高雄", "屏東",
          "宜蘭", "花蓮", "台東", "澎湖", "金門", "馬祖")
# Areas that can be chosen instead of one city.
REGIONS = {"北北基桃": ("台北", "新北", "基隆", "桃園"), "竹苗": ("新竹", "苗栗"), "中彰投雲": ("台中", "彰化", "南投", "雲林"),
           "嘉南高": ("嘉義", "台南", "高雄"), "屏東": ("屏東",), "宜花東": ("宜蘭", "花蓮", "台東"),
           "離島": ("澎湖", "金門", "馬祖")}
CLOSED_NAME = re.compile(r"已?歇業|停業|暫停營業|結束營業|已搬遷|頂讓")     # owners write it into the name of their page
PAGE_REGION = "嘉南高"     # the region the page and its map show
RATINGS = (0, 3.5, 4.0, 4.5)
RADII = (1, 3, 5, 10)       # km
TIMEOUT = 10


class PlacesError(ValueError):
    pass


def api_key():
    return os.environ.get(KEY_NAME, "").strip()


def load_shops(path=SHOPS_FILE):
    if not path.is_file():
        return {"source": None, "updated": None, "shops": []}
    return json.loads(path.read_text(encoding="utf-8"))


def region_shops():
    # The shops of PAGE_REGION, best first: on an award list, then in the Tourism Administration's data (「listed」), then
    # Overture Maps in the order of tools/fetch_overture.py. There is no open data with ratings.
    awarded, listed, more = load_shops(AWARDS_FILE), load_shops(), load_shops(MORE_SHOPS_FILE)
    cities, closed = REGIONS[PAGE_REGION], load_shops(CLOSED_FILE)["shops"]
    shops = [dict(shop) for shop in awarded["shops"] if shop["city"] in cities and not is_closed(shop, closed)]
    winners = list(shops)
    for shop in [{**shop, "listed": True} for shop in listed["shops"]] + more["shops"]:
        if shop["city"] not in cities or is_closed(shop, closed):
            continue
        same = next((winner for winner in winners if same_shop(winner, shop)), None)
        if same:
            same.update({key: value for key, value in shop.items() if key in ("phone", "hours", "listed") and key not in same})
        else:
            shops.append(shop)
    return {"sources": [{"name": item["source"], "updated": item["updated"]} for item in (awarded, listed, more) if item["source"]],
            "shops": shops}


def is_closed(shop, closed):
    # Named as closed by its owner, or listed in data/shops_closed.json (same name and address, so other branches stay).
    return bool(CLOSED_NAME.search(shop["name"])) or any(
        item["name"] == shop["name"] and item["address"] == shop["address"] for item in closed)


def same_shop(winner, shop):
    # The same place under a slightly different name: 「府城黃家蝦捲」 beside 「黃家蝦捲」.
    first, second = (re.sub(r"（.*）|[\W_]", "", item["name"]) for item in (winner, shop))
    if first not in second and second not in first:
        return False
    if "lat" in winner and "lat" in shop:
        return distance_km(winner["lat"], winner["lng"], shop["lat"], shop["lng"]) < .3
    return winner["address"][:6] == shop["address"][:6]


def dish_shops(shown=4):
    # What the page of a dish shows: how many shops per city, a few of them, and every shop as a dot on the small map.
    outline = load_map()
    projection = outline["projection"]
    dishes = {}
    for shop in region_shops()["shops"]:
        for dish in shop["dishes"]:
            entry = dishes.setdefault(dish, {"cities": {}, "shops": [], "dots": set()})
            entry["cities"][shop["city"]] = entry["cities"].get(shop["city"], 0) + 1
            entry["shops"].append(shop)
            if "lat" in shop:
                # Dots closer than 400 m would cover each other at this size.
                entry["dots"].add((round((shop["lng"] - projection["west"]) * projection["x"] / 4) * 4,
                                   round((projection["north"] - shop["lat"]) * projection["y"] / 4) * 4))
    for entry in dishes.values():
        entry["dots"] = sorted(entry["dots"])
        # One shop of every city first, the city with the most shops in front.
        cities = sorted(entry["cities"], key=lambda city: -entry["cities"][city])
        turns = zip_longest(*([shop for shop in entry["shops"] if shop["city"] == city][:shown] for city in cities))
        entry["shops"] = [{key: shop.get(key) for key in ("name", "address", "awards")} for turn in turns for shop in turn if shop][:shown]
    return {"area": PAGE_REGION, "cities": REGIONS[PAGE_REGION], "counties": outline["counties"], "dishes": dishes}


def load_map(path=MAP_FILE):
    return json.loads(path.read_text(encoding="utf-8"))


def distance_km(lat1, lng1, lat2, lng2):
    a = (math.sin(math.radians(lat2 - lat1) / 2) ** 2
         + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(math.radians(lng2 - lng1) / 2) ** 2)
    return 6371 * 2 * math.asin(math.sqrt(a))


def read_request(data, recipes):
    # Checked fields of POST /api/places: {"dish", "city" (or a region) or "lat"+"lng"+"radius",
    # "min_rating", "open_now"}.
    if not isinstance(data, dict):
        raise PlacesError("查詢資料格式錯誤。")
    recipe = next((recipe for recipe in recipes if recipe["id"] == data.get("dish")), None)
    if not recipe:
        raise PlacesError("請先選一道料理。")
    rating = data.get("min_rating", 0)
    if rating not in RATINGS:
        raise PlacesError("評分條件不正確。")
    wanted = {"dish": recipe["title"], "min_rating": rating, "open_now": data.get("open_now") is True, "cities": (), "near": None}
    if "lat" in data or "lng" in data:
        lat, lng, radius = data.get("lat"), data.get("lng"), data.get("radius")
        numbers = all(isinstance(value, (int, float)) and not isinstance(value, bool) for value in (lat, lng))
        if not numbers or not (-90 < lat < 90 and -180 <= lng <= 180) or radius not in RADII:
            raise PlacesError("位置或範圍不正確。")
        wanted["near"] = (lat, lng, radius)
    elif data.get("city") in CITIES:
        wanted["cities"] = (data["city"],)
    elif isinstance(data.get("city"), str) and data["city"] in REGIONS:
        wanted["cities"] = REGIONS[data["city"]]
    else:
        raise PlacesError("請選一個縣市，或使用目前位置。")
    return wanted


def google_body(wanted, city=None):
    query = f"{city} {wanted['dish']}" if city else wanted["dish"]
    body = {"textQuery": query, "languageCode": "zh-TW", "regionCode": "TW", "pageSize": 20}
    if wanted["min_rating"]:
        body["minRating"] = wanted["min_rating"]
    if wanted["open_now"]:
        body["openNow"] = True
    if wanted["near"]:
        # Text Search takes a rectangle; what lies outside the circle is removed from the answer.
        lat, lng, radius = wanted["near"]
        high = radius / 111.0
        wide = high / math.cos(math.radians(lat))
        body["locationRestriction"] = {"rectangle": {"low": {"latitude": lat - high, "longitude": lng - wide},
                                                     "high": {"latitude": lat + high, "longitude": lng + wide}}}
    return body


def fetch_google(body, key):
    request = Request(SEARCH_URL, json.dumps(body).encode("utf-8"), method="POST", headers={
        "Content-Type": "application/json", "X-Goog-Api-Key": key, "X-Goog-FieldMask": ",".join(FIELDS)})
    try:
        with urlopen(request, timeout=TIMEOUT) as response:
            return json.loads(response.read())
    except HTTPError as error:
        raise PlacesError(f"Google 地圖拒絕了這次查詢（{error.code}），請檢查 {KEY_NAME} 和 Places API (New) 是否已啟用。") from error
    except (URLError, TimeoutError, ValueError) as error:
        raise PlacesError("目前連不上 Google 地圖，請稍後再試。") from error


def google_shops(answer, wanted):
    shops = []
    for place in answer.get("places", []):
        if place.get("businessStatus") == "CLOSED_PERMANENTLY":
            continue
        location = place.get("location") or {}
        rating = place.get("rating")
        # Shops without any rating pass Google's filter in some areas; the page promises 「幾分以上」.
        if wanted["min_rating"] and (rating is None or rating < wanted["min_rating"]):
            continue
        shop = {"name": (place.get("displayName") or {}).get("text", ""), "address": place.get("formattedAddress", ""),
                "lat": location.get("latitude"), "lng": location.get("longitude"), "rating": rating,
                "reviews": place.get("userRatingCount", 0), "phone": place.get("nationalPhoneNumber"),
                "open": (place.get("currentOpeningHours") or {}).get("openNow"), "url": place.get("googleMapsUri")}
        if wanted["near"] and shop["lat"] is not None:
            lat, lng, radius = wanted["near"]
            if distance_km(lat, lng, shop["lat"], shop["lng"]) > radius:
                continue
        shops.append(shop)
    return shops


def search(data, recipes, key, fetch=fetch_google):
    if not key:
        raise PlacesError(f"還沒有設定 {KEY_NAME}，無法查 Google 評分。")
    wanted = read_request(data, recipes)
    # One query per city: a region is asked city by city, and the answers take turns in the list.
    bodies = [google_body(wanted, city) for city in wanted["cities"]] or [google_body(wanted)]
    with ThreadPoolExecutor(len(bodies)) as pool:
        lists = list(pool.map(lambda body: google_shops(fetch(body, key), wanted), bodies))
    shops, seen = [], set()
    for shop in (shop for turn in zip_longest(*lists) for shop in turn if shop):
        same = (shop["name"], shop["address"])
        if same not in seen:
            seen.add(same)
            shops.append(shop)
    return {"source": "google", "shops": shops}
