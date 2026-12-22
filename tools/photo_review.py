# Review page for the dish photos. docs/photo_review.html lists every dataset photo (index and test photos, and the
# unknown-food test photos) and every Wikimedia photo with its CLIP similarity to its own dish name. In each dish the
# least similar photos come first and the suspicious ones are marked red, so wrongly labelled photos are quick to
# find. Tick them and press 「匯出排除清單」 to write data/photo_exclude.txt, then run
#   py tools/import_dataset.py apply --unknown-per-class 3 --rebuild-index   # dataset photos
#   py tools/fetch_photos.py --per-dish 5 --clip --rebuild-index             # Wikimedia photos
# Excluded photos leave the index and the test set and are replaced by other photos of the same dish.
#
#   py tools/photo_review.py                       # write docs/photo_review.html (needs the CLIP packages)
#   py tools/photo_review.py --serve               # also serve it at http://127.0.0.1:8770/, where 「匯出」 writes
#                                                  # data/photo_exclude.txt directly (opened as a file it downloads)
#   py tools/photo_review.py --model openai-clip   # score with another model (default chinese-clip: the dish
#                                                  # names are Chinese)

import argparse
import html
import json
import os
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.download_datasets import RAW, SOURCES  # noqa: E402
from tools.import_dataset import EVAL, EXCLUDE, EXTERNAL, FOOD101_ZH, IMPORTED, read_exclusions  # noqa: E402

DATA = ROOT / "data"
WEB = ROOT / "web"
PAGE = ROOT / "docs" / "photo_review.html"
PORT = 8770
# A photo is marked red when its similarity is below this share of all photos (percentile), or this far below the
# median of its own dish.
RED_PERCENTILE = 15
RED_BELOW_MEDIAN = 0.05
SERVED = ("docs", "data/external", "eval_photos", "web/images")
KIND_LABELS = {"index": "索引", "eval": "測試", "unknown": "未知食物測試", "wikimedia": "Wikimedia", "excluded": "已排除"}


# ---------- photos to review ----------

def commons_file(url):
    # Commons file name from a https://commons.wikimedia.org/wiki/File:... page address.
    name = unquote(urlsplit(url or "").path.rsplit("/", 1)[-1])
    return name.removeprefix("File:").replace("_", " ") if name.startswith("File:") else ""


def wikimedia_line(recipe_id, file_name):
    return f"wikimedia/{recipe_id}/{file_name}"


def wikimedia_photos(recipe, web=WEB):
    # [(image path relative to web/, Commons file name, photo record or None for the main photo)] that exist.
    found = []
    credit = recipe.get("photo_source") or {}
    if recipe.get("image") and (web / recipe["image"]).is_file() and credit:
        found.append((recipe["image"], credit.get("file") or commons_file(credit.get("url")), None))
    for photo in recipe.get("photos", []):
        if photo.get("source_type") == "wikimedia" and (web / photo["image"]).is_file():
            found.append((photo["image"], photo.get("file") or commons_file(photo.get("url")), photo))
    return found


def review_items(recipes, external=EXTERNAL, eval_dir=EVAL, web=WEB, raw=RAW, excluded=frozenset()):
    # One item per photo: group (dish or unknown class), title used as the CLIP prompt, kind, file, exclusion line.
    titles = {recipe["id"]: recipe["title"] for recipe in recipes}
    items = []
    manifest = external / IMPORTED
    sources = json.loads(manifest.read_text(encoding="utf-8")).get("sources", {}) if manifest.is_file() else {}
    for key, line in sorted(sources.items()):
        kind, relative = key.split("/", 1)
        path = (external if kind == "index" else eval_dir) / relative
        if not path.is_file():
            continue
        _, dataset, name, _ = line.split("/", 3)
        if relative.startswith("_unknown/"):
            label = FOOD101_ZH.get(name, name) if dataset == "food101" else name
            items.append({"group": f"未知：{label}", "prompt": label, "kind": "unknown", "path": path, "line": line,
                          "source": f"{dataset}／{name}"})
            continue
        recipe_id = relative.split("/")[1] if kind == "index" else relative.split("/")[0]
        items.append({"group": f"{titles.get(recipe_id, recipe_id)}（{recipe_id}）", "prompt": titles.get(recipe_id, recipe_id),
                      "kind": kind, "path": path, "line": line, "source": f"{dataset}／{name}"})
    for recipe in recipes:
        for image, file_name, _ in wikimedia_photos(recipe, web):
            line = wikimedia_line(recipe["id"], file_name)
            items.append({"group": f"{recipe['title']}（{recipe['id']}）", "prompt": recipe["title"], "kind": "wikimedia",
                          "path": web / image, "line": line, "source": f"Wikimedia／{file_name}"})
    shown = {item["line"] for item in items}
    for line in sorted(excluded - shown):
        parts = line.split("/", 3)
        path = None
        if parts[0] == "dataset" and len(parts) == 4 and parts[1] in SOURCES:
            candidate = raw / SOURCES[parts[1]]["folder"] / parts[2] / parts[3]
            path = candidate if candidate.is_file() else None
        items.append({"group": "已排除（取消勾選就會恢復）", "prompt": None, "kind": "excluded", "path": path,
                      "line": line, "source": line})
    return items


def score_items(items, encoder, batch=32):
    # CLIP cosine similarity of every photo with its own name (None for excluded photos and missing files).
    from retrieval import read_photo
    prompts = sorted({item["prompt"] for item in items if item["prompt"]})
    text = dict(zip(prompts, encoder.encode_texts(prompts))) if prompts else {}
    todo = [item for item in items if item["prompt"] and item["path"] is not None]
    for start in range(0, len(todo), batch):
        chunk = todo[start:start + batch]
        vectors = encoder.encode_images([read_photo(item["path"]) for item in chunk])
        for item, vector in zip(chunk, vectors):
            item["score"] = float(vector @ text[item["prompt"]])
    for item in items:
        item.setdefault("score", None)
    return items


def mark_suspicious(items):
    scores = [item["score"] for item in items if item["score"] is not None]
    if not scores:
        return items
    cutoff = float(np.percentile(scores, RED_PERCENTILE))
    medians = {}
    for item in items:
        if item["score"] is not None:
            medians.setdefault(item["group"], []).append(item["score"])
    medians = {group: float(np.median(values)) for group, values in medians.items()}
    for item in items:
        score = item["score"]
        item["red"] = score is not None and (score < cutoff or score < medians[item["group"]] - RED_BELOW_MEDIAN)
    return items


# ---------- page ----------

def image_url(path, page_dir):
    return quote(os.path.relpath(path, page_dir).replace(os.sep, "/"))


def render(items, excluded, page=PAGE):
    groups = {}
    for item in items:
        groups.setdefault(item["group"], []).append(item)
    for members in groups.values():
        members.sort(key=lambda item: (item["score"] is None, item["score"] if item["score"] is not None else 0))

    def lowest(entry):
        group, members = entry
        values = [item["score"] for item in members if item["score"] is not None]
        return (group.startswith("已排除"), min(values) if values else 9)

    sections = []
    for group, members in sorted(groups.items(), key=lowest):
        cards = []
        for item in members:
            checked = " checked" if item["line"] in excluded else ""
            red = " is-red" if item.get("red") else ""
            score = f"{item['score']:.3f}" if item["score"] is not None else "—"
            photo = (f'<img src="{image_url(item["path"], page.parent)}" alt="" loading="lazy">' if item["path"] is not None
                     else '<span class="gone">檔案已刪除</span>')
            cards.append(
                f'<label class="card{red}" title="{html.escape(item["source"])}">{photo}'
                f'<span class="row"><input type="checkbox" data-line="{html.escape(item["line"])}"{checked}>'
                f'<b>{score}</b><small>{KIND_LABELS[item["kind"]]}</small></span>'
                f'<small class="file">{html.escape(item["source"])}</small></label>')
        reds = sum(1 for item in members if item.get("red"))
        sections.append(f'<section data-reds="{reds}"><h2>{html.escape(group)} <small>{len(members)} 張'
                        + (f'，標紅 {reds} 張' if reds else "") + f'</small></h2><div class="grid">{"".join(cards)}</div></section>')
    total = len(items)
    reds = sum(1 for item in items if item.get("red"))
    return PAGE_TEMPLATE.format(total=total, reds=reds, percentile=RED_PERCENTILE, below=RED_BELOW_MEDIAN,
                                sections="\n".join(sections))


PAGE_TEMPLATE = """<!doctype html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>照片審核</title>
<style>
body {{ font-family: system-ui, "Noto Sans TC", "Microsoft JhengHei", sans-serif; margin: 0; background: #f7f4ee; color: #2a2a2a; }}
header {{ position: sticky; top: 0; z-index: 2; background: #1f4d3a; color: #fff; padding: 12px 20px; display: flex; flex-wrap: wrap; gap: 12px; align-items: center; }}
header h1 {{ font-size: 1.1rem; margin: 0 12px 0 0; }}
header button, header label {{ font: inherit; }}
header button {{ background: #c8442f; color: #fff; border: 0; border-radius: 6px; padding: 6px 14px; cursor: pointer; }}
#status {{ font-size: .9rem; }}
.help {{ padding: 10px 20px; font-size: .9rem; line-height: 1.6; }}
.help code {{ background: #fff; padding: 1px 5px; border-radius: 4px; }}
section {{ padding: 4px 20px 12px; }}
h2 {{ font-size: 1rem; margin: 14px 0 8px; }}
h2 small {{ font-weight: normal; color: #666; }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 10px; }}
.card {{ display: flex; flex-direction: column; background: #fff; border: 2px solid #e4dfd4; border-radius: 8px; overflow: hidden; cursor: pointer; }}
.card img, .card .gone {{ width: 100%; height: 130px; object-fit: cover; display: block; background: #eee; }}
.card .gone {{ display: grid; place-items: center; color: #888; font-size: .85rem; }}
.card .row {{ display: flex; gap: 6px; align-items: center; padding: 5px 8px 0; }}
.card .row small {{ margin-left: auto; color: #666; }}
.card .file {{ padding: 2px 8px 6px; color: #777; font-size: .72rem; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; }}
.card.is-red {{ border-color: #d23a2a; background: #fff1ef; }}
.card.is-red b {{ color: #d23a2a; }}
.card:has(input:checked) {{ opacity: .55; outline: 3px solid #1f4d3a; }}
body.only-red .card:not(.is-red):not(:has(input:checked)) {{ display: none; }}
body.only-red section[data-reds="0"]:not(:has(input:checked)) {{ display: none; }}
</style>
</head>
<body>
<header>
  <h1>照片審核</h1>
  <span>共 {total} 張，標紅 {reds} 張，已勾選 <b id="count">0</b> 張</span>
  <label><input type="checkbox" id="only-red"> 只看標紅和已勾選</label>
  <button type="button" id="export">匯出排除清單</button>
  <span id="status" role="status"></span>
</header>
<p class="help">
  數字是照片和自己菜名的 CLIP 相似度（越低越可能標錯）。每道菜由低到高排列；相似度低於全部照片第 {percentile} 百分位、或比同一道菜的中位數低 {below} 以上的照片標紅。
  勾選標錯的照片後按「匯出排除清單」：用 <code>py tools/photo_review.py --serve</code> 開的頁面會直接寫入 <code>data/photo_exclude.txt</code>；直接開檔案時會下載 <code>photo_exclude.txt</code>，請放到 <code>data/</code>。
  之後執行 <code>py tools/import_dataset.py apply --unknown-per-class 3 --rebuild-index</code>（資料集照片）和 <code>py tools/fetch_photos.py --per-dish 5 --clip --rebuild-index</code>（Wikimedia 照片），被排除的照片會從索引和測試集移除，並用同一道菜的其他照片補足張數。
</p>
{sections}
<script>
const boxes = [...document.querySelectorAll("input[data-line]")];
const status = document.getElementById("status");
function count() {{ document.getElementById("count").textContent = new Set(boxes.filter((box) => box.checked).map((box) => box.dataset.line)).size; }}
boxes.forEach((box) => box.addEventListener("change", count));
document.getElementById("only-red").addEventListener("change", (event) => document.body.classList.toggle("only-red", event.target.checked));
document.getElementById("export").addEventListener("click", async () => {{
  const lines = [...new Set(boxes.filter((box) => box.checked).map((box) => box.dataset.line))].sort();
  const text = "# 照片審核頁匯出的排除清單：每行一張照片\\n" + lines.join("\\n") + "\\n";
  if (location.protocol.startsWith("http")) {{
    try {{
      const response = await fetch("/save-exclude", {{ method: "POST", headers: {{ "Content-Type": "text/plain; charset=utf-8" }}, body: text }});
      if (response.ok) {{ status.textContent = `已寫入 data/photo_exclude.txt（${{lines.length}} 張）`; return; }}
    }} catch {{ /* not served by photo_review.py: download instead */ }}
  }}
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([text], {{ type: "text/plain" }}));
  link.download = "photo_exclude.txt";
  link.click();
  URL.revokeObjectURL(link.href);
  status.textContent = `已下載 photo_exclude.txt（${{lines.length}} 張），請放到 data/photo_exclude.txt`;
}});
count();
</script>
</body>
</html>
"""


def build(encoder, page=PAGE, exclude=EXCLUDE, catalog_path=DATA / "catalog.json", **paths):
    recipes = json.loads(catalog_path.read_text(encoding="utf-8"))["recipes"]
    excluded = read_exclusions(exclude)
    items = mark_suspicious(score_items(review_items(recipes, excluded=excluded, **paths), encoder))
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(render(items, excluded, page), encoding="utf-8")
    return items


# ---------- serving ----------

class ReviewHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = unquote(urlsplit(self.path).path).lstrip("/") or "docs/photo_review.html"
        file = (ROOT / path).resolve()
        allowed = any(file.is_relative_to((ROOT / folder).resolve()) for folder in SERVED)
        if not allowed or not file.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        body = file.read_bytes()
        kind = {".html": "text/html; charset=utf-8", ".webp": "image/webp", ".png": "image/png"}.get(
            file.suffix.lower(), "image/jpeg")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        size = int(self.headers.get("Content-Length", "0"))
        if urlsplit(self.path).path != "/save-exclude" or not 0 < size <= 2 * 1024 * 1024:
            self.send_error(HTTPStatus.BAD_REQUEST)
            return
        text = self.rfile.read(size).decode("utf-8")
        lines = [line.strip() for line in text.splitlines()]
        if any(line and not line.startswith(("#", "dataset/", "wikimedia/")) for line in lines):
            self.send_error(HTTPStatus.BAD_REQUEST)
            return
        self.server.exclude.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
        self.send_response(HTTPStatus.NO_CONTENT)
        self.end_headers()

    def log_message(self, *args):
        pass


def serve(port=PORT, exclude=EXCLUDE):
    server = ThreadingHTTPServer(("127.0.0.1", port), ReviewHandler)
    server.exclude = exclude
    print(f"照片審核頁：http://127.0.0.1:{server.server_port}/docs/photo_review.html（Ctrl+C 結束）", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def main(argv=None):
    parser = argparse.ArgumentParser(description="產生照片審核頁，勾選標錯的照片後匯出 data/photo_exclude.txt")
    parser.add_argument("--model", default="chinese-clip", help="計算相似度的模型（預設 chinese-clip）")
    parser.add_argument("--device", choices=("cpu", "cuda"))
    parser.add_argument("--serve", action="store_true", help=f"產生後在 http://127.0.0.1:{PORT}/ 開啟，匯出時直接寫入檔案")
    parser.add_argument("--no-build", action="store_true", help="不重新計算，只開啟現有的審核頁（搭配 --serve）")
    args = parser.parse_args(argv)
    if not args.no_build:
        try:
            from encoders import make_encoder
            encoder = make_encoder(args.model, args.device)
        except ModuleNotFoundError as error:
            print(f"缺少模型套件（{error.name}），請先執行 py -m pip install -r requirements.txt", file=sys.stderr)
            return 1
        items = build(encoder)
        print(f"已寫入 {PAGE}：{len(items)} 張照片，標紅 {sum(1 for item in items if item.get('red'))} 張")
    if args.serve:
        serve()
    return 0


if __name__ == "__main__":
    sys.exit(main())
