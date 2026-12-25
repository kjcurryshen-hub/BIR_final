# Export self-contained HTML files for reviewing the interface without a server.
#
#   py build_preview.py                          # BIR_Final_Preview.html and BIR_Final_Chat.html (聊天問答)
#   py build_preview.py --with-dataset-photos    # also embed dataset photos as the main photo of dishes without one
#
# Dataset photos (data/external/) are left out by default: the datasets are for academic use and are not
# committed, while the preview files are. The two files link to each other, so keep them in the same folder.

import argparse
from pathlib import Path

from catalog import load_catalog, render_chat_page, render_page


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path, nargs="?", default=Path("BIR_Final_Preview.html"))
    parser.add_argument("--chat-output", type=Path, help="聊天問答頁的檔名（預設和主頁同資料夾的 BIR_Final_Chat.html）")
    parser.add_argument("--with-dataset-photos", action="store_true", help="把資料集照片也嵌進預覽檔")
    args = parser.parse_args()
    chat = args.chat_output or args.output.with_name("BIR_Final_Chat.html")
    catalog = load_catalog()
    page = render_page(catalog, "preview", standalone=True, with_dataset_photos=args.with_dataset_photos,
                       home_href=args.output.name, chat_href=chat.name)
    args.output.write_text(page, encoding="utf-8")
    chat_page = render_chat_page(catalog, "preview", standalone=True, with_dataset_photos=args.with_dataset_photos,
                                 home_href=args.output.name, chat_href=chat.name)
    chat.write_text(chat_page, encoding="utf-8")
    print(args.output.resolve())
    print(chat.resolve())


if __name__ == "__main__":
    main()
