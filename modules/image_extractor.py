import os
import io
from PIL import Image, ImageOps
OUT_DIR = "output"

def extract_images(page, page_num, doc, out_dir):
    results = []
    for img_index, img in enumerate(page.get_images(full=True)):
        xref = img[0]
        base_image = doc.extract_image(xref)
        image_bytes = base_image["image"]

        pil_img = Image.open(io.BytesIO(image_bytes))

        # --- FIX FOR MIRRORED IMAGES ---
        # Applying a horizontal flip (mirroring) is the most common and effective fix.
        try:
            pil_img = ImageOps.mirror(pil_img)
        except Exception as e:
            print(f"Error flipping image on page {page_num}, index {img_index}: {e}")

        
        rotation = base_image.get("rotation", 0)
        if page.rotation != 0:
        
            pil_img = pil_img.rotate(-page.rotation, expand=True)
        elif rotation != 0:
        
            pil_img = pil_img.rotate(-rotation, expand=True)

        if pil_img.width > pil_img.height:
            pil_img = pil_img.transpose(Image.ROTATE_180)

        img_path = os.path.join(out_dir, "images", f"page{page_num}_img{img_index}.png")
        pil_img.save(img_path)

        results.append({
            "page": page_num,
            "type": "Image",
            "file": img_path,
            "width": pil_img.width,
            "height": pil_img.height,
            "img_index": img_index 
        })

    return results