# Export a self-contained HTML file for reviewing the interface.
#
#   py build_preview.py                          # BIR_Final_Preview.html
#   py build_preview.py --with-dataset-photos    # also embed dataset photos as the main photo of dishes without one
#
# Dataset photos (data/external/) are left out by default: the datasets are for academic use and are not
# committed, while the preview file is.

import argparse
from pathlib import Path

from catalog import load_catalog, render_page


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path, nargs="?", default=Path("BIR_Final_Preview.html"))
    parser.add_argument("--with-dataset-photos", action="store_true", help="把資料集照片也嵌進預覽檔")
    args = parser.parse_args()
    page = render_page(load_catalog(), "preview", standalone=True, with_dataset_photos=args.with_dataset_photos)
    args.output.write_text(page, encoding="utf-8")
    print(args.output.resolve())


if __name__ == "__main__":
    main()
