def detect_headers_footers(page_num, blocks, total_pages):
    """
    Very simple heuristic: 
    - top 10% of page = header
    - bottom 10% of page = footer
    - numeric-only at bottom = page number
    """
    headers, footers, page_nums = [], [], []
    for b in blocks:
        x0, y0, x1, y1, text, block_no, block_type = b
        if y0 < 100:  # near top
            headers.append(b)
        elif y1 > 750:  # near bottom (assuming A4 height is 842px)
            if text.strip().isdigit() and abs(total_pages - int(text)) < 5:
                page_nums.append(b)
            else:
                footers.append(b)
    return headers, footers, page_nums


