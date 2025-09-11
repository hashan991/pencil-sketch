import cv2
import os
import numpy as np
from PIL import Image

def _load_image_any(path: str):
    # 1) Robust loader on Windows (handles odd encodings/locks)
    try:
        data = np.fromfile(path, dtype=np.uint8)  # avoids some Windows path issues
        img = cv2.imdecode(data, cv2.IMREAD_COLOR)
        if img is not None:
            return img
    except Exception as e:
        print(f"[WARN] imdecode failed: {e}")

    # 2) Standard OpenCV read (unchanged)
    img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if img is not None:
        return img

    # 3) Pillow fallback → RGB → BGR
    try:
        pil = Image.open(path).convert('RGB')
        img = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        return img
    except Exception as e:
        print(f"[WARN] PIL open failed: {e}")

    return None

def convert_to_sketch(image_path: str):
    abs_path = os.path.abspath(image_path).replace('\\', '/')
    exists = os.path.exists(abs_path)
    size = os.path.getsize(abs_path) if exists else 'N/A'
    print(f"[DEBUG] Reading image from: {abs_path}")
    print(f"[DEBUG] Exists: {exists} | Size: {size} bytes")

    image = _load_image_any(abs_path)
    if image is None:
        print("[❌ ERROR] Image not found or unreadable after all loaders.")
        return None

    # If already grayscale, keep; else convert
    if len(image.shape) == 2:
        gray = image
    else:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    inverted = 255 - gray
    blurred = cv2.GaussianBlur(inverted, (21, 21), 0)
    inv_blur = 255 - blurred
    sketch = cv2.divide(gray, inv_blur, scale=256.0)

    print("[✅ SUCCESS] Sketch generated successfully.")
    return sketch
