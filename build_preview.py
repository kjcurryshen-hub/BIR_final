# Export self-contained HTML files for reviewing the interface without a server.
#
#   py build_preview.py                          # BIR_Final_Preview.html, BIR_Final_Chat.html, BIR_Final_Places.html
#   py build_preview.py --with-dataset-photos    # also embed dataset photos as the main photo of dishes without one
#
# Dataset photos (data/external/) are left out by default: the datasets are for academic use and are not
# committed, while the preview files are. The files link to each other, so keep them in the same folder.

import argparse
from pathlib import Path

from catalog import load_catalog, render_chat_page, render_page, render_places_page


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path, nargs="?", default=Path("BIR_Final_Preview.html"))
    parser.add_argument("--chat-output", type=Path, help="算這一餐頁的檔名（預設和主頁同資料夾的 BIR_Final_Chat.html）")
    parser.add_argument("--places-output", type=Path, help="找店家頁的檔名（預設和主頁同資料夾的 BIR_Final_Places.html）")
    parser.add_argument("--with-dataset-photos", action="store_true", help="把資料集照片也嵌進預覽檔")
    args = parser.parse_args()
    chat = args.chat_output or args.output.with_name("BIR_Final_Chat.html")
    shops = args.places_output or args.output.with_name("BIR_Final_Places.html")
    catalog = load_catalog()
    links = {"home": args.output.name, "chat": chat.name, "places": shops.name}
    for path, render in ((args.output, render_page), (chat, render_chat_page), (shops, render_places_page)):
        path.write_text(render(catalog, "preview", standalone=True, with_dataset_photos=args.with_dataset_photos, links=links),
                        encoding="utf-8")
        print(path.resolve())


if __name__ == "__main__":
    main()
