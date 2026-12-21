"""Evaluate retrieval quality with P@1, Recall@3, MRR and nDCG@3, plus ablations.

    python evaluate.py                 # 全部查詢與消融實驗
    python evaluate.py --report eval_report.md

Image queries come from three places:
  1. "image"/"hybrid" entries in data/eval_queries.json.
  2. Augmented copies of every catalog photo (crop, flip, colour, rotation). These test robustness,
     not generalisation, because the original photo is in the index.
  3. Your own photos in eval_photos/<recipe id>/*.jpg|png|webp. These are the honest test: photos
     the index has never seen. Add a few per dish before reporting numbers.
"""

import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps

from catalog import DATA, ROOT, WEB, load_catalog

K = 3
OWN_PHOTOS = ROOT / "eval_photos"
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}


def metrics(ranked, relevant, k=K):
    """Binary-relevance metrics for one ranked list of ids."""
    relevant = set(relevant)
    hits = [1 if item in relevant else 0 for item in ranked]
    first = next((i for i, hit in enumerate(hits) if hit), None)
    dcg = sum(hit / math.log2(i + 2) for i, hit in enumerate(hits[:k]))
    ideal = sum(1 / math.log2(i + 2) for i in range(min(k, len(relevant))))
    return {
        "P@1": float(bool(hits[:1] and hits[0])),
        f"R@{k}": sum(hits[:k]) / len(relevant) if relevant else 0.0,
        "MRR": 0.0 if first is None else 1 / (first + 1),
        f"nDCG@{k}": dcg / ideal if ideal else 0.0,
    }


def average(rows):
    if not rows:
        return {}
    return {key: sum(row[key] for row in rows) / len(rows) for key in rows[0]}


def augmentations(photo):
    width, height = photo.size
    return {
        "中央裁切 70%": photo.crop((int(width * .15), int(height * .15), int(width * .85), int(height * .85))),
        "水平翻轉": ImageOps.mirror(photo),
        "偏暗偏黃": ImageEnhance.Color(ImageEnhance.Brightness(photo).enhance(.7)).enhance(1.4),
        "旋轉 12°": photo.rotate(12, expand=True, fillcolor=(255, 255, 255)),
        "縮小成 160px": photo.resize((160, max(1, round(160 * height / width)))),
    }


def image_queries(recipes):
    from retrieval import read_photo

    queries = []
    for recipe in recipes:
        if not recipe.get("image"):
            continue
        photo = read_photo(WEB / recipe["image"])
        for name, image in augmentations(photo).items():
            queries.append({"kind": "augmented", "label": f"{recipe['title']}・{name}", "photo": image, "relevant": [recipe["id"]]})
        folder = OWN_PHOTOS / recipe["id"]
        if folder.is_dir():
            for file in sorted(folder.iterdir()):
                if file.suffix.lower() in IMAGE_SUFFIXES:
                    queries.append({"kind": "own", "label": f"{recipe['title']}・{file.name}", "photo": read_photo(file), "relevant": [recipe["id"]]})
    return queries


def ids(response):
    return [result["id"] for result in response["results"]]


def run(index, recipes, queries):
    from retrieval import read_photo

    def photo_of(entry):
        return read_photo(WEB / entry["photo"]) if entry.get("photo") else None

    text = [q for q in queries if q["mode"] == "text"]
    hybrid = [q for q in queries if q["mode"] == "hybrid"]
    groups = {}

    for target in ("recipe", "photo"):
        subset = [q for q in text if q.get("target", "recipe") == target]
        if not subset:
            continue
        name = "文字→食譜" if target == "recipe" else "文字→照片"
        variants = {"完整系統": {}}
        if target == "recipe":
            variants = {
                "只用 CLIP 向量": {"use_bonus": False, "use_conditions": False},
                "＋菜名／食材加分": {"use_bonus": True, "use_conditions": False},
                "＋條件篩選（完整系統）": {"use_bonus": True, "use_conditions": True},
            }
        for variant, options in variants.items():
            rows, misses = [], []
            for q in subset:
                ranked = ids(index.search("text", target, q["query"], None, **options))
                rows.append(metrics(ranked, q["relevant"]))
                if rows[-1]["P@1"] == 0:
                    misses.append(f"{q['query']} → {ranked[:3]}")
            groups[f"{name}｜{variant}"] = (average(rows), len(rows), misses)

    images = image_queries(recipes)
    for entry in queries:
        if entry["mode"] == "image":
            images.append({"kind": "listed", "label": entry["photo"], "photo": photo_of(entry), "relevant": entry["relevant"]})
    for kind, label in (("augmented", "圖片→食譜｜資料增強"), ("own", "圖片→食譜｜自己的照片"), ("listed", "圖片→食譜｜查詢檔")):
        subset = [q for q in images if q["kind"] == kind]
        if subset:
            rows, misses = [], []
            for q in subset:
                ranked = ids(index.search("image", "recipe", "", q["photo"]))
                rows.append(metrics(ranked, q["relevant"]))
                if rows[-1]["P@1"] == 0:
                    misses.append(f"{q['label']} → {ranked[:3]}")
            groups[label] = (average(rows), len(rows), misses)

    if hybrid:
        for variant, weight in (("只看文字", 1.0), ("只看圖片", 0.0), ("RRF 各半（完整系統）", 0.5)):
            rows, misses = [], []
            for q in hybrid:
                ranked = ids(index.search("hybrid", "recipe", q["query"], photo_of(q), text_weight=weight))
                rows.append(metrics(ranked, q["relevant"]))
                if rows[-1]["P@1"] == 0:
                    misses.append(f"{q['query']} → {ranked[:3]}")
            groups[f"圖文→食譜｜{variant}"] = (average(rows), len(rows), misses)
    return groups


def to_markdown(groups):
    keys = ["P@1", f"R@{K}", "MRR", f"nDCG@{K}"]
    lines = ["| 實驗 | 查詢數 | " + " | ".join(keys) + " |", "| --- | ---: | " + " | ".join("---:" for _ in keys) + " |"]
    for name, (scores, count, _) in groups.items():
        lines.append(f"| {name} | {count} | " + " | ".join(f"{scores[key]:.3f}" for key in keys) + " |")
    misses = [(name, miss) for name, (_, _, items) in groups.items() for miss in items]
    if misses:
        lines += ["", "第一名沒有命中的查詢：", ""]
        lines += [f"- {name}：{miss}" for name, miss in misses]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="評估台灣小吃圖鑑的檢索品質")
    parser.add_argument("--queries", type=Path, default=DATA / "eval_queries.json")
    parser.add_argument("--device", choices=("cpu", "cuda"))
    parser.add_argument("--report", type=Path, help="另存 Markdown 報表")
    args = parser.parse_args()

    from retrieval import ClipIndex

    catalog = load_catalog()
    queries = json.loads(args.queries.read_text(encoding="utf-8"))["queries"]
    index = ClipIndex(catalog["recipes"], device=args.device)
    report = to_markdown(run(index, catalog["recipes"], queries))
    print(report)
    if args.report:
        args.report.write_text(report + "\n", encoding="utf-8")
        print(f"\n已寫入 {args.report.resolve()}")


if __name__ == "__main__":
    main()
