"""Export a self-contained HTML file for reviewing the interface."""

import argparse
from pathlib import Path

from catalog import load_catalog, render_page


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path, nargs="?", default=Path("BIR_Final_Preview.html"))
    args = parser.parse_args()
    args.output.write_text(render_page(load_catalog(), "preview", standalone=True), encoding="utf-8")
    print(args.output.resolve())


if __name__ == "__main__":
    main()
