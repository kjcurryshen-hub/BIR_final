# How complete the recipe collection is: photos per source and the number of 「完整料理」.
#
#   py tools/coverage_report.py                              # print the report
#   py tools/coverage_report.py --output docs/coverage_report.md
#
# A dish is complete (完整料理) when it has
#   - at least MIN_PHOTOS photos the search can use (the report also counts the looser LOOSE_MIN_PHOTOS) (Wikimedia, own and dataset index photos; test photos in
#     eval_photos/ do not count),
#   - a weight in grams for every ingredient, and
#   - a TFDA nutrient entry with all four values for every ingredient (and for every finished-dish sample).

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from catalog import DATA, MACROS, load_catalog  # noqa: E402

MIN_PHOTOS = 5
LOOSE_MIN_PHOTOS = 3
TARGET = 100
EVAL = ROOT / "eval_photos"
SOURCE_LABELS = {"wikimedia": "Wikimedia", "openverse": "Openverse", "openimages": "Open Images", "opendata": "政府開放資料", "own": "自己拍"}


def source_name(photo):
    return photo["dataset"] if photo["source_type"] == "dataset" else SOURCE_LABELS.get(photo["source_type"], photo["source_type"])


def grams_complete(recipe):
    return all(isinstance(item.get("grams"), (int, float)) and item["grams"] > 0 for item in recipe["ingredients"])


def nutrients_complete(recipe, nutrients):
    ids = [item["nutrient_id"] for item in recipe["ingredients"]]
    ids += [part["nutrient_id"] for part in (recipe.get("nutrition_reference") or {}).get("items", [])]
    return all(nutrient_id in nutrients
               and all(isinstance(nutrients[nutrient_id].get("per_100g", {}).get(key), (int, float)) for key in MACROS)
               for nutrient_id in ids)


def eval_counts(folder=EVAL):
    # {source: number of test photos} from the file names apply writes (<dataset>-...) and own_ photos.
    counts = {}
    if not folder.is_dir():
        return counts
    for file in folder.rglob("*"):
        if not file.is_file():
            continue
        if file.name.startswith("own_"):
            source = "自己拍"
        else:
            source = next((name for name in ("tw-dataset-2024", "food101") if file.name.startswith(name + "-")), "其他")
        kind = "未知食物" if file.parent.name == "_unknown" else "料理"
        counts[(source, kind)] = counts.get((source, kind), 0) + 1
    return counts


def coverage(recipes, nutrients):
    rows = []
    for recipe in recipes:
        photos = recipe.get("photos", [])
        rows.append({
            "id": recipe["id"], "title": recipe["title"], "photos": len(photos),
            "by_source": {name: sum(1 for photo in photos if source_name(photo) == name)
                          for name in {source_name(photo) for photo in photos}},
            "main": source_name(photos[0]) if photos else None,
            "grams": grams_complete(recipe), "nutrients": nutrients_complete(recipe, nutrients),
        })
    for row in rows:
        row["complete"] = row["photos"] >= MIN_PHOTOS and row["grams"] and row["nutrients"]
        row["complete_loose"] = row["photos"] >= LOOSE_MIN_PHOTOS and row["grams"] and row["nutrients"]
    return rows


def report_markdown(rows, tests):
    sources = sorted({name for row in rows for name in row["by_source"]},
                     key=lambda name: (name not in SOURCE_LABELS.values(), name))
    complete = [row for row in rows if row["complete"]]
    lines = [
        "# 料理完整度", "",
        f"完整料理：照片 ≥ {MIN_PHOTOS} 張（索引用的 Wikimedia、自己拍、資料集照片，不含 eval_photos/ 的測試照片）、"
        "每樣食材都有克數、每樣食材都對應到食藥署營養資料。", "",
        "## 照片來源", "",
        "| 來源 | 照片數 | 有這個來源照片的菜 | 當主照片的菜 |", "| --- | ---: | ---: | ---: |",
    ]
    for name in sources:
        lines.append(f"| {name} | {sum(row['by_source'].get(name, 0) for row in rows)} | "
                     f"{sum(1 for row in rows if row['by_source'].get(name))} | {sum(1 for row in rows if row['main'] == name)} |")
    lines.append(f"| 合計 | {sum(row['photos'] for row in rows)} | {sum(1 for row in rows if row['photos'])} | "
                 f"{sum(1 for row in rows if row['main'])} |")
    if tests:
        lines += ["", "## 測試照片（eval_photos/）", "", "| 來源 | 料理 | 未知食物 |", "| --- | ---: | ---: |"]
        for source in sorted({source for source, _ in tests}):
            lines.append(f"| {source} | {tests.get((source, '料理'), 0)} | {tests.get((source, '未知食物'), 0)} |")
    lines += [
        "", "## 完整料理", "",
        f"- 共 {len(rows)} 道。照片 ≥ {MIN_PHOTOS} 張：{sum(1 for row in rows if row['photos'] >= MIN_PHOTOS)} 道；"
        f"食材克數齊全：{sum(1 for row in rows if row['grams'])} 道；營養對應齊全：{sum(1 for row in rows if row['nutrients'])} 道。",
        f"- **完整料理 {len(complete)} 道**，離 {TARGET} 道還差 {max(0, TARGET - len(complete))} 道。",
        f"- 比較：照片標準放寬成 ≥ {LOOSE_MIN_PHOTOS} 張時，完整料理 {sum(1 for row in rows if row['complete_loose'])} 道，"
        f"離 {TARGET} 道還差 {max(0, TARGET - sum(1 for row in rows if row['complete_loose']))} 道。",
    ]
    near = sorted((row for row in rows if 0 < row["photos"] < MIN_PHOTOS), key=lambda row: -row["photos"])
    empty = [row for row in rows if not row["photos"]]
    if near or empty:
        lines += ["", f"### 還缺照片的菜（{len(near) + len(empty)} 道，照片不到 {MIN_PHOTOS} 張）", "",
                  f"之後可以再執行 py tools/fetch_photos.py --per-dish {MIN_PHOTOS} --clip --search-tries 3 補照片，"
                  f"或把自己拍的照片放進 web/images/own/<食譜 id>/。"]
    if near:
        lines += ["", f"#### 有照片但不到 {MIN_PHOTOS} 張（{len(near)} 道）", ""]
        lines.append("、".join(f"{row['title']} {row['photos']} 張" for row in near))
    if empty:
        lines += ["", f"#### 還沒有照片（{len(empty)} 道）", ""]
        lines.append("、".join(f"{row['title']}（{row['id']}）" for row in empty))
    broken = [row for row in rows if not (row["grams"] and row["nutrients"])]
    if broken:
        lines += ["", f"### 食材克數或營養對應不齊全（{len(broken)} 道）", ""]
        lines += [f"- {row['title']}（{row['id']}）：" + "、".join(
            text for ok, text in ((row["grams"], "缺克數"), (row["nutrients"], "缺營養對應")) if not ok) for row in broken]
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="統計照片來源與完整料理數量")
    parser.add_argument("--output", type=Path, help="另存 Markdown 報告")
    args = parser.parse_args(argv)
    catalog = load_catalog()
    nutrients = json.loads((DATA / "nutrients.json").read_text(encoding="utf-8"))
    text = report_markdown(coverage(catalog["recipes"], nutrients), eval_counts())
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    # A console or redirected output that cannot show a character (≥) prints ? instead of failing.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    print(text)
    if args.output:
        print(f"已寫入 {args.output.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
