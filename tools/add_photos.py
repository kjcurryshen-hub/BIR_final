# Add dish photos that a person looked at one by one, with their author and license.
#
#   py tools/add_photos.py folder                   # folder/photos.csv and the picture files next to it
#   py tools/add_photos.py folder --dry-run         # only show what would be added
#
# photos.csv has one row per photo: recipe_id, file (inside the folder), source_type, source_file (name of the photo at
# its source), url (page of the photo or the dataset), credit, license, license_url. source_type is one of
#   wikimedia   Wikimedia Commons
#   openverse   freely licensed photos found with Openverse (mostly Flickr)
#   openimages  photos of the Open Images data set (Flickr photos with a CC BY license)
#   opendata    government open data, e.g. the restaurant photos of the Tourism Administration
#   own         photos the team took (only recipe_id and file are needed)
#
# A photo is saved as web/images/dishes/<recipe id>/<hash>.webp (longest side 720 px, not cropped) and recorded in
# data/catalog.json. A photo is skipped, with the reason, when
#   - the dish does not exist, or the author, the license or the address is missing,
#   - the license forbids changes (CC BY-ND): the site shows the photos cropped,
#   - it is listed in data/photo_exclude.txt or data/photo_quarantine.txt,
#   - it is smaller than 240 px,
#   - it is the same picture as a photo of the site or as a test photo in eval_photos/ (perceptual hash). A test photo
#     in the index would make the evaluation look better than it is.
# The hash needs the package imagehash (requirements-datasets.txt).

import argparse
import csv
import hashlib
import re
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import json  # noqa: E402

import catalog  # noqa: E402
from catalog import read_quarantine, write_catalog_json  # noqa: E402
from tools.import_dataset import DUPLICATE_BITS, EVAL, EXCLUDE, READ_ERRORS, existing_photos, phash, read_exclusions  # noqa: E402

COLUMNS = ("recipe_id", "file", "source_type", "source_file", "url", "credit", "license", "license_url")
SOURCES = ("wikimedia", "openverse", "openimages", "opendata", "own")
MAX_SIDE = 720
MIN_SIDE = 240
NO_CHANGES = re.compile(r"(^|[\s-])ND([\s-]|$)|NoDeriv", re.IGNORECASE)


def read_rows(folder):
    with open(folder / "photos.csv", encoding="utf-8-sig", newline="") as file:
        return [{key: (row.get(key) or "").strip() for key in COLUMNS} for row in csv.DictReader(file)]


def problem(row, folder, recipe_ids, switched_off):
    # Why a row cannot be used, or "".
    if row["recipe_id"] not in recipe_ids:
        return "沒有這道菜"
    if row["source_type"] not in SOURCES:
        return "來源類型不對"
    if row["source_type"] != "own" and not all(row[key] for key in ("source_file", "url", "credit", "license")):
        return "缺少作者、授權或網址"
    if NO_CHANGES.search(row["license"]):
        return "授權不允許改作"
    if f"{row['source_type']}/{row['recipe_id']}/{row['source_file']}" in switched_off:
        return "在排除或停用清單裡"
    path = (folder / row["file"]).resolve()
    if folder.resolve() not in path.parents or not path.is_file():
        return "找不到檔案"
    return ""


def known_hashes(web, eval_dir, hasher):
    # [(hash, where it is)] of the photos already on the site and of the test photos.
    known = []
    for folder, place in ((web / "images", "和網站的照片重複"), (eval_dir, "和測試照片重複")):
        for path in existing_photos(folder) if folder.is_dir() else ():
            try:
                known.append((hasher(path), place))
            except READ_ERRORS:
                continue
    return known


def save_photo(source, target):
    with Image.open(source) as image:
        photo = ImageOps.exif_transpose(image).convert("RGB")
    photo.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    target.parent.mkdir(parents=True, exist_ok=True)
    photo.save(target, "WEBP", quality=80, method=6)


def add_photos(folder, data, web, eval_dir, switched_off, hasher=phash, dry_run=False, out=sys.stdout):
    # Adds the photos of folder/photos.csv to the recipes of `data` (the content of catalog.json).
    # Returns {"added": {recipe id: number}, "skipped": [(row, reason)]}.
    recipes = {recipe["id"]: recipe for recipe in data["recipes"]}
    known = known_hashes(web, eval_dir, hasher)
    added, skipped = {}, []
    for row in read_rows(folder):
        reason = problem(row, folder, recipes, switched_off)
        path = folder / row["file"]
        if not reason:
            try:
                with Image.open(path) as image:
                    small = min(image.size) < MIN_SIDE
                value = hasher(path)
            except READ_ERRORS:
                reason = "無法讀取"
            else:
                same = next((place for other, place in known if bin(value ^ other).count("1") <= DUPLICATE_BITS), "")
                reason = "照片太小" if small else same
        if reason:
            skipped.append((row, reason))
            print(f"略過 {row['recipe_id']} {row['source_file'] or row['file']}：{reason}", file=out)
            continue
        known.append((value, "清單裡重複的照片"))
        recipe = recipes[row["recipe_id"]]
        key = f"{row['source_type']}/{row['source_file'] or row['file']}"
        image = f"images/dishes/{recipe['id']}/{hashlib.sha1(key.encode('utf-8')).hexdigest()[:12]}.webp"
        record = {"image": image, "source_type": row["source_type"], "dataset": None}
        if row["source_type"] == "own":
            record["license"] = "本專案自行拍攝"
        else:
            record.update({"url": row["url"], "credit": row["credit"], "license": row["license"],
                           "license_url": row["license_url"], "file": row["source_file"]})
        if not dry_run:
            save_photo(path, web / image)
            photos = recipe.setdefault("photos", [])
            photos[:] = [photo for photo in photos if photo["image"] != image] + [record]
        added[recipe["id"]] = added.get(recipe["id"], 0) + 1
    print(f"加入 {sum(added.values())} 張照片（{len(added)} 道菜），略過 {len(skipped)} 張。", file=out)
    return {"added": added, "skipped": skipped}


def main(argv=None):
    parser = argparse.ArgumentParser(description="加入逐張看過的料理照片")
    parser.add_argument("folder", type=Path, help="放 photos.csv 和照片的資料夾")
    parser.add_argument("--dry-run", action="store_true", help="只列出結果，不寫入")
    args = parser.parse_args(argv)
    if not (args.folder / "photos.csv").is_file():
        parser.error(f"找不到 {args.folder / 'photos.csv'}")
    path = catalog.DATA / "catalog.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    switched_off = read_exclusions(EXCLUDE) | set(read_quarantine())
    result = add_photos(args.folder, data, catalog.WEB, EVAL, switched_off, dry_run=args.dry_run)
    if result["added"] and not args.dry_run:
        write_catalog_json(path, data)
        print("已更新 data/catalog.json；重新執行 py app.py 會把新照片加進搜尋索引。")


if __name__ == "__main__":
    main()
