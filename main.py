import fitz 
import pdfplumber
import json
import os
from utils.db_manager import setup_database, close_database_connection
from modules.text_extractor import extract_text
from modules.table_extractor import extract_tables
from modules.image_extractor import extract_images
from modules.headers_footers import detect_headers_footers

PDF_PATH = "Workbook.pdf"
OUT_DIR = "output"

# Create necessary directories
os.makedirs(f"{OUT_DIR}/images", exist_ok=True)
os.makedirs(f"{OUT_DIR}/tables", exist_ok=True)
os.makedirs(f"{OUT_DIR}/text", exist_ok=True)

def process_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    
    conn = setup_database()
    
    results = []

    with pdfplumber.open(pdf_path) as plumber_doc:
        for page_num in range(total_pages):
            page = doc[page_num]
            plumber_page = plumber_doc.pages[page_num]
            
            # Extracting Entities
            
            # Text
            text_record = extract_text(page, page_num, OUT_DIR)
            if text_record:
                results.append(text_record)
            
            # Tables
            table_records = extract_tables(plumber_page, page_num, conn, OUT_DIR)
            results.extend(table_records)
            
            # Images
            image_records = extract_images(page, page_num, doc, OUT_DIR)
            results.extend(image_records)
            
            # Headers/Footers

            blocks = page.get_text("blocks")  # (x0,y0,x1,y1,"text", block_no, block_type)
            headers, footers, page_nums = detect_headers_footers(page_num, blocks, total_pages)

            for b in blocks:
                x0, y0, x1, y1, text, block_no, block_type = b
                entity = {
                    "page": page_num + 1,
                    "type": "Text",
                    "bbox": [x0, y0, x1, y1],
                    "content": text.strip()
                }
                results.append(entity)

            for h in headers:
                results.append({"page": page_num + 1, "type": "Header", "bbox": h[:4], "content": h[4]})
            for f in footers:
                results.append({"page": page_num + 1, "type": "Footer", "bbox": f[:4], "content": f[4]})
            for pn in page_nums:
                results.append({"page": page_num + 1, "type": "PageNumber", "bbox": pn[:4], "content": pn[4]})
                
    doc.close()
    close_database_connection(conn)

    # Save metadata
    with open(os.path.join(OUT_DIR, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print("Extraction complete. Check output/")

if __name__ == "__main__":
    process_pdf(PDF_PATH)