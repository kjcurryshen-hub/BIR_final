# Rebuild data/plate_regions.npz: the regions of the bento photos in data/plate_photos.json as vectors.
#
#   py tools/plate_regions.py <folder>
#
# <folder> holds the photos as <id>.jpg, downloaded from the "page" addresses in data/plate_photos.json (they are not in the
# repository). Every region was named by looking at it ("regions": the id of a food of data/side_dishes.json, "bg" for the
# background, "-" when it cannot be named for sure). plates.py compares the regions of a new photo with these; nothing is
# trained. After changing the photos or the way plates.py cuts them, name the regions again and run py evaluate.py --plate.

import json
import sys
from pathlib import Path

import numpy as np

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
    masks, quality = segmenter.masks(image)
    kept = plates.distinct_masks(masks, quality)
    pictures = [plates.cut_out(image, mask) for mask in masks[kept]]
    return masks[kept], quality[kept], *(encoder.encode_images([pair[number] for pair in pictures]) for number in (0, 1))


def main(folder):
    from PIL import Image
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
    if len(sys.argv) != 2:
        sys.exit("用法：py tools/plate_regions.py <照片資料夾>")
    sys.exit(main(sys.argv[1]))
