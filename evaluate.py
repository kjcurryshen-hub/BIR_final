# Evaluate retrieval quality.
#
#   py evaluate.py                                  # default model (config.json): all experiments below
#   py evaluate.py --model chinese-clip             # another model
#   py evaluate.py --compare-models                 # openai-clip vs chinese-clip (Simplified and Traditional text)
#   py evaluate.py --sweep                          # accuracy and rejection rate for a range of 「無法確定」 thresholds
#   py evaluate.py --text                           # only the text search: the 227 judged queries of data/search_queries.json
#   py evaluate.py --chat                           # only the intent accuracy of chat.py (data/chat_cases.json)
#   py evaluate.py --plate                          # only the bento photos of the chat page (data/plate_photos.json)
#   py evaluate.py --phone                          # also the test photos as a phone may take them (dark, blurred, too far…)
#   py evaluate.py --compare-models --sweep --phone --chat --plate --report eval_report.md   # everything, written to a report
#   py evaluate.py --compare-models --limit-per-dish 2                       # quick run: 2 test photos per dish
#
# Image queries:
#   main     eval_photos/<recipe id>/*  photos that are not in the index (dataset test photos from
#            tools/import_dataset.py apply and your own photos). own_* photos are also scored as their own group.
#   unknown  eval_photos/_unknown/*     food we do not have: the system should answer 「無法確定」 or name the food
#            (data/unknown_labels.json). These photos are only scored: they never choose a threshold or a label.
#   holdout  data/external/raw/food101/<class>/ for HOLDOUT_CLASSES, food that is neither in the database nor in
#            data/unknown_labels.json: how well the rejection works for food nobody listed.
#   checked  the part of `main` whose label was confirmed by eye (data/photo_visual_check.csv, data/eval_labels.txt): the
#            datasets hold photos of shops, people and other dishes under a dish name, which no system can answer. Left out
#            of the report when that is all of `main`.
#   sanity   the main photo of every dish, changed in one of five ways (crop, flip, colour, rotation, small). The
#            original photo is in the index, so this only checks robustness, not generalisation ("sanity check").
#   phone    the checked photos changed like problems of a phone photo, with and without the closer middle view.
# Text queries (data/search_queries.json): 227 sentences, each with every dish that fits it. "dev" queries were used to
# set the weights in retrieval.py, "test" queries were only scored.
# A model that cannot be downloaded or loaded is skipped and noted in the report.

import argparse
import csv
import datetime
import gc
import hashlib
import json
import re
import math
import sys
import time
from collections import Counter
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

from catalog import DATA, ROOT, load_catalog, load_side_dishes, photo_file
from tools.download_datasets import read_photo_list

K = 3
TOP_K = (1, 3, 5)
COLUMNS = ["Top-1", "Top-3", "Top-5", "P@1", "MRR", f"nDCG@{K}"]
EVAL_PHOTOS = ROOT / "eval_photos"
UNKNOWN_FOLDER = "_unknown"
OWN_PREFIX = "own_"
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}
FALSE_REJECT_TARGET = 0.10
# (model, Simplified text) pairs compared by --compare-models.
VARIANTS = (("openai-clip", True), ("chinese-clip", True), ("chinese-clip", False), ("chinese-clip-large", False),
            ("chinese-clip-mix", False))
MAX_MISSES = 40
# Food-101 classes with no dish in the database and no entry in data/unknown_labels.json (role=skip in
# data/dataset_mapping.csv), the first HOLDOUT_PER_CLASS photos by file name of each.
RAW_FOOD101 = DATA / "external" / "raw" / "food101"
HOLDOUT_CLASSES = ("baklava", "beef_carpaccio", "beet_salad", "bread_pudding", "bruschetta", "cannoli", "ceviche",
                   "cheese_plate", "crab_cakes", "croque_madame", "deviled_eggs", "falafel", "foie_gras", "gnocchi",
                   "huevos_rancheros", "lobster_bisque", "ravioli", "scallops", "shrimp_and_grits", "tuna_tartare")
HOLDOUT_PER_CLASS = 3
EXCLUDE = DATA / "photo_exclude.txt"
EVAL_LABELS = DATA / "eval_labels.txt"
SEARCH_QUERIES = DATA / "search_queries.json"
VISUAL_CHECK = DATA / "photo_visual_check.csv"
IMPORTED = DATA / "external" / "imported.json"
CHECKED_GROUP = "圖片→食譜｜標籤經人工確認正確的測試照片"
ALL_GROUP = "圖片→食譜｜eval_photos 全部獨立照片"
QUERY_KINDS = {"item": "描述一道菜", "set": "多個條件、多個答案"}
QUERY_PARTS = {"dev": "調整用", "test": "只拿來測試"}
SUMMARY_RE = re.compile(r"<!-- eval-summary (\{.*\}) -->")


# ---------- metrics ----------

def metrics(ranked, relevant, k=K):
    # Binary-relevance metrics for one ranked list of ids (P@1, Recall@k, MRR, nDCG@k).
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


def ranking_metrics(ranked, relevant):
    # Top-1/3/5 (a relevant dish within the first k), P@1, MRR and nDCG@3 for one ranked list of ids.
    relevant = set(relevant)
    hits = [item in relevant for item in ranked]
    first = next((i for i, hit in enumerate(hits) if hit), None)
    dcg = sum(1 / math.log2(i + 2) for i, hit in enumerate(hits[:K]) if hit)
    ideal = sum(1 / math.log2(i + 2) for i in range(min(K, len(relevant))))
    row = {f"Top-{k}": float(any(hits[:k])) for k in TOP_K}
    row["P@1"] = float(bool(hits) and hits[0])
    row["MRR"] = 0.0 if first is None else 1 / (first + 1)
    row[f"nDCG@{K}"] = dcg / ideal if ideal else 0.0
    return row


def average(rows):
    if not rows:
        return {}
    return {key: sum(row[key] for row in rows) / len(rows) for key in rows[0]}


def ids(response):
    return [result["id"] for result in response["results"]]


# ---------- queries ----------

def eval_photos(folder=EVAL_PHOTOS, recipe_ids=None, limit=None):
    # (known, unknown, ignored folders). known: photos of our dishes; unknown: eval_photos/_unknown/.
    # limit: at most this many photos per dish and per unknown class (the first ones by file name).
    known, unknown, ignored = [], [], []
    if not folder.is_dir():
        return known, unknown, ignored
    for sub in sorted(folder.iterdir()):
        if not sub.is_dir():
            continue
        files = [file for file in sorted(sub.iterdir()) if file.suffix.lower() in IMAGE_SUFFIXES]
        if sub.name == UNKNOWN_FOLDER:
            if limit:
                classes = {}
                for file in files:
                    classes.setdefault(file.stem.rsplit("-", 1)[0], []).append(file)
                files = sorted(file for group in classes.values() for file in group[:limit])
            unknown += [{"label": file.name, "path": file, "own": file.name.startswith(OWN_PREFIX)} for file in files]
        elif recipe_ids is not None and sub.name not in recipe_ids:
            ignored.append(sub.name)
        else:
            known += [{"label": f"{sub.name}/{file.name}", "path": file, "relevant": [sub.name],
                       "own": file.name.startswith(OWN_PREFIX)} for file in files[:limit]]
    return known, unknown, ignored


def checked_labels(check=None, imported=None, corrected=None):
    # {photo below eval_photos/: True when its label was confirmed by eye}; empty without the two files. A photo of
    # data/eval_labels.txt is right below the dish named there.
    check, imported = check or VISUAL_CHECK, imported or IMPORTED
    corrected = read_photo_list(corrected or EVAL_LABELS)
    if not (check.is_file() and imported.is_file()):
        return {}
    with check.open(encoding="utf-8-sig", newline="") as file:
        right = {row["照片"]: row["看圖結果"] == "正確" for row in csv.DictReader(file)}
    sources = json.loads(imported.read_text(encoding="utf-8")).get("sources", {})
    return {name.removeprefix("eval/"): name.split("/")[1] == corrected[source] if source in corrected else right[source]
            for name, source in sources.items() if name.startswith("eval/") and source in right}


def holdout_photos(folder=None, per_class=HOLDOUT_PER_CLASS):
    folder = folder or RAW_FOOD101
    photos = []
    for name in HOLDOUT_CLASSES:
        sub = folder / name
        if sub.is_dir():
            files = [file for file in sorted(sub.iterdir()) if file.suffix.lower() in IMAGE_SUFFIXES][:per_class]
            photos += [{"label": f"food101-{name}-{file.name}", "path": file, "own": False} for file in files]
    return photos


def augmentations(photo):
    width, height = photo.size
    return {
        "中央裁切 70%": photo.crop((int(width * .15), int(height * .15), int(width * .85), int(height * .85))),
        "水平翻轉": ImageOps.mirror(photo),
        "偏暗偏黃": ImageEnhance.Color(ImageEnhance.Brightness(photo).enhance(.7)).enhance(1.4),
        "旋轉 12°": photo.rotate(12, expand=True, fillcolor=(255, 255, 255)),
        "縮小成 160px": photo.resize((160, max(1, round(160 * height / width)))),
    }


def sanity_queries(recipes):
    from retrieval import read_photo
    queries = []
    for number, recipe in enumerate(recipe for recipe in recipes if recipe.get("image")):
        changed = list(augmentations(read_photo(photo_file(recipe["image"]))).items())
        name, image = changed[number % len(changed)]
        queries.append({"label": f"{recipe['title']}・{name}", "photo": image, "relevant": [recipe["id"]]})
    return queries


def phone_photos(photo):
    # The photo as a phone may take it.
    width, height = photo.size
    table = Image.new("RGB", (int(width * 1.6), int(height * 1.6)), (139, 115, 90))
    table.paste(photo, (int(width * .3), int(height * .3)))
    small = photo.copy()
    small.thumbnail((480, 480))
    stored = BytesIO()
    small.save(stored, "JPEG", quality=30)
    warm = np.asarray(photo, dtype=np.float32) * np.array([1.15, .95, .65], dtype=np.float32)
    return {
        "原圖": photo,
        "偏暗（亮度 45%）": ImageEnhance.Brightness(photo).enhance(.45),
        "黃光": Image.fromarray(warm.clip(0, 255).astype(np.uint8)),
        "模糊": photo.filter(ImageFilter.GaussianBlur(max(photo.size) / 200)),
        "縮到 480 px、低畫質 JPEG": Image.open(stored).convert("RGB"),
        "歪 20 度": photo.rotate(20, fillcolor=(120, 110, 100)),
        "拍太遠（菜占畫面 40%）": table,
    }


def run_phone(index, known):
    # {(problem, variant): average scores}: only the whole photo, and the whole photo with its middle (see
    # retrieval.photo_views).
    from retrieval import read_photo
    rows = {}
    for query in known:
        for name, photo in phone_photos(read_photo(query["path"])).items():
            vectors = index.encode_query(photo)
            for variant, used in (("只看整張", vectors[:1]), ("整張＋中間（完整系統）", vectors)):
                order = np.argsort(-index.rank_views(used)[0], kind="stable")
                rows.setdefault((name, variant), []).append(ranking_metrics([index.ids[number] for number in order],
                                                                            query["relevant"]))
    return {key: average(items) for key, items in rows.items()}, len(known)


def phone_section(label, groups, count):
    lines = [f"## 手機照片的常見狀況（{label}）", "",
             f"{count} 張標籤正確的測試照片，用程式改成手機照片常見的狀況再搜尋一次。「拍太遠」是在照片四周補上桌面顏色，"
             "不是真的重拍，所以只能看趨勢。", "",
             "| 狀況 | 只看整張：Top-1 | Top-3 | Top-5 | 整張＋中間：Top-1 | Top-3 | Top-5 |", "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for name in dict.fromkeys(name for name, _ in groups):
        cells = [percent(row[f"Top-{k}"]) for (problem, _), row in groups.items() if problem == name for k in TOP_K]
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
    return lines


# ---------- running ----------

def run_images(index, queries):
    # One image search per query: the ranking, the best similarity (for 「無法確定」) and the time it took.
    from retrieval import read_photo
    rows = []
    for query in queries:
        photo = query["photo"] if "photo" in query else read_photo(query["path"])
        start = time.perf_counter()
        response = index.search("image", "recipe", "", photo, everything=True)
        seconds = time.perf_counter() - start
        ranked = ids(response)
        unknown = response.get("unknown") or {}
        row = {"label": query["label"], "own": query.get("own", False), "ranked": ranked[:5], "seconds": seconds,
               "shown": ranked[:response["shown"]],
               "top": response["best_photo"],
               "unknown": unknown.get("name"), "unknown_class": unknown.get("class")}
        if query.get("relevant"):
            row["relevant"] = query["relevant"]
            row["metrics"] = ranking_metrics(ranked, query["relevant"])
        rows.append(row)
    return rows


def image_group(rows, threshold):
    scores = average([row["metrics"] for row in rows])
    scores["誤拒率"] = sum(row["top"] < threshold for row in rows) / len(rows)
    scores["ms"] = 1000 * sum(row["seconds"] for row in rows) / len(rows)
    misses = [f"{row['label']} → {row['ranked'][:3]}" for row in rows if row["metrics"]["Top-1"] == 0]
    return scores, len(rows), misses


def run_text(index, queries, ablations=True):
    # Text → recipe (with ablations), text → photo and image + text queries, as in the earlier report.
    from retrieval import read_photo
    groups = {}
    text = [query for query in queries if query["mode"] == "text"]
    for target in ("recipe", "photo"):
        subset = [query for query in text if query.get("target", "recipe") == target]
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
            if not ablations:
                variants = {key: value for key, value in variants.items() if key != "＋菜名／食材加分"}
        for variant, options in variants.items():
            rows, misses, seconds = [], [], 0.0
            for query in subset:
                start = time.perf_counter()
                ranked = ids(index.search("text", target, query["query"], None, everything=True, **options))
                seconds += time.perf_counter() - start
                rows.append(ranking_metrics(ranked, query["relevant"]))
                if rows[-1]["P@1"] == 0:
                    misses.append(f"{query['query']} → {ranked[:3]}")
            scores = average(rows)
            scores["ms"] = 1000 * seconds / len(rows)
            groups[f"{name}｜{variant}"] = (scores, len(rows), misses)
    hybrid = [query for query in queries if query["mode"] == "hybrid"]
    if hybrid and ablations:
        for variant, weight in (("只看文字", 1.0), ("只看圖片", 0.0), ("圖文相加（完整系統）", 0.5)):
            rows, misses, seconds = [], [], 0.0
            for query in hybrid:
                photo = read_photo(photo_file(query["photo"]))
                start = time.perf_counter()
                ranked = ids(index.search("hybrid", "recipe", query["query"], photo, text_weight=weight, everything=True))
                seconds += time.perf_counter() - start
                rows.append(ranking_metrics(ranked, query["relevant"]))
                if rows[-1]["P@1"] == 0:
                    misses.append(f"{query['query']} → {ranked[:3]}")
            scores = average(rows)
            scores["ms"] = 1000 * seconds / len(rows)
            groups[f"圖文→食譜｜{variant}"] = (scores, len(rows), misses)
    return groups


def hybrid_texts(recipe):
    # Short texts a person could type next to a photo of the dish: two ingredients, one ingredient, what it looks like.
    foods = (recipe.get("main_ingredients") or [item["name"] for item in recipe["ingredients"]])[:2] or [recipe["title"]]
    return {"兩種食材": f"有{'和'.join(foods)}的料理", "一種食材": f"有{foods[0]}",
            "外觀": (recipe.get("visual_terms") or [recipe["title"]])[0]}


def run_hybrid(index, recipes, known):
    # Test photos together with a short text of the same dish, for several ways to join the two.
    from retrieval import rank_fusion, read_photo, score_fusion
    variants = {"只看文字": {"text_weight": 1.0}, "只看圖片": {"text_weight": 0.0}, "名次相加（RRF）": {"fusion": rank_fusion},
                "分數相加（完整系統）": {"fusion": score_fusion}}
    by_id, rows = {recipe["id"]: recipe for recipe in recipes}, {}
    for query in known:
        vector = index.encode_query(read_photo(query["path"]))
        for kind, text in hybrid_texts(by_id[query["relevant"][0]]).items():
            for variant, options in variants.items():
                ranked = ids(index.search("hybrid", "recipe", text, vector, everything=True, **options))
                rows.setdefault(f"照片＋{kind}｜{variant}", []).append(ranking_metrics(ranked, query["relevant"]))
    return {name: (average(items), len(items), []) for name, items in rows.items()}


def run_search_queries(index, queries, ablations=True):
    # The judged sentences of data/search_queries.json: {(variant, part, kind): (P@1, P@5, MRR, dishes listed, share of
    # them that fit, share of the fitting dishes in the list, the last two with a full list, number of queries)}
    # and the test sentences whose first dish is wrong with the complete system.
    from retrieval import SEARCH_LIMIT
    variants = [("完整系統", True, {})]
    if ablations:
        variants = [("只用 CLIP 向量", False, {"use_bonus": False, "use_conditions": False}),
                    ("＋文字模型", True, {"use_bonus": False, "use_conditions": False}),
                    ("＋菜名、食材、做法與口感", True, {"use_conditions": False}),
                    ("＋條件篩選（完整系統）", True, {})]
    encoder, groups, misses = index.text_encoder, {}, []
    try:
        for name, sentences, options in variants:
            index.text_encoder = encoder if sentences else None
            for query in queries:
                relevant = set(query["relevant"])
                response = index.search("text", "recipe", query["query"], None, everything=True, **options)
                ranked = ids(response)
                first = next((place for place, item in enumerate(ranked, 1) if item in relevant), None)
                hits = len(relevant & set(ranked[:5])) / min(5, len(relevant))
                # The list on the page: how many dishes it has, how many of them fit and how many of the fitting ones it has.
                full, shown = ranked, ranked[:response["shown"]]
                found = [len(relevant & set(part)) for part in (full, shown)]
                row = (float(first == 1), hits, 1 / first if first else 0.0, len(shown), found[1] / max(1, len(shown)),
                       found[1] / min(SEARCH_LIMIT, len(relevant)), found[0] / max(1, len(full)), found[0] / min(SEARCH_LIMIT, len(relevant)))
                groups.setdefault((name, query["part"], query["kind"]), []).append(row)
                if name == variants[-1][0] and query["part"] == "test" and first != 1:
                    misses.append(f"{query['query']} → {ranked[:3]}")
    finally:
        index.text_encoder = encoder
    return {key: (*np.mean(rows, axis=0), len(rows)) for key, rows in groups.items()}, misses


def search_queries_section(label, groups, misses):
    from retrieval import MIN_RESULTS, SEARCH_LIMIT
    count = {part: sum(row[-1] for (name, key, _), row in groups.items()
                       if key == part and name == next(iter(groups))[0]) for part in QUERY_PARTS}
    lines = [f"## 文字搜尋：人工判定的測試句（{label}）", "",
             f"data/search_queries.json 共 {sum(count.values())} 句，每一句都列出所有符合的菜。"
             f"「調整用」{count['dev']} 句用來決定 retrieval.py 的加分，「只拿來測試」{count['test']} 句沒有拿來決定加分的數值，看後者才準。"
             "句子和答案都是為這個專案寫的，沒有請外部使用者判定，和真實使用者的問法可能不同。", "",
             "P@1：第一名就符合；P@5：前五名裡找到的正確菜色比例（分母是正確菜色數，最多 5）；MRR：第一個正確答案名次的倒數。", "",
             "| 設定 | 句子 | 句數 | P@1 | P@5 | MRR |", "| --- | --- | ---: | ---: | ---: | ---: |"]
    for (name, part, kind), row in groups.items():
        lines.append(f"| {name} | {QUERY_PARTS[part]}・{QUERY_KINDS[kind]} | {row[-1]} | "
                     + " | ".join(percent(value) for value in row[:3]) + " |")
    last = list(groups)[-1][0]
    lines += ["", "### 搜尋結果清單（完整系統）", "",
              f"頁面只列出夠相符的菜（retrieval.py 的 FIT_SHOWN，至少 {MIN_RESULTS} 道、最多 {SEARCH_LIMIT} 道），"
              f"和每次都列滿 {SEARCH_LIMIT} 道比較。清單準確率：列出的菜裡真的符合的比例；找到比例：符合的菜（最多算 {SEARCH_LIMIT} 道）有列出來的比例。", "",
              f"| 句子 | 平均列出 | 清單準確率 | 找到比例 | 列滿 {SEARCH_LIMIT} 道的準確率 | 列滿 {SEARCH_LIMIT} 道的找到比例 |",
              "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for (name, part, kind), row in groups.items():
        if name == last:
            lines.append(f"| {QUERY_PARTS[part]}・{QUERY_KINDS[kind]} | {row[3]:.1f} 道 | " + " | ".join(percent(value) for value in row[4:8]) + " |")
    if misses:
        lines += ["", "「只拿來測試」裡第一名不符合的句子：", ""] + [f"- {miss}" for miss in misses[:MAX_MISSES]]
    return lines


def evaluate_index(index, recipes, queries, known, unknown, *, images=True, sanity=True, ablations=True, holdout=(),
                   search_queries=(), phone=False):
    result = {"model": index.encoder.label, "name": index.model, "threshold": index.threshold, "groups": {},
              "known": [], "unknown": [], "holdout": [], "labels": len(getattr(index, "unknown_labels", [])),
              "photos": {}}
    if images:
        counts = np.bincount(index.photo_owner, minlength=len(index.ids))
        result["photos"] = {recipe_id: int(count) for recipe_id, count in zip(index.ids, counts)}
    if images and known:
        result["known"] = run_images(index, known)
        result["groups"][ALL_GROUP] = image_group(result["known"], index.threshold)
        labels = checked_labels()
        checked = [row for row in result["known"] if row["own"] or labels.get(row["label"])]
        if checked and len(checked) < len(result["known"]):
            result["groups"][CHECKED_GROUP] = image_group(checked, index.threshold)
        for source in ("tw-dataset-2024", "food101"):
            rows = [row for row in result["known"] if row["label"].split("/", 1)[1].startswith(source + "-")]
            if rows:
                result["groups"][f"圖片→食譜｜{source} 測試照片"] = image_group(rows, index.threshold)
        own = [row for row in result["known"] if row["own"]]
        if own:
            result["groups"]["圖片→食譜｜自己拍（own_）"] = image_group(own, index.threshold)
    if images and unknown:
        result["unknown"] = run_images(index, unknown)
    if images and holdout:
        result["holdout"] = run_images(index, holdout)
    result["groups"].update(run_text(index, queries, ablations))
    if images and known and ablations:
        labels = checked_labels()
        checked = [query for query in known if query["own"] or labels.get(query["label"])]
        result["groups"].update(run_hybrid(index, recipes, checked or known))
        if phone:
            result["phone"] = run_phone(index, checked or known)
    if search_queries:
        result["search"] = run_search_queries(index, search_queries, ablations)
    if sanity:
        rows = run_images(index, sanity_queries(recipes))
        if rows:
            result["groups"]["sanity check｜資料增強（原照片在索引裡）"] = image_group(rows, index.threshold)
    return result


# ---------- 「無法確定」 ----------

def rejected(row, threshold, use_labels=False):
    # 「無法確定」 below the threshold, or (with the labels) 「這看起來像…」 for food the database does not have.
    return row["top"] < threshold or (use_labels and bool(row.get("unknown")))


def rejection(rows, threshold, use_labels=False):
    return sum(rejected(row, threshold, use_labels) for row in rows) / len(rows) if rows else 0.0


def outcome(known, unknown, threshold, use_labels=False):
    # 答對率 = not rejected and the first dish is right, over all known photos.
    answered = [row for row in known if not rejected(row, threshold, use_labels)]
    correct = sum(row["metrics"]["Top-1"] for row in answered)
    return {"門檻": threshold,
            "已知料理答對率": correct / len(known) if known else 0.0,
            "已知料理誤拒率": 1 - len(answered) / len(known) if known else 0.0,
            "回答時的準確率": correct / len(answered) if answered else 0.0,
            "未知食物拒答率": rejection(unknown, threshold, use_labels)}


def threshold_at_false_reject(known, rate=FALSE_REJECT_TARGET, use_labels=False):
    # The threshold that rejects about `rate` of the photos of our own dishes. Only known photos choose it.
    # With the labels, photos already rejected as another food count too; None when they alone exceed the rate.
    if not known:
        return 0.0
    if not use_labels:
        return float(np.quantile([row["top"] for row in known], rate))
    labelled = sum(bool(row.get("unknown")) for row in known)
    remaining = [row["top"] for row in known if not row.get("unknown")]
    room = rate * len(known) - labelled
    if room < -1e-9 or not remaining:
        return None
    return float(np.quantile(remaining, min(1.0, max(0.0, room) / len(remaining))))


def sweep(known, unknown, steps=15):
    # Accuracy and rejection for a grid of thresholds, without and with the labels of data/unknown_labels.json,
    # plus the thresholds that reject about 10% of the known photos (chosen from the known photos alone).
    scores = [row["top"] for row in known + unknown]
    low, high = np.percentile(scores, 5), np.percentile(scores, 95)
    marks = {"threshold": round(threshold_at_false_reject(known), 3)}
    with_labels = threshold_at_false_reject(known, use_labels=True)
    if with_labels is not None:
        marks["labels"] = round(with_labels, 3)
    grid = sorted({round(float(value), 3) for value in np.linspace(low, high, steps)} | set(marks.values()))
    table = []
    for threshold in grid:
        row = outcome(known, unknown, threshold)
        labelled = outcome(known, unknown, threshold, use_labels=True)
        row.update({"加候選：已知料理答對率": labelled["已知料理答對率"], "加候選：已知料理誤拒率": labelled["已知料理誤拒率"],
                    "加候選：未知食物拒答率": labelled["未知食物拒答率"]})
        table.append(row)
    return table, marks


# ---------- report ----------

def percent(value):
    return f"{value:.3f}"


def groups_table(groups):
    lines = ["| 實驗 | 查詢數 | " + " | ".join(COLUMNS) + " | 誤拒率 | 平均查詢時間 |",
             "| --- | ---: | " + " | ".join("---:" for _ in COLUMNS) + " | ---: | ---: |"]
    for name, (scores, count, _) in groups.items():
        cells = [percent(scores[key]) for key in COLUMNS]
        cells.append(percent(scores["誤拒率"]) if "誤拒率" in scores else "—")
        cells.append(f"{scores['ms']:.0f} ms" if "ms" in scores else "—")
        lines.append(f"| {name} | {count} | " + " | ".join(cells) + " |")
    return lines


def model_section(result, known_count, unknown_count):
    lines = [f"## 模型：{result['model']}", ""]
    main = {key: value for key, value in result["groups"].items() if key.startswith("圖片→食譜")}
    if main:
        lines += ["### 主要結果：圖片→食譜（eval_photos/ 的獨立照片，不在索引裡）", ""]
        lines += groups_table(main)
        lines.append("")
        lines.append(f"誤拒率：自己資料庫有的菜，最高相似度低於門檻 {result['threshold']} 而回答「無法確定」的比例。")
        checked = checked_labels()
        if all(row["own"] or checked.get(row["label"]) for row in result["known"]):
            lines.append("這些照片的標籤都逐張看過；標籤錯誤的列在 data/eval_labels.txt，已改標或不使用。")
        shown = [row for row in result["known"] if "shown" in row and checked.get(row["label"])]
        if shown:
            found = sum(bool(set(row["relevant"]) & set(row["shown"])) for row in shown)
            lines.append(f"照片搜尋只列出夠像的菜：標籤經人工確認的 {len(shown)} 張平均列出 {sum(len(row['shown']) for row in shown) / len(shown):.1f} 道，"
                         f"正確的菜在清單裡的比例 {percent(found / len(shown))}。")
        if not any(key.endswith("自己拍（own_）") for key in main):
            lines.append("目前 eval_photos/ 沒有 own_ 開頭的照片，所以沒有「自己拍」這一組。")
    elif known_count == 0:
        lines += ["### 主要結果", "", "eval_photos/ 沒有測試照片，先執行 py tools/import_dataset.py apply。"]
    if result["unknown"]:
        rate = rejection(result["unknown"], result["threshold"])
        ms = 1000 * sum(row["seconds"] for row in result["unknown"]) / len(result["unknown"])
        lines += ["", "### 未知食物拒答率", "",
                  "| 實驗 | 查詢數 | 門檻 | 拒答率 | 平均查詢時間 |", "| --- | ---: | ---: | ---: | ---: |",
                  f"| eval_photos/_unknown/ | {len(result['unknown'])} | {result['threshold']} | {percent(rate)} | {ms:.0f} ms |"]
        wrong = [row for row in result["unknown"] if row["top"] >= result["threshold"]]
        if wrong:
            lines += ["", "沒有拒答的未知食物（被當成哪道菜、相似度）：", ""]
            lines += [f"- {row['label']} → {row['ranked'][0]}（{row['top']:.3f}）" for row in wrong[:MAX_MISSES]]
    others = {key: value for key, value in result["groups"].items() if not key.startswith("圖片→食譜")}
    if others:
        lines += ["", "### 文字、圖文與 sanity check", ""]
        lines += groups_table(others)
        if any(key.startswith("sanity check") for key in others):
            lines += ["", "sanity check 用索引裡照片的變形版本當查詢（每道菜一張），只確認變形後仍找得到，不代表對新照片的準確率。"]
    misses = [(name, miss) for name, (_, _, items) in result["groups"].items() for miss in items]
    if misses:
        lines += ["", f"第一名沒有命中的查詢（最多列 {MAX_MISSES} 筆）：", ""]
        lines += [f"- {name}：{miss}" for name, miss in misses[:MAX_MISSES]]
        if len(misses) > MAX_MISSES:
            lines.append(f"- …另有 {len(misses) - MAX_MISSES} 筆")
    return lines


def sweep_section(result):
    table, marks = sweep(result["known"], result["unknown"])
    lines = [f"## 「無法確定」門檻掃描：{result['model']}", "",
             f"已知料理 {len(result['known'])} 張、未知食物 {len(result['unknown'])} 張。"
             "答對率 = 沒有拒答且第一名正確的比例（分母是全部已知料理照片）。"
             "「加候選」= 再加上未收錄類別候選（data/unknown_labels.json）的拒答。", "",
             "| 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率 | 加候選：已知料理答對率 | "
             "加候選：已知料理誤拒率 | 加候選：未知食物拒答率 |",
             "| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for row in table:
        mark = (" ◀" if row["門檻"] == marks["threshold"] else "") + (" ◆" if row["門檻"] == marks.get("labels") else "")
        lines.append(f"| {row['門檻']:.3f}{mark} | {percent(row['已知料理答對率'])} | {percent(row['已知料理誤拒率'])} | "
                     f"{percent(row['回答時的準確率'])} | {percent(row['未知食物拒答率'])} | {percent(row['加候選：已知料理答對率'])} | "
                     f"{percent(row['加候選：已知料理誤拒率'])} | {percent(row['加候選：未知食物拒答率'])} |")
    lines += ["", f"◀ 只用門檻、已知料理誤拒率約 {FALSE_REJECT_TARGET:.0%} 的門檻：{marks['threshold']:.3f}"
                  f"（目前 config.json：{result['threshold']}）。"]
    if "labels" in marks:
        lines.append(f"◆ 門檻加上未收錄類別候選、已知料理誤拒率合計約 {FALSE_REJECT_TARGET:.0%} 的門檻：{marks['labels']:.3f}。")
    elif result["labels"]:
        lines.append(f"◆ 未收錄類別候選單獨就誤拒超過 {FALSE_REJECT_TARGET:.0%} 的已知料理，門檻無法再把合計壓在 "
                     f"{FALSE_REJECT_TARGET:.0%}。")
    lines.append("兩個建議門檻都只用已知料理照片決定，eval_photos/_unknown/ 只拿來計算拒答率。")
    return lines, marks


def unknown_labels_section(result):
    # Rejection without and with the labels of data/unknown_labels.json, at the config.json threshold and at the
    # threshold that rejects about 10% of the known photos.
    known, unknown, holdout = result["known"], result["unknown"], result["holdout"]
    lines = [f"## 未收錄類別候選（zero-shot 拒答）加入前後：{result['model']}", ""]
    if not result["labels"]:
        return lines + ["data/unknown_labels.json 沒有類別，這一節略過。"]
    lines += [f"候選文字：資料庫 {len(result['photos']) or '全部'} 道菜和 {result['labels']} 種資料庫沒有的食物，各一句「一張某某的照片」。"
              "照片最像的一句屬於資料庫沒有的食物，就回答「這看起來像…，不是資料庫裡的台灣小吃」。",
              f"測試照片：已知料理 {len(known)} 張；未知食物 {len(unknown)} 張（eval_photos/_unknown/，和候選名單是同樣的 30 類，"
              "所以這一欄偏樂觀）；" + (f"未列入候選的未知食物 {len(holdout)} 張（Food-101 另外 {len({row['label'].split('-')[1] for row in holdout})} 類，"
                                    "例如披薩、漢堡，候選名單裡沒有）。" if holdout else "沒有未列入候選的未知食物（找不到 data/external/raw/food101/）。"), "",
              "| 設定 | 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率（30 類） | 未列入候選的未知食物拒答率 |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]

    def line(name, threshold, use_labels):
        if threshold is None:
            return f"| {name} | — | 未收錄類別候選單獨就超過 {FALSE_REJECT_TARGET:.0%} 誤拒 | | | | |"
        values = outcome(known, unknown, threshold, use_labels)
        return (f"| {name} | {threshold:.3f} | {percent(values['已知料理答對率'])} | {percent(values['已知料理誤拒率'])} | "
                f"{percent(values['回答時的準確率'])} | {percent(values['未知食物拒答率'])} | "
                + (percent(rejection(holdout, threshold, use_labels)) if holdout else "—") + " |")

    t10, t10_labels = threshold_at_false_reject(known), threshold_at_false_reject(known, use_labels=True)
    lines += [line("加入前（只用門檻，config.json）", result["threshold"], False),
              line("加入後（門檻＋候選，config.json）", result["threshold"], True),
              line(f"加入前（只用門檻，誤拒約 {FALSE_REJECT_TARGET:.0%}）", t10, False),
              line(f"加入後（門檻＋候選，誤拒合計約 {FALSE_REJECT_TARGET:.0%}）", t10_labels, True)]
    named = [row for row in unknown if row.get("unknown")]
    right = [row for row in named if row.get("unknown_class") and f"-{row['unknown_class']}-" in f"-{row['label']}"]
    wrong_known = [row for row in known if row.get("unknown")]
    lines += ["", f"- 未知食物（30 類）被候選認出 {len(named)}／{len(unknown)} 張，其中類別也說對 {len(right)} 張。"]
    if holdout:
        lines.append(f"- 未列入候選的未知食物被認成某個候選類別 {sum(bool(row.get('unknown')) for row in holdout)}／{len(holdout)} 張"
                     "（說成另一種外國食物，但一樣不會硬配成台灣菜）。")
    lines.append(f"- 已知料理被候選誤認成資料庫沒有的食物 {len(wrong_known)}／{len(known)} 張。")
    if wrong_known:
        counts = {}
        for item in wrong_known:
            counts[item["unknown"]] = counts.get(item["unknown"], 0) + 1
        lines.append("  最常誤認成：" + "、".join(f"{name} {count} 張" for name, count in
                                           sorted(counts.items(), key=lambda pair: -pair[1])[:10])
                     + "。可以在 data/unknown_labels.json 改名稱、加 prompts，或調高 min_share。")
        lines += ["", f"已知料理被誤認的照片（最多列 {MAX_MISSES} 張）：", ""]
        lines += [f"- {item['label']} → 看起來像 {item['unknown']}（照片比對第一名 {item['ranked'][0]}，相似度 {item['top']:.3f}）"
                  for item in wrong_known[:MAX_MISSES]]
    return lines


def compare_section(results, skipped):
    lines = ["## 模型比較（同一份測試集）", "",
             "| 模型 | 圖片查詢數 | Top-1 | Top-3 | Top-5 | MRR | 未知查詢數 | 未知拒答率（config 門檻） | 誤拒 10% 時的未知拒答率 | "
             "加候選、誤拒合計 10% 時的未知拒答率 | "
             "文字→食譜 P@1（只用向量） | 文字→食譜 P@1（完整系統） | 文字→照片 P@1 | 圖片查詢時間 | 文字查詢時間 |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for result in results:
        main = result["groups"].get(ALL_GROUP)
        text_only = result["groups"].get("文字→食譜｜只用 CLIP 向量")
        full = result["groups"].get("文字→食譜｜＋條件篩選（完整系統）")
        photo = result["groups"].get("文字→照片｜完整系統")
        if main:
            image_cells = [str(main[1])] + [percent(main[0][key]) for key in ("Top-1", "Top-3", "Top-5", "MRR")]
            image_ms = f"{main[0]['ms']:.0f} ms"
        else:
            image_cells = ["同上"] * 5
            image_ms = "同上"
        if result["unknown"]:
            t10 = threshold_at_false_reject(result["known"])
            t10_labels = threshold_at_false_reject(result["known"], use_labels=True) if result["labels"] else None
            unknown_cells = [str(len(result["unknown"])), f"{percent(rejection(result['unknown'], result['threshold']))}（{result['threshold']}）",
                             f"{percent(rejection(result['unknown'], t10))}（{t10:.3f}）",
                             f"{percent(rejection(result['unknown'], t10_labels, True))}（{t10_labels:.3f}）" if t10_labels is not None
                             else ("候選單獨就超過 10% 誤拒" if result["labels"] else "—")]
        else:
            unknown_cells = ["同上"] * 4
        text_cells = [f"{percent(group[0]['P@1'])}（{group[1]}）" if group else "—" for group in (text_only, full, photo)]
        text_ms = f"{full[0]['ms']:.0f} ms" if full else "—"
        lines.append(f"| {result['model']} | " + " | ".join(image_cells + unknown_cells + text_cells) + f" | {image_ms} | {text_ms} |")
    lines += ["", "「同上」：Chinese-CLIP 繁體與簡體用同一個影像編碼器，圖片結果相同，只重跑文字查詢。",
              "「誤拒 10% 時的未知拒答率」：把門檻設在剛好讓 10% 已知料理照片被拒答的位置，比較兩個模型分辨未知食物的能力（不受各模型分數尺度影響）。",
              "「加候選、誤拒合計 10%」：再加上未收錄類別候選（data/unknown_labels.json），門檻設在兩種拒答合計誤拒 10% 已知料理的位置；"
              "候選單獨就超過 10% 時無法設定。"]
    if skipped:
        lines += ["", "跳過的模型："]
        lines += [f"- {label}：{reason}" for label, reason in skipped]
    return lines


def recommendation(results, sweeps):
    # A short, number-based recommendation. The default model in config.json is never changed here.
    from encoders import load_config
    current, simplified = load_config()["model"], load_config()["chinese_clip_simplified"]
    lines = ["## 建議（不會自動修改 config.json，由你決定）", ""]
    text = "文字→食譜｜＋條件篩選（完整系統）"
    plain = "文字→食譜｜完整系統"

    def text_score(result):
        group = result["groups"].get(text) or result["groups"].get(plain)
        return group[0]["P@1"] if group else 0.0

    def best_rejection(result):
        # Unknown food rejected at about 10% false rejection: with the labels when they can reach it, else without.
        with_labels = threshold_at_false_reject(result["known"], use_labels=True) if result["labels"] else None
        without = rejection(result["unknown"], threshold_at_false_reject(result["known"]))
        return max(without, rejection(result["unknown"], with_labels, True)) if with_labels is not None else without

    with_photos = [result for result in results if result["known"]]
    if len(with_photos) < 2:
        return lines + ["只有一個模型有圖片結果，無法比較。"]
    images = CHECKED_GROUP if all(CHECKED_GROUP in result["groups"] for result in with_photos) else ALL_GROUP
    measures = [(f"圖片 {key}（{images.split('｜')[1]}）", lambda result, key=key: result["groups"][images][0][key])
                for key in ("Top-1", "Top-3")]
    measures += [("文字→食譜 P@1（完整系統）", text_score), ("誤拒約 10% 時的未知食物拒答率", best_rejection)]
    wins = {}
    for name, measure in measures:
        values = {result["name"]: measure(result) for result in with_photos}
        top = max(values.values())
        for model, value in values.items():
            wins[model] = wins.get(model, 0) + (value >= top - 0.01)
        lines.append(f"- {name}：" + "、".join(f"{model} {value:.3f}" for model, value in values.items()) + "。")
    texts = {("簡體" if "簡體" in result["model"] else "繁體"): text_score(result) for result in results
             if result["name"] == "chinese-clip"}
    if len(texts) == 2:
        lines.append(f"- Chinese-CLIP ViT-B/16 的文字用繁體 {texts['繁體']:.3f}、轉簡體 {texts['簡體']:.3f}（文字→食譜 P@1，完整系統；"
                     f"目前 config.json 的 chinese_clip_simplified 是 {str(simplified).lower()}）。")
    leader = max(wins, key=lambda model: (wins[model], model == current))
    lines.append(f"- 四項裡最好或和最好差不到 0.01 的項數：" + "、".join(f"{model} {count}" for model, count in wins.items()) + "。"
                 + (f"建議維持 config.json 目前的 \"{current}\"。" if leader == current
                    else f"可以考慮把 config.json 的 model 改成 \"{leader}\"（目前是 \"{current}\"）。"))
    for name, (result, marks) in sweeps.items():
        text_line = f"- {name} 的建議門檻（已知料理誤拒率約 {FALSE_REJECT_TARGET:.0%}，只用已知料理照片決定）：只用門檻 {marks['threshold']:.3f}"
        if "labels" in marks:
            values = outcome(result["known"], result["unknown"], marks["labels"], use_labels=True)
            text_line += (f"；加上未收錄類別候選 {marks['labels']:.3f}（已知料理答對率 {values['已知料理答對率']:.3f}、"
                          f"未知食物拒答率 {values['未知食物拒答率']:.3f}）")
        lines.append(text_line + f"。目前 config.json：{result['threshold']}，不會自動修改。")
    return lines


# ---------- photo exclusions (data/photo_exclude.txt) ----------

def exclusion_state(path=None):
    path = path or EXCLUDE
    lines = []
    if path.is_file():
        lines = sorted({line.strip().replace("\\", "/") for line in path.read_text(encoding="utf-8").splitlines()
                        if line.strip() and not line.strip().startswith("#")})
    return {"count": len(lines), "sha": hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()[:12]}


def summary(results, exclusions):
    # The numbers the next run compares with (stored at the end of the report as an HTML comment).
    models, photos = {}, {}
    for result in results:
        if not result["known"]:
            continue
        photos = photos or result["photos"]
        main = result["groups"][ALL_GROUP][0]
        t10 = threshold_at_false_reject(result["known"])
        models[result["model"]] = {
            "date": datetime.date.today().isoformat(), "known": len(result["known"]), "unknown": len(result["unknown"]),
            "index_photos": sum(result["photos"].values()),
            "Top-1": main["Top-1"], "Top-5": main["Top-5"], "MRR": main["MRR"], "threshold": result["threshold"],
            "誤拒率": rejection(result["known"], result["threshold"]),
            "未知拒答率": rejection(result["unknown"], result["threshold"]),
            "誤拒率（加候選）": rejection(result["known"], result["threshold"], True),
            "未知拒答率（加候選）": rejection(result["unknown"], result["threshold"], True),
            "t10": t10, "t10_labels": threshold_at_false_reject(result["known"], use_labels=True)}
    return {"exclusions": exclusions, "models": models, "photos": photos}


def read_summary(path):
    if not path or not path.is_file():
        return None
    found = SUMMARY_RE.search(path.read_text(encoding="utf-8"))
    try:
        return json.loads(found.group(1)) if found else None
    except ValueError:
        return None


def baseline_for(previous, current):
    # The run before the exclusion list last changed: the previous report itself, or the baseline it carried.
    if not previous:
        return None
    if previous.get("current", {}).get("exclusions") != current["exclusions"]:
        return previous.get("current")
    return previous.get("baseline")


def exclusion_section(baseline, current):
    count = current["exclusions"]["count"]
    lines = ["## 排除標錯照片前後的比較", ""]
    if count == 0:
        lines.append("data/photo_exclude.txt 不存在或是空的，這次沒有排除任何照片。")
    else:
        lines.append(f"這次排除 {count} 張照片（data/photo_exclude.txt），排除的照片從索引和測試集都拿掉，再從同一道菜的其他照片補足。")
    if not baseline:
        lines += ["", "還沒有排除前的數字可以比較：這份報告最後存了這次的數字，"
                      "用照片審核頁匯出排除清單、執行 py tools/import_dataset.py apply --rebuild-index "
                      "後重跑同一個指令，這一節就會列出前後比較。"]
        return lines
    lines += ["", f"排除前：{baseline['exclusions']['count']} 張排除；排除後：{count} 張排除。"
                  "兩次的測試照片不完全相同（排除的照片換成同一道菜的其他照片），差異也包含期間新增的 Wikimedia 照片。", "",
              "| 模型 | | 索引照片 | 已知測試照片 | 未知測試照片 | 照片 Top-1 | Top-5 | MRR | 門檻 | 已知料理誤拒率 | 未知食物拒答率 | "
              "誤拒約 10% 的門檻 |",
              "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for model, after in current["models"].items():
        before = baseline["models"].get(model)
        for name, values in (("排除前", before), ("排除後", after)):
            if not values:
                lines.append(f"| {model} | {name} | 沒有這個模型的數字 | | | | | | | | | |")
                continue
            lines.append(f"| {model} | {name} {values['date']} | {values['index_photos']} | {values['known']} | {values['unknown']} | "
                         f"{percent(values['Top-1'])} | {percent(values['Top-5'])} | {percent(values['MRR'])} | {values['threshold']} | "
                         f"{percent(values['誤拒率（加候選）'] if '誤拒率（加候選）' in values else values['誤拒率'])} | "
                         f"{percent(values['未知拒答率（加候選）'] if '未知拒答率（加候選）' in values else values['未知拒答率'])} | "
                         f"{values['t10']:.3f} |")
    old_photos, new_photos = baseline.get("photos", {}), current.get("photos", {})
    fewer = [(recipe_id, old_photos[recipe_id], count) for recipe_id, count in new_photos.items()
             if count < old_photos.get(recipe_id, 0)]
    if fewer:
        lines += ["", f"索引照片變少的菜（{len(fewer)} 道）：" + "、".join(f"{recipe_id} {old}→{new}" for recipe_id, old, new in fewer[:60])]
    lines += ["", "已知料理誤拒率與未知食物拒答率是 config.json 的門檻加上未收錄類別候選的結果。"]
    return lines


# ---------- chat ----------

def chat_section(path=DATA / "chat_cases.json"):
    try:
        import chat
    except ModuleNotFoundError:
        return ["## 聊天意圖判斷", "", "chat.py 還沒有加入。"], None
    cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
    recipes = load_catalog()["recipes"]
    report = chat.evaluate_cases(cases, recipes, load_side_dishes(recipes)["sides"])
    lines = ["## 聊天意圖判斷（規則，不用模型）", "",
             f"測試句 {report['total']} 句（含 {report['followups']} 句追問），意圖正確 {report['correct']} 句，"
             f"正確率 {report['accuracy']:.3f}；條件正確 {report['conditions_correct']}／{report['conditions_total']} 句。"]
    if report["errors"]:
        lines += ["", "判斷錯誤：", ""]
        lines += [f"- {error}" for error in report["errors"]]
    return lines, report


# ---------- photos with several foods ----------

PLATE_SETS = {"tune": "調整用", "test": "只拿來測試"}
KCAL_CLOSE = 0.25


def plate_results(reader):
    # ({photo id: ids of the foods}, whether they belong to the present settings of plates.py).
    from plates import RESULTS, settings_mark
    stored = json.loads((DATA / RESULTS).read_text(encoding="utf-8"))
    return stored["photos"], stored["settings"] == settings_mark(reader.sides)


def run_plates(reader):
    # The bento photos of data/plate_photos.json. The names of the regions are worked out here; the foods that the program
    # lists for the whole photo are stored in data/plate_results.json (the photos are not in the repository). A photo is never
    # compared with the regions of the same photographer. Returns {set: numbers} and one line per test photo.
    from plates import RICE
    reader.prepare()
    examples = reader.examples
    results, _ = plate_results(reader)
    kcal = {side["id"]: side["nutrition"]["kcal"] for side in reader.sides}
    title = {side["id"]: side["title"] for side in reader.sides}
    staples = {side["id"] for side in reader.sides if side["group"] == "主食"}
    count = {key: Counter() for key in PLATE_SETS}
    errors, lines = {key: [] for key in PLATE_SETS}, []
    for number, photo in enumerate(examples.photos):
        regions = np.nonzero(examples.photo == number)[0]
        same = examples.photographer[examples.photo] == examples.photographer[number]
        shares = reader.shares(examples.box[regions], examples.grey[regions], np.tile(same, (len(regions), 1)))
        total, labels, named = count[photo["set"]], examples.label[regions], shares.argmax(axis=1)
        food, background = (labels >= 0) & (labels < len(examples.foods)), labels == len(examples.foods)
        total.update(photos=1, regions=int(food.sum()), regions_right=int((named == labels)[food].sum()), background=int(background.sum()),
                     background_wrong=int((named != labels)[background].sum()))
        listed = results[photo["id"]]
        # "names": every name that is right for the food. "small": a garnish, right when it is listed and no mistake when not.
        foods = [(food["names"], food.get("small", False)) for food in photo["foods"]]
        if not any(staples & set(names) for names, _ in foods):   # the rice lies under the other food
            foods.append(([RICE], False))
        right = [item for item in listed if any(item in names for names, _ in foods)]
        found = [bool(set(names) & set(listed)) for names, small in foods if not small]
        total.update(listed=len(listed), right=len(right), foods=len(found), found=sum(found))
        true = sum(next((kcal[item] for item in names if item in listed), 0 if small else kcal[names[0]]) for names, small in foods)
        errors[photo["set"]].append(sum(kcal[item] for item in listed) / true - 1)
        if photo["set"] == "test":
            wrong = [title[item] for item in listed if item not in right]
            missed = [title[names[0]] for names, small in foods if not small and not set(names) & set(listed)]
            lines.append(f"| {photo['title']} | {'、'.join(title[item] for item in right) or '－'} | {'、'.join(wrong) or '－'} | {'、'.join(missed) or '－'} |")
    return {key: {**count[key], "kcal_error": float(np.mean(np.abs(errors[key]))), "kcal_bias": float(np.mean(errors[key])),
                  "kcal_close": float(np.mean(np.abs(errors[key]) <= KCAL_CLOSE))} for key in PLATE_SETS}, lines


def run_several(reader, tests=()):
    # Share of the bento photos that are taken for one dish, and of the photos of the dishes that are taken for a bento.
    # tests: files of photos of one dish that are not in the index.
    from plates import SEVERAL
    reader.prepare()
    examples, photos = reader.examples, reader.index.photo_vectors
    bentos = reader.several_scores(examples.whole, same_bento=examples.photographer[:, None] == examples.photographer[None])
    dishes = reader.several_scores(photos, same_photo=np.eye(len(photos), dtype=bool))
    test = np.array([photo["set"] == "test" for photo in examples.photos])
    wrong = Counter(reader.index.ids[owner] for owner in reader.index.photo_owner[dishes > SEVERAL])
    others = reader.several_scores(reader.model().encode_images([Image.open(file).convert("RGB") for file in tests])) if tests else np.zeros(0)
    return {"tests": len(tests), "tests_taken": int((others > SEVERAL).sum()), "bentos": int(test.sum()), "missed": int((bentos[test] <= SEVERAL).sum()), "all_bentos": len(test),
            "all_missed": int((bentos <= SEVERAL).sum()), "dishes": len(dishes), "taken": int((dishes > SEVERAL).sum()), "wrong": wrong}


def plate_section(numbers, lines, several, titles):
    result = ["## 便當和餐盤：切出每樣菜（plates.py）", "",
              f"data/plate_photos.json 的 {sum(row['photos'] for row in numbers.values())} 張便當照片（Wikimedia Commons，作者和授權列在檔案裡），每一塊是什麼菜、"
              "每張有哪些菜都是人工看照片標的。數值只用「調整用」的照片決定，但 2026-12-27 決定要不要換成新做法時看過全部 45 張；算分數時不和同一位攝影者的照片比對。SAM 2.1 和 Chinese-CLIP 都只用預訓練權重。", "",
              "| 照片 | 張數 | 菜的區塊認對 | 背景當成菜 | 列出的菜正確 | 照片裡的菜有找到 | 總熱量平均誤差 | 誤差 25% 以內的照片 |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for key, row in numbers.items():
        rates = [row["regions_right"] / row["regions"], row["background_wrong"] / row["background"], row["right"] / max(1, row["listed"]),
                 row["found"] / row["foods"], row["kcal_error"], row["kcal_close"]]
        result.append(f"| {PLATE_SETS[key]} | {row['photos']} | " + " | ".join(percent(value) for value in rates) + " |")
    result += ["", "總熱量誤差只算認錯或漏掉菜造成的差（兩邊都用每樣菜的標準份量）。照片沒有秤重資料，份量大小的誤差無法評估，實際誤差會更大。"
               "標準份量下的總熱量平均" + "、".join(f"{PLATE_SETS[key]}{'高估' if row['kcal_bias'] > 0 else '低估'} {abs(row['kcal_bias']):.1%}"
                                        for key, row in numbers.items()) + "。"]
    if several:
        wrong = "、".join(f"{titles.get(dish, dish)} {number}" for dish, number in several["wrong"].most_common(8))
        result += ["", f"自動判斷是不是便當：只拿來測試的 {several['bentos']} 張便當漏掉 {several['missed']} 張（全部 {several['all_bentos']} 張漏掉 {several['all_missed']} 張）；"
                   f"{several['dishes']} 張單道菜的照片有 {several['taken']} 張（{several['taken'] / several['dishes']:.1%}）被當成便當" + (f"（{wrong}）" if wrong else "")
                   + (f"，沒有用來調整的 {several['tests']} 張測試照片（標籤經人工確認）有 {several['tests_taken']} 張" if several["tests"] else "") + "。"
                   "判斷錯時，聊天頁可以改按「便當：每樣菜分開算」，或回「這是一道菜」。"]
    return result + ["", "### 只拿來測試的照片", "", "| 照片 | 認對 | 認錯或多出 | 漏掉 |", "| --- | --- | --- | --- |", *lines]


def plate_report(index, recipes):
    from plates import SAME_MODEL, PlateReader
    reader = PlateReader(index, load_side_dishes(recipes))
    checked = checked_labels()
    tests = [query["path"] for query in eval_photos(EVAL_PHOTOS, {recipe["id"] for recipe in recipes})[0] if checked.get(query["label"])]
    several = run_several(reader, tests) if index.model in SAME_MODEL else None
    lines = plate_section(*run_plates(reader), several, {recipe["id"]: recipe["title"] for recipe in recipes})
    if not plate_results(reader)[1]:
        lines[2:2] = ["**注意：plates.py 或它的資料改過，但 data/plate_results.json 還是舊的，「列出的菜」之後的欄位不是現在的結果。"
                      "請先執行 `py tools/plate_regions.py <照片資料夾> --results`。**", ""]
    return lines


# ---------- main ----------

def load_index(name, simplified, recipes, device, skipped):
    from encoders import load_config, make_encoder, make_text_encoder
    from retrieval import ClipIndex
    label = name if name == "openai-clip" else f"{name}（{'簡體' if simplified else '繁體'}文字）"
    try:
        encoder = make_encoder(name, device, simplified=simplified)
        # The text model of config.json works next to every CLIP model, as in py app.py.
        return ClipIndex(recipes, encoder=encoder, text_encoder=make_text_encoder(load_config()["text_model"], device))
    except Exception as error:  # a model that cannot be downloaded or loaded is skipped, not fatal
        skipped.append((label, f"{type(error).__name__}: {str(error)[:200]}"))
        print(f"跳過 {label}：{error}", file=sys.stderr, flush=True)
        return None


def main(argv=None):
    from encoders import MODELS, load_config
    parser = argparse.ArgumentParser(description="評估台灣小吃圖鑑的檢索品質")
    parser.add_argument("--queries", type=Path, default=DATA / "eval_queries.json")
    parser.add_argument("--device", choices=("cpu", "cuda"))
    parser.add_argument("--model", choices=MODELS, help="評估的模型（預設讀 config.json）")
    parser.add_argument("--compare-models", action="store_true", help="比較 openai-clip 與三種 Chinese-CLIP")
    parser.add_argument("--sweep", action="store_true", help="掃描「無法確定」門檻")
    parser.add_argument("--phone", action="store_true", help="把測試照片改成手機照片常見的狀況（偏暗、模糊、拍太遠…）再搜尋")
    parser.add_argument("--text", action="store_true",
                        help="人工判定的文字搜尋測試句（單獨使用時只跑這一項，不搜尋照片）")
    parser.add_argument("--plate", action="store_true", help="便當照片切出每樣菜的正確率（單獨使用時只跑這一項）")
    parser.add_argument("--chat", action="store_true", help="聊天意圖判斷正確率（單獨使用時不載入模型）")
    parser.add_argument("--report", type=Path, help="另存 Markdown 報表")
    parser.add_argument("--limit-per-dish", type=int, help="快速版：每道菜（和每個未知類別）只用前 N 張測試照片")
    args = parser.parse_args(argv)

    catalog = load_catalog()
    recipes = catalog["recipes"]
    primary = args.model or load_config()["model"]
    lines = ["# 檢索評估報告", "",
             f"產生日期：{datetime.date.today().isoformat()}。指令：`py evaluate.py {' '.join(argv if argv is not None else sys.argv[1:])}`。"
             f"預設模型（config.json）：{load_config()['model']}。所有模型都只用預訓練權重，沒有 fine-tune。", ""]
    only_chat = args.chat and not (args.compare_models or args.sweep or args.model or args.text or args.phone or args.plate)
    only_text = (args.text or args.plate) and not (args.compare_models or args.sweep or args.phone)
    search_queries = (json.loads(SEARCH_QUERIES.read_text(encoding="utf-8"))["queries"]
                      if SEARCH_QUERIES.is_file() and not only_chat and (args.text or not only_text) else [])
    stored = None
    if only_text:
        skipped = []
        index = load_index(primary, load_config()["chinese_clip_simplified"], recipes, args.device, skipped)
        if index is None:
            lines += ["跳過的模型："] + [f"- {label}：{reason}" for label, reason in skipped] + [""]
        else:
            if args.text:
                lines += search_queries_section(index.encoder.label, *run_search_queries(index, search_queries)) + [""]
            if args.plate:
                lines += plate_report(index, recipes) + [""]
    elif not only_chat:
        queries = json.loads(args.queries.read_text(encoding="utf-8"))["queries"]
        known, unknown, ignored = eval_photos(EVAL_PHOTOS, {recipe["id"] for recipe in recipes}, args.limit_per_dish)
        lines += [f"測試資料：eval_photos/ 已知料理 {len(known)} 張（{len({q['relevant'][0] for q in known})} 道菜，"
                  f"其中 own_ {sum(q['own'] for q in known)} 張）、未知食物 {len(unknown)} 張；"
                  f"文字與圖文查詢 {len(queries)} 句（{args.queries.name}）。"
                  + (f"快速版：每道菜和每個未知類別最多 {args.limit_per_dish} 張。" if args.limit_per_dish else ""), ""]
        if ignored:
            lines += [f"eval_photos/ 裡不是食譜 id 的資料夾沒有使用：{'、'.join(ignored)}。", ""]
        holdout = holdout_photos(per_class=args.limit_per_dish or HOLDOUT_PER_CLASS)
        simplified_default = load_config()["chinese_clip_simplified"]
        primary_variant = (primary, True if primary == "openai-clip" else simplified_default)
        variants = list(VARIANTS) if args.compare_models else [primary_variant]
        variants.sort(key=lambda item: (item != primary_variant, item[0] != primary))
        results, skipped, sweeps, with_images = [], [], {}, set()
        for name, simplified in variants:
            index = load_index(name, simplified, recipes, args.device, skipped)
            if index is None:
                continue
            is_primary = (name, simplified) == primary_variant
            # Chinese-CLIP with Simplified or Traditional text uses the same image encoder: the photos are only
            # searched with the first of the two (the one config.json uses), the other one only reruns the text.
            images = name not in with_images
            with_images.add(name)
            print(f"評估 {index.encoder.label}", flush=True)
            result = evaluate_index(index, recipes, queries, known, unknown, images=images, sanity=is_primary,
                                    ablations=is_primary, holdout=holdout,
                                    search_queries=search_queries if is_primary else (), phone=args.phone and is_primary)
            results.append(result)
            lines += model_section(result, len(known), len(unknown)) + [""]
            if "phone" in result:
                lines += phone_section(result["model"], *result["phone"]) + [""]
            if "search" in result:
                lines += search_queries_section(result["model"], *result["search"]) + [""]
            if result["known"] and result["unknown"]:
                lines += unknown_labels_section(result) + [""]
            if args.plate and is_primary:
                lines += plate_report(index, recipes) + [""]
            if args.sweep and result["known"] and result["unknown"]:
                section, marks = sweep_section(result)
                sweeps[result["model"]] = (result, marks)
                lines += section + [""]
            del index
            gc.collect()
        if args.compare_models:
            lines += compare_section(results, skipped) + [""]
            lines += recommendation(results, sweeps) + [""]
        elif skipped:
            lines += ["跳過的模型："] + [f"- {label}：{reason}" for label, reason in skipped] + [""]
        current = summary(results, exclusion_state())
        if current["models"]:
            stored = {"current": current, "baseline": baseline_for(read_summary(args.report), current)}
            lines += exclusion_section(stored["baseline"], current) + [""]
    if args.chat:
        section, _ = chat_section()
        lines += section + [""]
    if stored:
        lines += ["<!-- eval-summary " + json.dumps(stored, ensure_ascii=False) + " -->"]
    report = "\n".join(lines).rstrip() + "\n"
    if args.report:
        args.report.write_text(report, encoding="utf-8")
    # A console or redirected output that cannot show a character (◀, ≥) prints ? instead of failing.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    print(SUMMARY_RE.sub("", report).rstrip())
    if args.report:
        print(f"已寫入 {args.report.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
