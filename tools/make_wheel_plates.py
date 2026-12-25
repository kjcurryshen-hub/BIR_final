# Cut the round plates of the homepage's wheel out of the main dish photos: web/images/wheel/<recipe id>.webp.
#
#   py tools/make_wheel_plates.py
#
# catalog.WHEEL lists the dishes. Each entry of PLATES is the box around the plate or bowl, as fractions of the photo (left, top, right, bottom).
# A plate seen at an angle is an oval in the photo; it is stretched to a circle. The photo and its credit stay those
# of data/catalog.json, so after changing a main photo its box has to be measured again.

import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from catalog import WEB, WHEEL, load_catalog  # noqa: E402

SIZE = 640
PLATES = {
    "beef-noodles": (0.17, 0.0, 1.0, 0.955),
    "douhua": (0.16, 0.055, 0.808, 0.905),
    "mian-xian-pig-intestine": (0.02, 0.013, 0.993, 0.987),
    "stinky-tofu": (0.0, 0.0, 0.925, 0.99),
    "mango-shaved-ice": (0.123, 0.075, 0.936, 0.955),
    "beef-soup-tainan": (0.3, 0.165, 0.995, 0.868),
    "drunken-chicken": (0.042, 0.045, 0.96, 0.95),
    "sweet-potato-balls": (0.2, 0.18, 0.918, 0.873),
    "milkfish-belly-congee": (0.12, 0.035, 0.9, 0.973),
    "shuijiao": (0.147, 0.09, 0.838, 0.888),
    "mixed-noodles-oil": (0.057, 0.066, 0.922, 0.94),
    "hakka-stir-fry": (0.0, 0.058, 1.0, 0.975),
    "chiayi-turkey-rice": (0.155, 0.13, 1.0, 0.905),
    "century-egg-tofu": (0.115, 0.115, 0.868, 0.91),
    "tomato-egg": (0.075, 0.093, 0.915, 0.915),
    "mi-tai-mu": (0.0, 0.0, 1.0, 1.0),
}


def cut(photo, box):
    width, height = photo.size
    left, top, right, bottom = box
    plate = photo.crop((round(left * width), round(top * height), round(right * width), round(bottom * height)))
    plate = plate.resize((SIZE, SIZE), Image.LANCZOS)
    mask = Image.new("L", (SIZE * 2, SIZE * 2), 0)
    ImageDraw.Draw(mask).ellipse((4, 4, SIZE * 2 - 5, SIZE * 2 - 5), fill=255)
    plate.putalpha(mask.resize((SIZE, SIZE), Image.LANCZOS))
    return plate


def main():
    recipes = {recipe["id"]: recipe for recipe in load_catalog()["recipes"]}
    folder = WEB / "images" / "wheel"
    folder.mkdir(parents=True, exist_ok=True)
    for recipe_id, box in ((recipe_id, PLATES[recipe_id]) for recipe_id in WHEEL):
        with Image.open(WEB / recipes[recipe_id]["image"]) as photo:
            cut(photo.convert("RGB"), box).save(folder / f"{recipe_id}.webp", quality=86, method=6)
    print(f"已產生 {len(WHEEL)} 個盤子：{folder.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
