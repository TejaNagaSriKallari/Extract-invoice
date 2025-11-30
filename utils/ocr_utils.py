import requests
from io import BytesIO
from PIL import Image, ImageOps, ImageFilter, UnidentifiedImageError
import pytesseract
import pdfplumber
from fastapi import HTTPException

def download_file_bytes(url: str, timeout: int = 15) -> bytes:
    try:
        r = requests.get(url, timeout=timeout)
        r.raise_for_status()
        return r.content
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to download file: {str(e)}")

def is_pdf(data: bytes) -> bool:
    return data[:4] == b"%PDF"

def extract_text_from_pdf_bytes(b: bytes):
    try:
        pages_text = []
        with pdfplumber.open(BytesIO(b)) as pdf:
            for page in pdf.pages:
                pages_text.append(page.extract_text() or "")
        return pages_text
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse PDF: {str(e)}")

def preprocess_image(img: Image.Image) -> Image.Image:
    img = img.convert("RGB")
    max_dim = max(img.size)
    if max_dim < 1200:
        scale = int(1200 / max_dim)
        if scale > 1:
            img = img.resize((img.width*scale, img.height*scale), Image.LANCZOS)
    img = ImageOps.grayscale(img)
    img = ImageOps.autocontrast(img)
    img = img.filter(ImageFilter.MedianFilter(size=3))
    return img

def ocr_image_bytes(b: bytes) -> str:
    try:
        img = Image.open(BytesIO(b))
    except UnidentifiedImageError:
        raise HTTPException(status_code=400, detail="Invalid image file.")
    img = preprocess_image(img)
    return pytesseract.image_to_string(img, config="--psm 6")
