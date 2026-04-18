import fitz
from .utils import build_heading_map, save_image


def extract(pdf_path, images_dir):
    """
    Extract content from a PDF and return a list of content items.

    Each item is a dict with a 'type' key:
      {'type': 'heading', 'level': int, 'text': str}
      {'type': 'paragraph', 'text': str}
      {'type': 'table', 'rows': list[list[str]]}
      {'type': 'image', 'path': str}
    """
    doc = fitz.open(pdf_path)
    heading_map = build_heading_map(doc)
    items = []
    image_index = 0

    for page in doc:
        # Find table bounding boxes to skip overlapping text blocks
        table_bboxes = []
        tables_on_page = []
        try:
            found = page.find_tables()
            for tbl in found.tables:
                table_bboxes.append(tbl.bbox)
                rows = []
                for row in tbl.extract():
                    rows.append([cell or "" for cell in row])
                tables_on_page.append({"bbox": tbl.bbox, "rows": rows})
        except Exception:
            pass

        # Extract images
        seen_xrefs = set()
        for img in page.get_images(full=True):
            xref = img[0]
            if xref in seen_xrefs:
                continue
            seen_xrefs.add(xref)
            rel_path = save_image(doc, xref, images_dir, image_index)
            items.append({"type": "image", "path": rel_path})
            image_index += 1

        # Extract text blocks, skipping regions covered by tables
        blocks = page.get_text("dict")["blocks"]
        table_inserted = set()

        for block in blocks:
            if block.get("type") != 0:
                continue

            block_rect = fitz.Rect(block["bbox"])

            # Check if this block overlaps a table
            overlaps_table = False
            for tbl in tables_on_page:
                tbl_rect = fitz.Rect(tbl["bbox"])
                if block_rect.intersects(tbl_rect):
                    overlaps_table = True
                    tbl_key = id(tbl["rows"])
                    if tbl_key not in table_inserted:
                        table_inserted.add(tbl_key)
                        items.append({"type": "table", "rows": tbl["rows"]})
                    break

            if overlaps_table:
                continue

            # Collect text from all spans in the block
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    text = span["text"].strip()
                    if not text:
                        continue
                    size = round(span["size"])
                    if size in heading_map:
                        items.append({
                            "type": "heading",
                            "level": heading_map[size],
                            "text": text,
                        })
                    else:
                        items.append({"type": "paragraph", "text": text})

    doc.close()
    return items
