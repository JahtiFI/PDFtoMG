import os
from pathlib import Path


def build_heading_map(doc):
    """Return a dict mapping font_size -> heading level (1-3) for the top 3 sizes."""
    sizes = set()
    for page in doc:
        blocks = page.get_text("dict")["blocks"]
        for block in blocks:
            if block.get("type") != 0:
                continue
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    size = round(span["size"])
                    if size > 0:
                        sizes.add(size)

    top = sorted(sizes, reverse=True)[:3]
    return {size: level + 1 for level, size in enumerate(top)}


def save_image(doc, xref, images_dir, index):
    """Extract image by xref, save to images_dir, return relative path string."""
    Path(images_dir).mkdir(parents=True, exist_ok=True)
    img_data = doc.extract_image(xref)
    ext = img_data["ext"]
    filename = f"image-{index}.{ext}"
    out_path = os.path.join(images_dir, filename)
    with open(out_path, "wb") as f:
        f.write(img_data["image"])
    return os.path.join("images", filename)
