# Download the public food photo datasets that tools/import_dataset.py maps onto our recipes.
#
#   py tools/download_datasets.py                          # both datasets
#   py tools/download_datasets.py --only food101           # one dataset (tw-dataset-2024 or food101)
#   py tools/download_datasets.py --inventory              # only rewrite docs/dataset_inventory.md
#
# Photos are saved as data/external/raw/<dataset>/<class>/<file> (data/external/ is in .gitignore).
# Files already on disk are skipped, so an interrupted download can simply be run again.
#
#   tw-dataset-2024  treeleaves30760/tw-dataset-2024, only the foods/ category (39 classes x 50 Flickr photos).
#                    The dataset is gated: log in to Hugging Face and accept its conditions first.
#   food101          ethz/food101, only the validation split (101 classes x 250 photos), read as a stream so
#                    the 1.3 GB of parquet files are not kept in the Hugging Face cache.
#
# Needs: py -m pip install huggingface_hub datasets

import argparse
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "external" / "raw"
INVENTORY = ROOT / "docs" / "dataset_inventory.md"
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif"}

# name: Hugging Face repository, the folder under RAW that holds one sub-folder per class, and how the
# photos may be used. "unmatched_role" is the role tools/import_dataset.py map guesses for a class that matches
# no recipe: Food-101 is mostly non-Taiwanese food (unknown), while an unmatched Taiwanese food is left blank
# because it may still be a dish we have under another name.
SOURCES = {
    "tw-dataset-2024": {
        "repo": "treeleaves30760/tw-dataset-2024",
        "folder": Path("tw-dataset-2024") / "foods",
        "part": "foods/ 類別",
        "license": "學術研究、非商業使用（照片來自 Flickr，著作權屬原作者）",
        "url": "https://huggingface.co/datasets/treeleaves30760/tw-dataset-2024",
        "unmatched_role": "",
    },
    "food101": {
        "repo": "ethz/food101",
        "folder": Path("food101"),
        "part": "validation split",
        "license": "學術研究使用（Food-101，照片來自 foodspotting.com）",
        "url": "https://huggingface.co/datasets/ethz/food101",
        "unmatched_role": "unknown",
    },
}

GATED_HELP = """沒有權限下載 {repo}。這個資料集需要登入 Hugging Face 並接受使用條件：
  1. 用瀏覽器開 {url} ，登入後按「Agree and access repository」接受條件。
  2. 到 https://huggingface.co/settings/tokens 建立一個 Read 權限的 token。
  3. 在這台電腦執行  py -c "from huggingface_hub import login; login()"  並貼上 token。
  4. 再執行一次  py tools/download_datasets.py --only {name}"""


def class_folder(name, raw=RAW):
    return raw / SOURCES[name]["folder"]


def image_files(folder):
    return sorted(file for file in folder.iterdir() if file.is_file() and file.suffix.lower() in IMAGE_SUFFIXES)


def class_counts(name, raw=RAW):
    # {class name: number of photos} for a downloaded dataset; empty when it is not on disk.
    folder = class_folder(name, raw)
    if not folder.is_dir():
        return {}
    counts = {}
    for child in sorted(folder.iterdir()):
        if child.is_dir():
            count = len(image_files(child))
            if count:
                counts[child.name] = count
    return counts


def image_suffix(raw_bytes):
    # File extension from the first bytes of an encoded image (Food-101 is JPEG, but do not assume it).
    if raw_bytes[:3] == b"\xff\xd8\xff":
        return ".jpg"
    if raw_bytes[:8] == b"\x89PNG\r\n\x1a\n":
        return ".png"
    if raw_bytes[:4] == b"RIFF" and raw_bytes[8:12] == b"WEBP":
        return ".webp"
    return ".jpg"


def write_atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".part")
    temporary.write_bytes(data)
    temporary.replace(path)


def is_gated_error(error):
    # True for "not logged in" or "conditions not accepted" errors from huggingface_hub.
    names = {cls.__name__ for cls in type(error).__mro__}
    if names & {"GatedRepoError", "RepositoryNotFoundError"}:
        return True
    status = getattr(getattr(error, "response", None), "status_code", None)
    return status in (401, 403)


def download_tw_dataset(raw=RAW, limit=None, out=sys.stdout):
    # Only the photos inside foods/<class>/ are fetched (not attractions/ or the arrow copy of foods).
    from huggingface_hub import HfApi, snapshot_download

    source = SOURCES["tw-dataset-2024"]
    files = HfApi().list_repo_files(source["repo"], repo_type="dataset")
    wanted, taken = [], Counter()
    for name in sorted(files):
        parts = name.split("/")
        if len(parts) == 3 and parts[0] == "foods" and Path(parts[2]).suffix.lower() in IMAGE_SUFFIXES:
            if limit and taken[parts[1]] >= limit:
                continue
            taken[parts[1]] += 1
            wanted.append(name)
    print(f"tw-dataset-2024：foods 共 {len(taken)} 類、{len(wanted)} 張，下載到 {raw / 'tw-dataset-2024'}", file=out, flush=True)
    snapshot_download(source["repo"], repo_type="dataset", allow_patterns=wanted,
                      local_dir=raw / "tw-dataset-2024", max_workers=8)


def download_food101(raw=RAW, limit=None, out=sys.stdout):
    # Streams the validation split and writes each photo's original bytes as <class>/<row number>.jpg.
    from datasets import Image, load_dataset

    data = load_dataset(SOURCES["food101"]["repo"], split="validation", streaming=True)
    names = data.features["label"].names
    data = data.cast_column("image", Image(decode=False))
    folder = class_folder("food101", raw)
    counts, saved = Counter(), 0
    print(f"food101：validation split（{len(names)} 類），下載到 {folder}", file=out, flush=True)
    for row, example in enumerate(data):
        name = names[example["label"]]
        if limit and counts[name] >= limit:
            continue
        counts[name] += 1
        encoded = example["image"]["bytes"]
        path = folder / name / f"{row:05d}{image_suffix(encoded)}"
        if not path.is_file():
            write_atomic(path, encoded)
            saved += 1
        if (row + 1) % 2500 == 0:
            print(f"  已處理 {row + 1} 張", file=out, flush=True)
    print(f"food101：新存 {saved} 張，共 {sum(counts.values())} 張", file=out, flush=True)


DOWNLOADERS = {"tw-dataset-2024": download_tw_dataset, "food101": download_food101}


def shown(path):
    # A path as written in the docs: relative to the project when inside it (no local user folders).
    try:
        return Path(path).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return Path(path).as_posix()


def inventory_markdown(raw=RAW):
    # docs/dataset_inventory.md: every class and its photo count, read from what is on disk.
    lines = ["# 資料集照片清單", "",
             "由 `py tools/download_datasets.py` 產生，依 `data/external/raw/` 裡實際下載到的照片計算。"
             "照片只供本課程專案的學術使用，不隨專案散布；組員請用同一個指令自行下載。", "",
             "| 資料集 | 來源 | 取用範圍 | 使用條件 | 類別數 | 照片數 |", "| --- | --- | --- | --- | ---: | ---: |"]
    details = []
    for name, source in SOURCES.items():
        counts = class_counts(name, raw)
        lines.append(f"| {name} | [{source['repo']}]({source['url']}) | {source['part']} | {source['license']} | "
                     f"{len(counts)} | {sum(counts.values())} |")
        details += ["", f"## {name}", ""]
        if not counts:
            details.append(f"尚未下載。執行 `py tools/download_datasets.py --only {name}`。")
            continue
        details += [f"本機資料夾：`{shown(raw / source['folder'])}/`", "",
                    "| 類別 | 張數 |", "| --- | ---: |"]
        details += [f"| {label} | {count} |" for label, count in counts.items()]
    return "\n".join(lines + details) + "\n"


def write_inventory(raw=RAW, path=INVENTORY):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(inventory_markdown(raw), encoding="utf-8")
    return path


def run(names, raw=RAW, limit=None, out=sys.stdout, downloaders=DOWNLOADERS):
    # Download each dataset; a failure (no permission, no network) is reported and the next one still runs.
    # Returns the names that failed.
    failed = []
    for name in names:
        try:
            downloaders[name](raw=raw, limit=limit, out=out)
        except ModuleNotFoundError as error:
            print(f"{name}：缺少套件 {error.name}，請先執行 py -m pip install huggingface_hub datasets", file=out)
            failed.append(name)
        except Exception as error:  # report and continue with the other dataset
            if is_gated_error(error):
                print(GATED_HELP.format(repo=SOURCES[name]["repo"], url=SOURCES[name]["url"], name=name), file=out)
            else:
                print(f"{name} 下載失敗：{type(error).__name__}: {error}", file=out)
            failed.append(name)
    return failed


def main(argv=None):
    parser = argparse.ArgumentParser(description="下載公開的食物照片資料集到 data/external/raw/")
    parser.add_argument("--only", choices=list(SOURCES), action="append", help="只下載這個資料集（可重複）")
    parser.add_argument("--limit", type=int, help="每類最多幾張（測試用；預設全部）")
    parser.add_argument("--inventory", action="store_true", help="不下載，只依現有照片重寫 docs/dataset_inventory.md")
    args = parser.parse_args(argv)
    failed = [] if args.inventory else run(args.only or list(SOURCES), limit=args.limit)
    path = write_inventory()
    print(f"已寫入 {path}")
    for name in SOURCES:
        counts = class_counts(name)
        print(f"  {name}：{len(counts)} 類、{sum(counts.values())} 張")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
