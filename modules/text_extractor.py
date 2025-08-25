import os

def extract_text(page, page_num, out_dir):
    """Extracts text from a single page and saves it to a file."""
    text = page.get_text("text")
    if text.strip():
        text_path = os.path.join(out_dir, "text", f"page{page_num}.txt")
        with open(text_path, "w", encoding="utf-8") as f:
            f.write(text)
        return {"page": page_num, "type": "Text", "file": text_path}
    return None