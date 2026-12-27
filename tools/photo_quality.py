# Find the photos that may not show their dish and switch them off (they are not deleted).
#
#   py tools/photo_quality.py            # writes data/photo_quarantine.txt and docs/photo_quality.md
#   py tools/photo_quality.py --report   # only docs/photo_quality.md, the switched-off list stays as it is
#
# Every photo the site has (Wikimedia, own and dataset) gets three scores from the CLIP model:
#   name    similarity with 「一張<dish>的照片」
#   same    mean similarity with the other photos of the same dish (none when the dish has one photo)
#   rank    the place of its own dish among the names of all dishes (1 = the photo looks most like its own dish)
# A photo is uncertain when its rank is worse than RANK_LIMIT, or its name or same score is in the lowest
# LOW_PERCENT of all photos. The scores miss many wrong photos of similar food, so the photos were also looked at one
# by one: data/photo_visual_check.csv holds the result (photo, 正確 or 不正確, note).
# Photos that a score caught but that look right are switched off too, and marked 「建議加回」.
# Photos the user brought back in the review page (「# 加回：」 lines) are never switched off again.

import argparse
import csv
import sys
from pathlib import Path
from urllib.parse import quote

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from catalog import DATA, RESTORED, dataset_photo_lines, load_catalog, photo_line, read_quarantine  # noqa: E402
from tools.download_datasets import read_photo_list  # noqa: E402
from tools.photo_review import LOOKS_RIGHT, QUARANTINE_FILE, read_restored  # noqa: E402

REPORT = ROOT / "docs" / "photo_quality.md"
VISUAL = DATA / "photo_visual_check.csv"
EVAL_LABELS = DATA / "eval_labels.txt"
RANK_LIMIT = 5
LOW_PERCENT = 10


# ---------- scores ----------

def score_photos(recipes, photo_vectors, photo_owner, prompt_vectors, lines):
    # One row per photo with its three scores. prompt_vectors: 「一張<dish>的照片」 of every recipe, in order.
    names = photo_vectors @ prompt_vectors.T
    pairs = photo_vectors @ photo_vectors.T
    rows = []
    for number, (owner, line) in enumerate(zip(photo_owner, lines)):
        same = [other for other in np.flatnonzero(photo_owner == owner) if other != number]
        own = names[number, owner]
        rows.append({
            "recipe": int(owner), "id": recipes[owner]["id"], "title": recipes[owner]["title"], "line": line,
            "name": float(own), "same": float(pairs[number, same].mean()) if same else None,
            "rank": int(1 + (names[number] > own).sum()), "looks_like": recipes[int(names[number].argmax())]["title"]})
    return rows


def limits(rows):
    # The name and same scores below which a photo is uncertain.
    same = [row["same"] for row in rows if row["same"] is not None]
    return (float(np.percentile([row["name"] for row in rows], LOW_PERCENT)) if rows else 0.0,
            float(np.percentile(same, LOW_PERCENT)) if same else 0.0)


def read_visual(path=VISUAL):
    # {photo line: (looks right, note)} of the photos that were looked at.
    if not path.is_file():
        return {}
    with path.open(encoding="utf-8-sig", newline="") as file:
        return {row["照片"]: (row["看圖結果"] == "正確", row["說明"]) for row in csv.DictReader(file)}


def judge(rows, visual, restored=frozenset()):
    # Adds "off" (switched off), "suggested" (looks right, only a score caught it) and "reason" to every row.
    low_name, low_same = limits(rows)
    for row in rows:
        causes = []
        if row["rank"] > RANK_LIMIT:
            causes.append(f"菜名排名第 {row['rank']}（最像{row['looks_like']}）")
        if row["name"] < low_name:
            causes.append(f"和菜名的相似度低（{row['name']:.3f}）")
        if row["same"] is not None and row["same"] < low_same:
            causes.append(f"和同一道菜的其他照片不像（{row['same']:.3f}）")
        right, note = visual.get(row["line"], (None, ""))
        wrong = right is False
        row["off"] = row["line"] not in restored and row["line"] is not None and (wrong or bool(causes))
        row["suggested"] = row["off"] and right is True
        first = [f"看圖不正確：{note}"] if wrong else [f"{LOOKS_RIGHT}：看圖是這道菜，只是分數低"] if right else []
        row["reason"] = "；".join(first + causes)
        row["scores"] = causes
    return rows


def write_quarantine(rows, restored, path=QUARANTINE_FILE):
    lines = sorted(f"{row['line']}\t{row['reason']}" for row in rows if row["off"])
    path.write_text(
        "# 停用的照片：每行一張，格式是「照片<Tab>原因」。網站和索引不用這些照片，檔案沒有刪除；刪掉一行就會恢復。\n"
        + "".join(line + "\n" for line in lines)
        + "".join(f"{RESTORED}{line}\n" for line in sorted(restored)), encoding="utf-8")


# ---------- report ----------

def picture(image, height=90):
    # A clickable thumbnail, with the path relative to docs/.
    address = quote(("../data/" if image.startswith("external/") else "../web/") + image)
    return f'<a href="{address}"><img src="{address}" height="{height}"></a>'


def cell(text):
    return str(text).replace("|", "／")


def cause_summary(rows):
    # Why every photo of a dish is switched off, the most common reason first.
    counts = {}
    for row in rows:
        reason = row["reason"].split("；")[0]
        counts[reason] = counts.get(reason, 0) + 1
    return "；".join(f"{reason}（{count} 張）" for reason, count in sorted(counts.items(), key=lambda item: -item[1]))


def eval_errors(path=EVAL_LABELS):
    # Test photos whose label in the dataset was wrong: [(photo, recipe id or "", what it shows)].
    if not path.is_file():
        return []
    notes = {line.split("#")[0].partition("=")[0].strip(): line.partition("#")[2].strip()
             for line in path.read_text(encoding="utf-8").splitlines()}
    return [(photo, recipe_id, notes[photo]) for photo, recipe_id in read_photo_list(path).items()]


def report(rows, recipes, visual, wrong_tests=()):
    low_name, low_same = limits(rows)
    dishes = {}
    for row in rows:
        dishes.setdefault(row["id"], []).append(row)
    off = [row for row in rows if row["off"]]
    suggested = [row for row in off if row["suggested"]]
    empty = [items for items in dishes.values() if all(row["off"] for row in items)]
    returning = [items for items in empty if any(row["suggested"] for row in items)]
    nothing = [items for items in empty if not any(row["suggested"] for row in items)]
    before = [recipe for recipe in recipes if recipe["id"] not in dishes]
    lines = [
        "# 照片品質檢查", "",
        "由 `py tools/photo_quality.py` 產生。停用的照片沒有刪除，只是網站和索引不用（`data/photo_quarantine.txt`）。", "",
        "## 1. 摘要", "",
        "| 項目 | 數量 |", "| --- | ---: |",
        f"| 檢查的照片 | {len(rows)} 張（{len(dishes)} 道菜） |",
        f"| 停用的照片 | {len(off)} 張 |",
        f"| 　其中看圖就不正確 | {len(off) - len(suggested)} 張 |",
        f"| 　其中看圖正確、只是分數低（建議加回） | {len(suggested)} 張 |",
        f"| 繼續使用的照片 | {len(rows) - len(off)} 張 |",
        f"| 一張正確照片都沒有的菜（第 2 節，等你決定） | {len(nothing)} 道 |",
        f"| 現在沒有照片、加回建議的照片就有的菜 | {len(returning)} 道 |",
        f"| 原本就沒有照片的菜 | {len(before)} 道 |", "",
        "每張照片的三個分數和判斷標準：", "",
        f"- (a) 和「一張〈菜名〉的照片」的相似度：在全部照片的後 {LOW_PERCENT}%（低於 {low_name:.3f}）就是不確定。",
        f"- (b) 和同一道菜其他照片的平均相似度：在後 {LOW_PERCENT}%（低於 {low_same:.3f}）就是不確定。只有一張照片的菜沒有這個分數。",
        f"- (c) {len(recipes)} 道菜名裡，自己的菜名排第幾：不在前 {RANK_LIMIT} 名就是不確定。",
        "- 看圖：三個分數分不出「很像但不是」的照片（例如墨西哥捲餅皮和牛肉捲餅），所以每張照片都另外看過一次，"
        "結果在 `data/photo_visual_check.csv`。", "",
        "| 抓到的方式 | 停用張數 |", "| --- | ---: |",
        f"| 三個分數有抓到 | {sum(1 for row in off if row['scores'])} |",
        f"| 分數沒抓到、看圖才發現 | {sum(1 for row in off if not row['scores'])} |", "",
        "**怎麼加回誤判的照片**：執行 `py tools/photo_review.py --serve`，勾「只看停用的照片」，把正確的照片取消勾選「停用」，"
        "按「儲存停用清單」，再重新啟動 `py app.py`。「建議加回的都取消停用」可以一次加回第 3 節的照片。", "",
        "## 2. 沒有正確照片的菜（等你決定）", "",
        "這些菜目前沒有刪除，也沒有改資料，只是不顯示照片。請決定每一道要：**刪掉這道菜**、**保留但不顯示照片**，還是**等你自己拍**"
        "（自己拍的照片放 `web/images/own/<食譜 ID>/`）。", "",
        f"### 2.1 照片全部停用（{len(nothing)} 道）", "",
        "| 菜名 | 食譜 ID | 原本幾張 | 為什麼都停用 |", "| --- | --- | ---: | --- |"]
    lines += [f"| {items[0]['title']} | {items[0]['id']} | {len(items)} | {cell(cause_summary(items))} |" for items in nothing]
    lines += ["", f"### 2.2 原本就沒有照片（{len(before)} 道）", "",
              "、".join(recipe["title"] for recipe in before) or "無", "",
              f"### 2.3 加回建議的照片就有照片（{len(returning)} 道）", "",
              "這些菜不用刪，只要同意加回第 3 節的照片："
              + ("、".join(items[0]["title"] for items in returning) or "無"), "",
              f"## 3. 建議加回的照片（{len(suggested)} 張）", "",
              "分數低所以先停用，但是看圖是這道菜。", "",
              "| 菜名 | 照片 | 檔名 | 停用原因 |", "| --- | --- | --- | --- |"]
    lines += [f"| {row['title']} | {picture(row['image'])} | {cell(row['line'].rsplit('/', 1)[-1])} | "
              f"{cell('；'.join(row['scores']))} |" for row in suggested]
    lines += ["", "## 4. 每道菜的停用照片", "", "點縮圖可以看大圖。(a)(b)(c) 是第 1 節的三個分數。"]
    for items in dishes.values():
        gone = [row for row in items if row["off"]]
        if not gone:
            continue
        kept = [row for row in items if not row["off"]]
        lines += ["", f"### {items[0]['title']}（{items[0]['id']}）：{len(items)} 張停用 {len(gone)} 張", ""]
        if kept:
            lines += ["繼續使用：" + " ".join(picture(row["image"], 60) for row in kept), ""]
        lines += ["| 照片 | 檔名 | (a) | (b) | (c) | 原因 |", "| --- | --- | ---: | ---: | ---: | --- |"]
        lines += [f"| {picture(row['image'])} | {cell(row['line'].split('/', 2)[-1])} | {row['name']:.3f} | "
                  + (f"{row['same']:.3f}" if row["same"] is not None else "—")
                  + f" | {row['rank']} | {cell(row['reason'])} |" for row in gone]
    clean = [items[0]["title"] for items in dishes.values() if not any(row["off"] for row in items)]
    lines += ["", f"## 5. 照片都沒有問題的菜（{len(clean)} 道）", "", "、".join(clean) or "無"]
    if wrong_tests:
        titles = {recipe["id"]: recipe["title"] for recipe in recipes}
        lines += ["", f"## 6. 標籤錯誤的測試照片（{len(wrong_tests)} 張，已處理）", "",
                  "`eval_photos/` 的測試照片來自同一個資料集，也有招牌、人、店面和其他料理。只看照片和標籤判斷，沒有參考模型答對或答錯。"
                  "清單在 `data/eval_labels.txt`：看得出是資料庫裡另一道菜的改到那道菜，其他的不再用來測試。", "",
                  "| 測試照片 | 看到的內容 | 處理 |", "| --- | --- | --- |"]
        lines += [f"| {cell(name.removeprefix('dataset/'))} | {cell(note)} | {'改標為' + titles.get(recipe_id, recipe_id) if recipe_id else '不使用'} |"
                  for name, recipe_id, note in wrong_tests]
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="檢查每張照片是不是這道菜，停用不確定的照片")
    parser.add_argument("--report", action="store_true", help="只重寫 docs/photo_quality.md，不改停用清單")
    parser.add_argument("--device", choices=("cpu", "cuda"))
    args = parser.parse_args(argv)
    from encoders import load_config, make_encoder
    from catalog import photo_file
    from retrieval import CACHE_DIR, UNKNOWN_TEMPLATE, encode_photos, image_model, photo_hash, save_cache
    recipes = load_catalog(with_quarantined=True)["recipes"]
    dataset_lines = dataset_photo_lines()
    photos = [(number, photo) for number, recipe in enumerate(recipes) for photo in recipe["photos"]]
    lines = [photo_line(recipes[number]["id"], photo, dataset_lines) for number, photo in photos]
    encoder = make_encoder(load_config()["model"], args.device)
    print(f"正在用 {encoder.name} 檢查 {len(photos)} 張照片", flush=True)
    paths = [photo_file(photo["image"]) for _, photo in photos]
    keys = [photo_hash(path) for path in paths]
    vectors = encode_photos(encoder, paths, keys)
    # Kept with the index caches, so app.py does not encode a photo again when it is brought back.
    save_cache(CACHE_DIR / f"photos-{encoder.cache_name}.npz", photos=vectors, photo_keys=np.array(keys, dtype="U64"),
               image_model=np.array(image_model(encoder)))
    prompts = encoder.encode_texts([UNKNOWN_TEMPLATE.format(name=recipe["title"]) for recipe in recipes])
    owner = np.array([number for number, _ in photos], dtype=np.int64)
    rows = score_photos(recipes, vectors, owner, prompts, lines)
    visual, restored = read_visual(), read_restored()
    judge(rows, visual, restored)
    for row, (_, photo) in zip(rows, photos):
        row["image"] = photo["image"]
    if args.report:
        # Show the list as it is now, with the changes made by hand.
        current = read_quarantine()
        for row in rows:
            row["off"] = row["line"] in current
            row["suggested"] = row["off"] and row["suggested"]
            row["reason"] = current.get(row["line"], row["reason"])
    else:
        write_quarantine(rows, restored)
        print(f"已寫入 {QUARANTINE_FILE}：停用 {sum(1 for row in rows if row['off'])} 張")
    REPORT.write_text(report(rows, recipes, visual, eval_errors()), encoding="utf-8")
    print(f"已寫入 {REPORT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
