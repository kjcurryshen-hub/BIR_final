# Save the CLIP vectors of the photos that are in the repository to data/photo_vectors.npz.
#
#   py tools/save_vectors.py
#
# The first start of py app.py on a new computer then reads these vectors instead of encoding every photo again, which
# takes several minutes without a graphics card. Dataset photos (data/external/, not in the repository) are left out.
# Run it after photos were added or removed. A photo that is missing in the file is simply encoded at the next start.

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import catalog  # noqa: E402
from retrieval import SAVED_VECTORS, ClipIndex, image_model, photo_hash  # noqa: E402


def save_vectors(index, path, out=sys.stdout):
    # Returns the number of photos saved. Half precision keeps the file small; similarities change by less than 0.001.
    rows = [number for number, image in enumerate(index.photo_images) if not image.startswith("external/")]
    keys = [photo_hash(catalog.photo_file(index.photo_images[number])) for number in rows]
    np.savez_compressed(path, photos=index.photo_vectors[rows].astype(np.float16), photo_keys=np.array(keys, dtype="U64"),
                        image_model=np.array(image_model(index.encoder)))
    print(f"已儲存 {len(rows)} 張照片的向量：{path}（{path.stat().st_size / 1e6:.1f} MB）", file=out)
    return len(rows)


if __name__ == "__main__":
    save_vectors(ClipIndex(catalog.load_catalog()["recipes"]), catalog.DATA / SAVED_VECTORS)
