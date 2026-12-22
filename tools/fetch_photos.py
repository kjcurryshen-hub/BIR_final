"""Download the missing dish photos from Wikimedia Commons.

Run it once on your own computer (normal internet connection) from the project folder:

    py tools/fetch_photos.py            # first usable candidate for each dish
    py tools/fetch_photos.py --clip     # download up to 3 candidates and let CLIP pick the best match
    py tools/fetch_photos.py --reject stinky-tofu   # photo is wrong: delete it and try the next candidate

Candidates come from data/photo_manifest.json (Wikidata images and Commons search results, all with free
licenses). The script saves web/images/dishes/<id>.webp, writes the author and license into
data/catalog.json, and builds photo_review.html so you can check every new photo by eye.
"""

import argparse
import html
import io
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "web" / "images" / "dishes"
STATE = DATA / "photo_state.json"
# Wikimedia asks automated clients to identify themselves. Add your own contact with
# the environment variable BIR_CONTACT if you like (for example an e-mail address).
USER_AGENT = "BIRFinalProject-photo-fetch/3.0 (student course project; " + os.environ.get("BIR_CONTACT", "no contact given") + ")"
PAUSE = 1.5


def fetch(url, tries=4):
    for attempt in range(tries):
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code in (429, 503) and attempt + 1 < tries:
                wait = int(error.headers.get("Retry-After") or 0) or 10 * (attempt + 1)
                print(f"  伺服器請稍等，{wait} 秒後重試…")
                time.sleep(min(wait, 120))
                continue
            raise
    raise RuntimeError("下載失敗")


def thumb_url(filename, width=720):
    return "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(filename) + f"?width={width}"


def to_webp(raw, path):
    with Image.open(io.BytesIO(raw)) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
        image.thumbnail((720, 720))
        path.parent.mkdir(parents=True, exist_ok=True)
        image.save(path, "WEBP", quality=80)


def clip_pick(english, images):
    from sentence_transformers import SentenceTransformer
    text_model = SentenceTransformer("sentence-transformers/clip-ViT-B-32-multilingual-v1")
    image_model = SentenceTransformer("clip-ViT-B-32")
    text = text_model.encode([f"a photo of {english}, Taiwanese food"], normalize_embeddings=True)[0]
    vectors = image_model.encode(images, normalize_embeddings=True)
    scores = vectors @ text
    return int(scores.argmax()), [round(float(s), 3) for s in scores]


def update_catalog(credits):
    path = DATA / "catalog.json"
    catalog = json.loads(path.read_text(encoding="utf-8"))
    for recipe in catalog["recipes"]:
        if recipe["id"] in credits:
            recipe["photo_source"] = dict(credits[recipe["id"]], source_type="wikimedia", dataset=None)
            recipe["image"] = f"images/dishes/{recipe['id']}.webp"
    path.write_text(json.dumps(catalog, ensure_ascii=False, indent=1), encoding="utf-8")


def review_page(credits):
    rows = []
    for did, credit in sorted(credits.items()):
        rows.append(f'<figure><img src="web/images/dishes/{html.escape(did)}.webp"><figcaption><b>{html.escape(credit.get("title", did))}</b>'
                    f' <code>{html.escape(did)}</code><br>{html.escape(credit["credit"])} · {html.escape(credit["license"])}</figcaption></figure>')
    page = ("<!doctype html><meta charset=utf-8><title>照片檢查</title><style>body{font-family:sans-serif;display:grid;"
            "grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px;padding:12px}img{width:100%;height:180px;object-fit:cover}"
            "figure{margin:0}</style><h1 style='grid-column:1/-1'>新下載的照片：不對的請執行 py tools/fetch_photos.py --reject &lt;id&gt;</h1>"
            + "".join(rows))
    (ROOT / "photo_review.html").write_text(page, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--clip", action="store_true", help="download up to 3 candidates per dish and let CLIP choose")
    parser.add_argument("--reject", nargs="*", default=[], help="dish ids whose photo is wrong")
    parser.add_argument("--only", nargs="*", help="only these dish ids")
    args = parser.parse_args()

    manifest = json.loads((DATA / "photo_manifest.json").read_text(encoding="utf-8"))
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"rejected": {}, "credits": {}}
    for did in args.reject:
        photo = OUT / f"{did}.webp"
        if did in state["credits"]:
            state["rejected"].setdefault(did, []).append(state["credits"].pop(did)["file"])
        photo.unlink(missing_ok=True)
        print(f"已刪除 {did} 的照片，會改試下一個候選。")

    todo = [did for did in manifest if not (OUT / f"{did}.webp").exists() and (not args.only or did in args.only)]
    print(f"需要下載照片的料理：{len(todo)} 道")
    for n, did in enumerate(todo, 1):
        entry = manifest[did]
        candidates = [c for c in entry["candidates"] if c["file"] not in state["rejected"].get(did, [])]
        if not candidates:
            print(f"[{n}/{len(todo)}] {entry['title']}：沒有其他候選照片")
            continue
        picked, images, raws = None, [], []
        for candidate in candidates[: 3 if args.clip else 1]:
            try:
                raw = fetch(thumb_url(candidate["file"]))
                image = Image.open(io.BytesIO(raw)).convert("RGB")
                images.append(image); raws.append((candidate, raw))
            except Exception as error:  # keep going with the other dishes
                print(f"  {candidate['file']} 下載失敗：{error}")
            time.sleep(PAUSE)
        if not raws:
            continue
        index = 0
        if args.clip and len(raws) > 1:
            index, scores = clip_pick(entry["english"], images)
            print(f"  CLIP 分數 {scores}，選第 {index + 1} 張")
        picked, raw = raws[index]
        to_webp(raw, OUT / f"{did}.webp")
        state["credits"][did] = {"url": picked["page"], "credit": picked["credit"], "license": picked["license"],
                                 "license_url": picked["license_url"], "file": picked["file"], "title": entry["title"]}
        print(f"[{n}/{len(todo)}] {entry['title']}：{picked['file']}")
        STATE.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")

    credits = {did: {k: v for k, v in c.items() if k in ("url", "credit", "license", "license_url")}
               for did, c in state["credits"].items() if (OUT / f"{did}.webp").exists()}
    update_catalog(credits)
    review_page({did: c for did, c in state["credits"].items() if (OUT / f"{did}.webp").exists()})
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    print("完成。請打開 photo_review.html 檢查照片；之後重新啟動 app.py，CLIP 會自動重建索引。")


if __name__ == "__main__":
    sys.exit(main())
