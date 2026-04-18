#!/usr/bin/env python3
import argparse
import os
import sys
from pathlib import Path

from converter.extractor import extract
from converter.formatter import items_to_markdown


def convert_file(pdf_path, output_path):
    pdf_path = Path(pdf_path).resolve()
    output_path = Path(output_path).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    images_dir = output_path.parent / "images"

    items = extract(str(pdf_path), str(images_dir))
    markdown = items_to_markdown(items)

    output_path.write_text(markdown, encoding="utf-8")
    print(f"Converted: {pdf_path.name} -> {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Convert PDF files to Markdown.")
    parser.add_argument("input", help="PDF file or directory of PDFs")
    parser.add_argument("-o", "--output", help="Output .md file or directory")
    args = parser.parse_args()

    input_path = Path(args.input)

    if input_path.is_dir():
        pdfs = sorted(input_path.glob("*.pdf"))
        if not pdfs:
            print(f"No PDF files found in {input_path}", file=sys.stderr)
            sys.exit(1)
        out_dir = Path(args.output) if args.output else input_path
        for pdf in pdfs:
            out_file = out_dir / (pdf.stem + ".md")
            convert_file(pdf, out_file)
    elif input_path.is_file():
        if args.output:
            out_file = Path(args.output)
        else:
            out_file = input_path.with_suffix(".md")
        convert_file(input_path, out_file)
    else:
        print(f"Input not found: {input_path}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
