def items_to_markdown(items):
    """Convert extracted content items to a Markdown string."""
    parts = []

    for item in items:
        kind = item["type"]

        if kind == "heading":
            parts.append(f"{'#' * item['level']} {item['text']}\n")

        elif kind == "paragraph":
            parts.append(f"{item['text']}\n")

        elif kind == "table":
            rows = item["rows"]
            if not rows:
                continue
            md_rows = []
            header = rows[0]
            md_rows.append("| " + " | ".join(str(c) for c in header) + " |")
            md_rows.append("| " + " | ".join("---" for _ in header) + " |")
            for row in rows[1:]:
                md_rows.append("| " + " | ".join(str(c) for c in row) + " |")
            parts.append("\n".join(md_rows) + "\n")

        elif kind == "image":
            name = item["path"].replace("\\", "/")
            parts.append(f"![image]({name})\n")

    return "\n".join(parts)
