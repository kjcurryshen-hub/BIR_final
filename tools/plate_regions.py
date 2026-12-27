# The bento photos of data/plate_photos.json: examples for plates.py and the results of the program on them.
#
#   py tools/plate_regions.py <folder>             # rebuild data/plate_regions.npz: the regions of the photos as vectors
#   py tools/plate_regions.py <folder> --results   # rebuild data/plate_results.json: the foods plates.py finds, for evaluate.py
#
# <folder> holds the photos as <id>.jpg, downloaded from the "page" addresses in data/plate_photos.json (they are not in the
# repository). Every region was named by looking at it ("regions": the id of a food of data/side_dishes.json, "bg" for the
# background, "-" when it cannot be named for sure). plates.py compares the regions of a new photo with these; nothing is
# trained. After changing the photos, name the regions again. After any change of plates.py, data/side_dishes.json or the
# regions, rebuild the results (about 40 seconds per photo with two threads; every photo is saved at once, a second run goes on
# where the first one stopped) and run py evaluate.py --plate.

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import catalog  # noqa: E402
import plates  # noqa: E402

SMALL = 64   # the masks are only kept for the evaluation


def save_regions(path, rows, whole, texts, text_vectors, out=sys.stdout):
    # rows: per photo (masks, quality, box vectors, grey vectors), in the order of data/plate_photos.json. Half precision
    # keeps the file small.
    masks = np.concatenate([row[0] for row in rows])
    step = plates.MASK // SMALL
    small = masks.reshape(len(masks), SMALL, step, SMALL, step).mean(axis=(2, 4)) >= 0.5
    np.savez_compressed(path, masks=np.packbits(small, axis=-1), quality=np.concatenate([row[1] for row in rows]).astype(np.float16),
                        photo=np.concatenate([[number] * len(row[0]) for number, row in enumerate(rows)]).astype(np.int16),
                        box=np.concatenate([row[2] for row in rows]).astype(np.float16),
                        grey=np.concatenate([row[3] for row in rows]).astype(np.float16), whole=np.asarray(whole).astype(np.float16),
                        texts=np.array(texts), text_vectors=np.asarray(text_vectors).astype(np.float16))
    print(f"已儲存 {len(rows)} 張便當照片的 {len(masks)} 個區塊：{path}（{path.stat().st_size / 1e6:.1f} MB）", file=out)


def name_texts():
    side_dishes = catalog.load_side_dishes(catalog.load_catalog()["recipes"])
    names = [name for side in side_dishes["sides"] for name in side["names"]] + side_dishes["background"]
    return list(dict.fromkeys(plates.prompts(names) + plates.BENTO_TEXTS))


def cut_photo(image, segmenter, encoder):
    masks, quality = segmenter.masks(segmenter.look(image))
    masks = masks > 0
    kept = plates.distinct_masks(masks, quality)
    pictures = [plates.cut_out(image, mask) for mask in masks[kept]]
    return masks[kept], quality[kept], *(encoder.encode_images([pair[number] for pair in pictures]) for number in (0, 1))


def save_results(path, photos, mark):
    # photos: {photo id: ids of the foods, the surest first}. mark: plates.settings_mark.
    lines = ",\n".join(f"  {json.dumps(name)}: {json.dumps(foods)}" for name, foods in sorted(photos.items()))
    note = "plates.py 在 data/plate_photos.json 每張照片上列出的菜，由 py tools/plate_regions.py <照片資料夾> --results 產生"
    path.write_text(f'{{"note": {json.dumps(note, ensure_ascii=False)},\n "settings": "{mark}",\n "photos": {{\n{lines}\n }}}}\n', encoding="utf-8", newline="\n")


def read_photos(folder, reader, path=catalog.DATA / plates.RESULTS, out=sys.stdout):
    # Runs the program on every photo as the chat page does, without the examples of the same photographer.
    reader.prepare()
    examples, mark = reader.examples, plates.settings_mark(reader.sides)
    stored = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    known = {photo["id"] for photo in examples.photos}
    photos = {name: foods for name, foods in stored.get("photos", {}).items() if name in known} if stored.get("settings") == mark else {}
    for number, photo in enumerate(examples.photos):
        if photo["id"] in photos:
            continue
        same = examples.photographer[examples.photo] == examples.photographer[number]
        with Image.open(Path(folder) / f"{photo['id']}.jpg") as image:
            found = reader.read(image.convert("RGB"), skip=same)
        photos[photo["id"]] = [item["id"] for item in found["items"]]
        save_results(path, photos, mark)
        print(f"{photo['id']}：{'、'.join(photos[photo['id']])}", file=out, flush=True)
    return photos


def load_reader():
    # Only the small Chinese-CLIP model names the regions, so the search index is not needed.
    from types import SimpleNamespace
    from encoders import make_encoder
    index = SimpleNamespace(encoder=make_encoder(plates.MODEL), model=plates.MODEL)
    return plates.PlateReader(index, catalog.load_side_dishes(catalog.load_catalog()["recipes"]))


def main(folder):
    from encoders import make_encoder
    photos = json.loads((catalog.DATA / plates.PHOTOS).read_text(encoding="utf-8"))["photos"]
    segmenter, encoder = plates.Segmenter(), make_encoder(plates.MODEL)
    rows, whole = [], []
    for photo in photos:
        image = Image.open(Path(folder) / f"{photo['id']}.jpg").convert("RGB")
        rows.append(cut_photo(image, segmenter, encoder))
        whole.append(encoder.encode_images([image])[0])
        if len(rows[-1][0]) != len(photo["regions"]):
            print(f"{photo['id']}：切出 {len(rows[-1][0])} 塊，但標了 {len(photo['regions'])} 塊，請重新標記。")
            return 1
    texts = name_texts()
    save_regions(catalog.DATA / plates.REGIONS, rows, whole, texts, encoder.encode_texts(texts))
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="便當照片的範例區塊，以及程式在這些照片上的結果")
    parser.add_argument("folder", help="照片資料夾（<編號>.jpg，從 data/plate_photos.json 的網址下載）")
    parser.add_argument("--results", action="store_true", help="重算 data/plate_results.json，中斷後再執行會接著做")
    arguments = parser.parse_args()
    if arguments.results:
        read_photos(arguments.folder, load_reader())
    else:
        sys.exit(main(arguments.folder))
