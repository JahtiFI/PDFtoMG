# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Setup & Running

```bash
pip install -r requirements.txt

# Single file
python convert.py input.pdf
python convert.py input.pdf -o output.md

# Batch (all PDFs in a folder)
python convert.py folder/ -o out_folder/
```

Requires PyMuPDF >= 1.23 for `page.find_tables()` support.

## Architecture

The pipeline is split into three stages:

1. **`converter/extractor.py`** — opens the PDF with `fitz`, builds a heading-size map via `utils.build_heading_map`, then walks each page extracting text blocks, tables (`page.find_tables()`), and images (`page.get_images()`). Returns a flat list of typed dicts (`heading`, `paragraph`, `table`, `image`).

2. **`converter/formatter.py`** — `items_to_markdown(items)` converts that list to a Markdown string. Headings use `#` depth, tables use pipe syntax, images reference the relative `images/` subfolder.

3. **`convert.py`** — CLI entry point (argparse). Handles single-file and directory batch modes, resolves output paths, and creates the `images/` directory alongside the output `.md`.

Extracted images are written to an `images/` folder next to the output `.md` file by `utils.save_image`.
