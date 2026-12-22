# Evaluate retrieval quality.
#
#   py evaluate.py                                  # default model (config.json): all experiments below
#   py evaluate.py --model chinese-clip             # another model
#   py evaluate.py --compare-models                 # openai-clip vs chinese-clip (Simplified and Traditional text)
#   py evaluate.py --sweep                          # accuracy and rejection rate for a range of 「無法確定」 thresholds
#   py evaluate.py --chat                           # only the intent accuracy of chat.py (data/chat_cases.json)
#   py evaluate.py --compare-models --sweep --chat --report eval_report.md   # everything, written to a report
#   py evaluate.py --compare-models --limit-per-dish 2                       # quick run: 2 test photos per dish
#
# Image queries:
#   main     eval_photos/<recipe id>/*  photos that are not in the index (dataset test photos from
#            tools/import_dataset.py apply and your own photos). own_* photos are also scored as their own group.
#   unknown  eval_photos/_unknown/*     food we do not have: the system should answer 「無法確定」.
#   sanity   augmented copies of every main photo (crop, flip, colour, rotation, small). The original photo is in
#            the index, so this only checks robustness, not generalisation ("sanity check").
# A model that cannot be downloaded or loaded is skipped and noted in the report.

import argparse
import datetime
import gc
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from PIL import ImageEnhance, ImageOps

from catalog import DATA, ROOT, load_catalog, photo_file

K = 3
TOP_K = (1, 3, 5)
COLUMNS = ["Top-1", "Top-3", "Top-5", "P@1", "MRR", f"nDCG@{K}"]
EVAL_PHOTOS = ROOT / "eval_photos"
UNKNOWN_FOLDER = "_unknown"
OWN_PREFIX = "own_"
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}
FALSE_REJECT_TARGET = 0.10
# (model, Simplified text) pairs compared by --compare-models.
VARIANTS = (("openai-clip", True), ("chinese-clip", True), ("chinese-clip", False))
MAX_MISSES = 40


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
    for recipe in recipes:
        if not recipe.get("image"):
            continue
        photo = read_photo(photo_file(recipe["image"]))
        for name, image in augmentations(photo).items():
            queries.append({"label": f"{recipe['title']}・{name}", "photo": image, "relevant": [recipe["id"]]})
    return queries


# ---------- running ----------

def run_images(index, queries):
    # One image search per query: the ranking, the best similarity (for 「無法確定」) and the time it took.
    from retrieval import read_photo
    rows = []
    for query in queries:
        photo = query["photo"] if "photo" in query else read_photo(query["path"])
        start = time.perf_counter()
        response = index.search("image", "recipe", "", photo)
        seconds = time.perf_counter() - start
        ranked = ids(response)
        row = {"label": query["label"], "own": query.get("own", False), "ranked": ranked[:5], "seconds": seconds,
               "top": response["results"][0]["score"] if response["results"] else 0.0}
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
                ranked = ids(index.search("text", target, query["query"], None, **options))
                seconds += time.perf_counter() - start
                rows.append(ranking_metrics(ranked, query["relevant"]))
                if rows[-1]["P@1"] == 0:
                    misses.append(f"{query['query']} → {ranked[:3]}")
            scores = average(rows)
            scores["ms"] = 1000 * seconds / len(rows)
            groups[f"{name}｜{variant}"] = (scores, len(rows), misses)
    hybrid = [query for query in queries if query["mode"] == "hybrid"]
    if hybrid and ablations:
        for variant, weight in (("只看文字", 1.0), ("只看圖片", 0.0), ("RRF 各半（完整系統）", 0.5)):
            rows, misses, seconds = [], [], 0.0
            for query in hybrid:
                photo = read_photo(photo_file(query["photo"]))
                start = time.perf_counter()
                ranked = ids(index.search("hybrid", "recipe", query["query"], photo, text_weight=weight))
                seconds += time.perf_counter() - start
                rows.append(ranking_metrics(ranked, query["relevant"]))
                if rows[-1]["P@1"] == 0:
                    misses.append(f"{query['query']} → {ranked[:3]}")
            scores = average(rows)
            scores["ms"] = 1000 * seconds / len(rows)
            groups[f"圖文→食譜｜{variant}"] = (scores, len(rows), misses)
    return groups


def evaluate_index(index, recipes, queries, known, unknown, *, images=True, sanity=True, ablations=True):
    result = {"model": index.encoder.label, "name": index.model, "threshold": index.threshold, "groups": {},
              "known": [], "unknown": []}
    if images and known:
        result["known"] = run_images(index, known)
        result["groups"]["圖片→食譜｜eval_photos 全部獨立照片"] = image_group(result["known"], index.threshold)
        for source in ("tw-dataset-2024", "food101"):
            rows = [row for row in result["known"] if row["label"].split("/", 1)[1].startswith(source + "-")]
            if rows:
                result["groups"][f"圖片→食譜｜{source} 測試照片"] = image_group(rows, index.threshold)
        own = [row for row in result["known"] if row["own"]]
        if own:
            result["groups"]["圖片→食譜｜自己拍（own_）"] = image_group(own, index.threshold)
    if images and unknown:
        result["unknown"] = run_images(index, unknown)
    result["groups"].update(run_text(index, queries, ablations))
    if sanity:
        rows = run_images(index, sanity_queries(recipes))
        if rows:
            result["groups"]["sanity check｜資料增強（原照片在索引裡）"] = image_group(rows, index.threshold)
    return result


# ---------- 「無法確定」 ----------

def rejection(rows, threshold):
    return sum(row["top"] < threshold for row in rows) / len(rows) if rows else 0.0


def threshold_at_false_reject(known, rate=FALSE_REJECT_TARGET):
    # The threshold that rejects about `rate` of the photos of our own dishes.
    return float(np.quantile([row["top"] for row in known], rate)) if known else 0.0


def sweep(known, unknown, steps=15):
    # Accuracy and rejection for a grid of thresholds, plus the threshold with the best balance
    # (Youden's J: share of unknown photos rejected minus share of known photos rejected).
    scores = [row["top"] for row in known + unknown]
    low, high = np.percentile(scores, 5), np.percentile(scores, 95)
    grid = sorted({round(float(value), 3) for value in np.linspace(low, high, steps)})
    table = []
    for threshold in grid:
        answered = [row for row in known if row["top"] >= threshold]
        correct = sum(row["metrics"]["Top-1"] for row in answered)
        table.append({
            "門檻": threshold,
            "已知料理答對率": correct / len(known),
            "已知料理誤拒率": 1 - len(answered) / len(known),
            "回答時的準確率": correct / len(answered) if answered else 0.0,
            "未知食物拒答率": rejection(unknown, threshold),
        })
    best = max(table, key=lambda row: (row["未知食物拒答率"] - row["已知料理誤拒率"], row["已知料理答對率"]))
    return table, best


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
            lines += ["", "sanity check 用索引裡照片的變形版本當查詢，只確認變形後仍找得到，不代表對新照片的準確率。"]
    misses = [(name, miss) for name, (_, _, items) in result["groups"].items() for miss in items]
    if misses:
        lines += ["", f"第一名沒有命中的查詢（最多列 {MAX_MISSES} 筆）：", ""]
        lines += [f"- {name}：{miss}" for name, miss in misses[:MAX_MISSES]]
        if len(misses) > MAX_MISSES:
            lines.append(f"- …另有 {len(misses) - MAX_MISSES} 筆")
    return lines


def sweep_section(result):
    table, best = sweep(result["known"], result["unknown"])
    lines = [f"## 「無法確定」門檻掃描：{result['model']}", "",
             f"已知料理 {len(result['known'])} 張、未知食物 {len(result['unknown'])} 張。"
             "答對率 = 沒有拒答且第一名正確的比例（分母是全部已知料理照片）。", "",
             "| 門檻 | 已知料理答對率 | 已知料理誤拒率 | 回答時的準確率 | 未知食物拒答率 |",
             "| ---: | ---: | ---: | ---: | ---: |"]
    for row in table:
        mark = " ◀" if row is best else ""
        lines.append(f"| {row['門檻']:.3f}{mark} | {percent(row['已知料理答對率'])} | {percent(row['已知料理誤拒率'])} | "
                     f"{percent(row['回答時的準確率'])} | {percent(row['未知食物拒答率'])} |")
    lines += ["", f"◀ 拒答未知食物與誤拒已知料理差距最大的門檻：{best['門檻']:.3f}（目前 config.json：{result['threshold']}）。"]
    return lines, best


def compare_section(results, skipped):
    lines = ["## 模型比較（同一份測試集）", "",
             "| 模型 | 圖片查詢數 | Top-1 | Top-3 | Top-5 | MRR | 未知查詢數 | 未知拒答率（config 門檻） | 誤拒 10% 時的未知拒答率 | "
             "文字→食譜 P@1（只用向量） | 文字→食譜 P@1（完整系統） | 文字→照片 P@1 | 圖片查詢時間 | 文字查詢時間 |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for result in results:
        main = result["groups"].get("圖片→食譜｜eval_photos 全部獨立照片")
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
            unknown_cells = [str(len(result["unknown"])), f"{percent(rejection(result['unknown'], result['threshold']))}（{result['threshold']}）",
                             f"{percent(rejection(result['unknown'], t10))}（{t10:.3f}）"]
        else:
            unknown_cells = ["同上"] * 3
        text_cells = [f"{percent(group[0]['P@1'])}（{group[1]}）" if group else "—" for group in (text_only, full, photo)]
        text_ms = f"{full[0]['ms']:.0f} ms" if full else "—"
        lines.append(f"| {result['model']} | " + " | ".join(image_cells + unknown_cells + text_cells) + f" | {image_ms} | {text_ms} |")
    lines += ["", "「同上」：Chinese-CLIP 繁體與簡體用同一個影像編碼器，圖片結果相同，只重跑文字查詢。",
              "「誤拒 10% 時的未知拒答率」：把門檻設在剛好讓 10% 已知料理照片被拒答的位置，比較兩個模型分辨未知食物的能力（不受各模型分數尺度影響）。"]
    if skipped:
        lines += ["", "跳過的模型："]
        lines += [f"- {label}：{reason}" for label, reason in skipped]
    return lines


def recommendation(results, sweeps):
    # A short, number-based recommendation. The default model in config.json is never changed here.
    rows = {result["name"] + ("" if "繁體" not in result["model"] else "-zh-hant"): result for result in results}
    openai, chinese = rows.get("openai-clip"), rows.get("chinese-clip")
    lines = ["## 建議（不會自動修改 config.json，由你決定）", ""]
    if not (openai and chinese):
        return lines + ["只有一個模型有結果，無法比較。"]

    def value(result, group, key):
        entry = result["groups"].get(group)
        return entry[0][key] if entry else 0.0

    main = "圖片→食譜｜eval_photos 全部獨立照片"
    text = "文字→食譜｜＋條件篩選（完整系統）"
    image_gap = value(chinese, main, "Top-1") - value(openai, main, "Top-1")
    text_gap = value(chinese, text, "P@1") - value(openai, text, "P@1")
    t_open, t_chinese = threshold_at_false_reject(openai["known"]), threshold_at_false_reject(chinese["known"])
    reject_gap = rejection(chinese["unknown"], t_chinese) - rejection(openai["unknown"], t_open)
    lines.append(f"- 圖片 Top-1：Chinese-CLIP 比 OpenAI CLIP {'高' if image_gap >= 0 else '低'} {abs(image_gap):.3f}。")
    lines.append(f"- 文字→食譜 P@1（完整系統）：Chinese-CLIP {'高' if text_gap >= 0 else '低'} {abs(text_gap):.3f}。")
    lines.append(f"- 誤拒 10% 時的未知拒答率：Chinese-CLIP {'高' if reject_gap >= 0 else '低'} {abs(reject_gap):.3f}。")
    traditional = rows.get("chinese-clip-zh-hant")
    if traditional:
        only = "文字→食譜｜只用 CLIP 向量"
        vector_gap = value(traditional, only, "P@1") - value(chinese, only, "P@1")
        full_gap = value(traditional, text, "P@1") - value(chinese, text, "P@1")
        lines.append(f"- Chinese-CLIP 文字維持繁體 vs 轉簡體：只用向量的 P@1 {'高' if vector_gap >= 0 else '低'} {abs(vector_gap):.3f}，"
                     f"完整系統 {'高' if full_gap >= 0 else '低'} {abs(full_gap):.3f}（目前依指示用簡體）。")
    wins = sum(gap > 0.01 for gap in (image_gap, text_gap, reject_gap))
    losses = sum(gap < -0.01 for gap in (image_gap, text_gap, reject_gap))
    if wins > losses:
        lines.append("- 建議：Chinese-CLIP 在多數指標較好，可以考慮把 config.json 的 model 改成 \"chinese-clip\"，"
                     "並把 uncertain_threshold 的 chinese-clip 改成門檻掃描標 ◀ 的值。")
    elif losses > wins:
        lines.append("- 建議：維持 openai-clip。")
    else:
        lines.append("- 建議：兩個模型互有勝負，依你比較重視圖片辨識或文字搜尋決定。")
    for name, best in sweeps.items():
        lines.append(f"- {name} 的建議門檻：{best['門檻']:.3f}（已知料理答對率 {best['已知料理答對率']:.3f}、"
                     f"未知食物拒答率 {best['未知食物拒答率']:.3f}）。")
    return lines


# ---------- chat ----------

def chat_section(path=DATA / "chat_cases.json"):
    try:
        import chat
    except ModuleNotFoundError:
        return ["## 聊天意圖判斷", "", "chat.py 還沒有加入。"], None
    cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
    report = chat.evaluate_cases(cases, load_catalog()["recipes"])
    lines = ["## 聊天意圖判斷（規則，不用模型）", "",
             f"測試句 {report['total']} 句（含 {report['followups']} 句追問），意圖正確 {report['correct']} 句，"
             f"正確率 {report['accuracy']:.3f}；條件正確 {report['conditions_correct']}／{report['conditions_total']} 句。"]
    if report["errors"]:
        lines += ["", "判斷錯誤：", ""]
        lines += [f"- {error}" for error in report["errors"]]
    return lines, report


# ---------- main ----------

def load_index(name, simplified, recipes, device, skipped):
    from encoders import make_encoder
    from retrieval import ClipIndex
    label = name if name == "openai-clip" else f"{name}（{'簡體' if simplified else '繁體'}文字）"
    try:
        encoder = make_encoder(name, device, simplified=simplified)
        return ClipIndex(recipes, encoder=encoder)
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
    parser.add_argument("--compare-models", action="store_true", help="openai-clip 與 chinese-clip 比較")
    parser.add_argument("--sweep", action="store_true", help="掃描「無法確定」門檻")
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
    only_chat = args.chat and not (args.compare_models or args.sweep or args.model)
    if not only_chat:
        queries = json.loads(args.queries.read_text(encoding="utf-8"))["queries"]
        known, unknown, ignored = eval_photos(EVAL_PHOTOS, {recipe["id"] for recipe in recipes}, args.limit_per_dish)
        lines += [f"測試資料：eval_photos/ 已知料理 {len(known)} 張（{len({q['relevant'][0] for q in known})} 道菜，"
                  f"其中 own_ {sum(q['own'] for q in known)} 張）、未知食物 {len(unknown)} 張；"
                  f"文字與圖文查詢 {len(queries)} 句（{args.queries.name}）。"
                  + (f"快速版：每道菜和每個未知類別最多 {args.limit_per_dish} 張。" if args.limit_per_dish else ""), ""]
        if ignored:
            lines += [f"eval_photos/ 裡不是食譜 id 的資料夾沒有使用：{'、'.join(ignored)}。", ""]
        variants = list(VARIANTS) if args.compare_models else [(primary, True)]
        variants.sort(key=lambda item: item[0] != primary)
        results, skipped, sweeps = [], [], {}
        for name, simplified in variants:
            index = load_index(name, simplified, recipes, args.device, skipped)
            if index is None:
                continue
            is_primary = name == primary and simplified
            # Chinese-CLIP with Traditional text uses the same image encoder: only its text results differ.
            images = not (name == "chinese-clip" and not simplified)
            print(f"評估 {index.encoder.label}", flush=True)
            result = evaluate_index(index, recipes, queries, known, unknown, images=images, sanity=is_primary,
                                    ablations=is_primary)
            results.append(result)
            lines += model_section(result, len(known), len(unknown)) + [""]
            if args.sweep and result["known"] and result["unknown"]:
                section, best = sweep_section(result)
                sweeps[result["model"]] = best
                lines += section + [""]
            del index
            gc.collect()
        if args.compare_models:
            lines += compare_section(results, skipped) + [""]
            lines += recommendation(results, sweeps) + [""]
        elif skipped:
            lines += ["跳過的模型："] + [f"- {label}：{reason}" for label, reason in skipped] + [""]
    if args.chat:
        section, _ = chat_section()
        lines += section + [""]
    report = "\n".join(lines).rstrip() + "\n"
    print(report)
    if args.report:
        args.report.write_text(report, encoding="utf-8")
        print(f"已寫入 {args.report.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
