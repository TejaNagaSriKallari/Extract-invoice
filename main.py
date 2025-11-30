# from fastapi import FastAPI
# from pydantic import BaseModel
# import pdfplumber
# from PIL import Image
# import pytesseract
# from io import BytesIO
# import requests
# import json
# import os
# from openai import OpenAI
# from dotenv import load_dotenv

# # Load OpenAI API key
# load_dotenv()
# client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# app = FastAPI(title="Invoice Extraction API")

# # ---------- Request Model ----------
# class DocumentRequest(BaseModel):
#     document: str  # URL to PDF or image


# # ---------- Helper Functions ----------
# def download_file(url):
#     response = requests.get(url)
#     response.raise_for_status()
#     return BytesIO(response.content)


# def extract_text_from_pdf(url):
#     pdf_bytes = download_file(url)
#     pages_text = []
#     with pdfplumber.open(pdf_bytes) as pdf:
#         for page in pdf.pages:
#             pages_text.append(page.extract_text() or "")
#     return pages_text


# def extract_text_from_image(url):
#     img_bytes = download_file(url)
#     img = Image.open(img_bytes)
#     return [pytesseract.image_to_string(img)]


# # ---------- Main Extraction Function ----------
# def extract_bill_items(pages_text):
#     final_output = []
#     total_items = 0
#     total_amount = 0.0
#     total_input_tokens = 0
#     total_output_tokens = 0

#     for i, text in enumerate(pages_text, start=1):
#         # Prepare prompt for LLM
#         prompt = f"""
# You are an expert invoice parser. Extract all line items from this invoice page.
# Rules:
# 1. Invoice layouts vary. Column names may be missing or different.
# 2. Extract item_name, item_quantity, item_rate, item_amount.
# 3. If rate missing, compute rate = item_amount / item_quantity.
# 4. If amount missing, compute amount = item_rate * item_quantity.
# 5. Preserve the exact text for item_name.
# 6. Return output strictly in this JSON format:

# {{
#   "page_no": "{i}",
#   "page_type": "Bill Detail",
#   "bill_items": [
#     {{
#       "item_name": "...",
#       "item_quantity": 0.0,
#       "item_rate": 0.0,
#       "item_amount": 0.0
#     }}
#   ]
# }}
# """

#         # Call LLM
#         response = client.chat.completions.create(
#             model="gpt-4o-mini",
#             messages=[{"role": "user", "content": prompt}],
#             temperature=0
#         )

#         # Track tokens
#         usage = response.usage
#         total_input_tokens += usage.get("prompt_tokens", 0)
#         total_output_tokens += usage.get("completion_tokens", 0)

#         # Parse JSON from LLM output
#         page_json = json.loads(response.choices[0].message["content"])
#         bill_items = page_json.get("bill_items", [])
#         final_output.append({
#             "page_no": str(i),
#             "page_type": page_json.get("page_type", "Bill Detail"),
#             "bill_items": bill_items
#         })

#         # Update totals
#         total_items += len(bill_items)
#         for item in bill_items:
#             total_amount += float(item.get("item_amount", 0.0))

#     return final_output, total_items, round(total_amount, 2), total_input_tokens, total_output_tokens


# # ---------- API Endpoint ----------
# @app.post("/extract-bill-data")
# async def extract_bill_data(request: DocumentRequest):
#     url = request.document

#     try:
#         # Determine if PDF or image
#         if url.lower().endswith(".pdf"):
#             pages_text = extract_text_from_pdf(url)
#         else:
#             pages_text = extract_text_from_image(url)

#         # Extract line items
#         pagewise_items, total_items, reconciled_amount, input_tokens, output_tokens = extract_bill_items(pages_text)

#         return {
#             "is_success": True,
#             "token_usage": {
#                 "total_tokens": input_tokens + output_tokens,
#                 "input_tokens": input_tokens,
#                 "output_tokens": output_tokens
#             },
#             "data": {
#                 "pagewise_line_items": pagewise_items,
#                 "total_item_count": total_items,
#                 "reconciled_amount": reconciled_amount
#             }
#         }

#     except Exception as e:
#         return {"is_success": False, "error": str(e)}





# from fastapi import FastAPI, HTTPException
# from pydantic import BaseModel
# import pdfplumber
# from PIL import Image, UnidentifiedImageError
# import pytesseract
# from io import BytesIO
# import requests
# import json
# import os
# from openai import OpenAI
# from dotenv import load_dotenv
# from fastapi import FastAPI, File, UploadFile

# # ----------------- Load OpenAI API Key -----------------
# load_dotenv()
# client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# # ----------------- FastAPI App -----------------
# app = FastAPI(title="Invoice Extraction API")

# # ----------------- Request Model -----------------
# class DocumentRequest(BaseModel):
#     document: str  # URL to PDF or image

# # ----------------- File Download -----------------
# def download_file(url: str) -> BytesIO:
#     try:
#         r = requests.get(url, timeout=10)
#         r.raise_for_status()

#         file_data = BytesIO(r.content)
#         file_data.seek(0)
#         return file_data
#     except Exception as e:
#         raise HTTPException(status_code=400, detail=f"Failed to download file: {str(e)}")

# # ----------------- PDF Extraction -----------------
# def extract_text_from_pdf(url: str) -> list:
#     pdf_bytes = download_file(url)

#     try:
#         with pdfplumber.open(pdf_bytes) as pdf:
#             pages = []
#             for page in pdf.pages:
#                 text = page.extract_text() or ""
#                 pages.append(text)
#             return pages
#     except Exception:
#         raise HTTPException(status_code=400, detail="Invalid or corrupted PDF file")

# # ----------------- Image Extraction -----------------
# def extract_text_from_image(url: str) -> list:
#     img_bytes = download_file(url)

#     try:
#         img = Image.open(img_bytes).convert("RGB")
#         text = pytesseract.image_to_string(img)
#         return [text]
#     except UnidentifiedImageError:
#         raise HTTPException(status_code=400, detail="The URL is not a valid image file")
#     except Exception as e:
#         raise HTTPException(status_code=400, detail=f"Failed to process image: {str(e)}")

# # ----------------- LLM Extraction -----------------
# def extract_bill_items(pages_text: list):

#     final_output = []
#     total_items = 0
#     total_amount = 0

#     total_input_tokens = 0
#     total_output_tokens = 0

#     for i, text in enumerate(pages_text, start=1):
#         if not text.strip():
#             continue

#         prompt = f"""
# Extract all bill line items from the invoice text.

# Rules:
# - Output valid JSON.
# - For each item return: item_name, item_quantity, item_rate, item_amount.
# - If missing, calculate values automatically.

# Invoice text:
# {text}
# """

#         try:
#             response = client.chat.completions.create(
#                 model="gpt-4o-mini",
#                 messages=[{"role": "user", "content": prompt}],
#                 temperature=0
#             )
#         except Exception as e:
#             raise HTTPException(status_code=500, detail=f"LLM call failed: {str(e)}")

#         # Track token usage
#         usage = getattr(response, "usage", {})
#         total_input_tokens += usage.get("prompt_tokens", 0)
#         total_output_tokens += usage.get("completion_tokens", 0)

#         # Parse JSON from model response
#         raw_output = response.choices[0].message["content"]

#         try:
#             json_output = json.loads(raw_output)
#         except:
#             json_output = {"bill_items": []}

#         bill_items = json_output.get("bill_items", [])

#         final_output.append({
#             "page_no": str(i),
#             "page_type": "Bill Detail",
#             "bill_items": bill_items
#         })

#         total_items += len(bill_items)

#         for item in bill_items:
#             try:
#                 total_amount += float(item.get("item_amount", 0))
#             except:
#                 continue

#     return final_output, total_items, round(total_amount, 2), total_input_tokens, total_output_tokens

# # ----------------- API Endpoint -----------------
# @app.post("/extract-bill-data")
# async def extract_bill_data(request: DocumentRequest):
#     url = request.document

#     try:
#         # Detect PDF
#         if url.lower().endswith(".pdf"):
#             pages_text = extract_text_from_pdf(url)
#         else:
#             pages_text = extract_text_from_image(url)

#         # Process with LLM
#         pagewise_items, total_items, final_amount, in_tokens, out_tokens = extract_bill_items(pages_text)

#         return {
#             "is_success": True,
#             "token_usage": {
#                 "total_tokens": in_tokens + out_tokens,
#                 "input_tokens": in_tokens,
#                 "output_tokens": out_tokens
#             },
#             "data": {
#                 "pagewise_line_items": pagewise_items,
#                 "total_item_count": total_items,
#                 "reconciled_amount": final_amount
#             }
#         }

#     except HTTPException as e:
#         return {"is_success": False, "error": str(e.detail)}

#     except Exception as e:
#         return {"is_success": False, "error": f"Internal Error: {str(e)}"}



# main.py
# import os
# import re
# import json
# import difflib
# from io import BytesIO
# from typing import List, Tuple

# import requests
# from fastapi import FastAPI, HTTPException
# from pydantic import BaseModel
# from PIL import Image, ImageOps, ImageFilter, UnidentifiedImageError
# import pdfplumber
# import pytesseract
# from openai import OpenAI
# from dotenv import load_dotenv

# # ----------------------------------------
# #  CONFIG
# # ----------------------------------------
# load_dotenv()
# OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
# if not OPENAI_API_KEY:
#     print("WARNING: OPENAI_API_KEY is missing.")

# client = OpenAI(api_key=OPENAI_API_KEY)

# app = FastAPI(title="HackRx Invoice Extraction API")

# # ----------------------------------------
# #  REQUEST MODEL
# # ----------------------------------------
# class DocumentRequest(BaseModel):
#     document: str  # bill/document URL


# # ----------------------------------------
# #  HELPERS
# # ----------------------------------------
# def download_file_bytes(url: str) -> bytes:
#     try:
#         r = requests.get(url, timeout=20)
#         r.raise_for_status()
#         return r.content
#     except Exception as e:
#         raise HTTPException(
#             status_code=400,
#             detail=f"Failed to download document: {str(e)}"
#         )


# def detect_content_type(b: bytes) -> str:
#     header = b[:16]
#     if header.startswith(b"%PDF"):
#         return "application/pdf"
#     if header.startswith(b"\xff\xd8\xff"):
#         return "image/jpeg"
#     if header.startswith(b"\x89PNG\r\n\x1a\n"):
#         return "image/png"
#     return "unknown"


# def preprocess_image(img: Image.Image) -> Image.Image:
#     img = img.convert("RGB")
#     max_dim = max(img.size)
#     if max_dim < 1200:
#         scale = int(1200 / max_dim)
#         if scale > 1:
#             img = img.resize((img.width * scale, img.height * scale), Image.LANCZOS)
#     img = ImageOps.grayscale(img)
#     img = ImageOps.autocontrast(img)
#     img = img.filter(ImageFilter.MedianFilter(size=3))
#     return img


# def extract_text_from_image(data: bytes) -> str:
#     try:
#         img = Image.open(BytesIO(data))
#     except UnidentifiedImageError:
#         raise HTTPException(status_code=400, detail="Invalid image file.")
#     img = preprocess_image(img)
#     return pytesseract.image_to_string(img, config="--psm 6")


# def extract_text_from_pdf(data: bytes) -> List[str]:
#     pages = []
#     try:
#         with pdfplumber.open(BytesIO(data)) as pdf:
#             for page in pdf.pages:
#                 pages.append(page.extract_text() or "")
#         return pages
#     except Exception as e:
#         raise HTTPException(status_code=400, detail=f"Unable to read PDF: {str(e)}")


# def normalize_name(name: str) -> str:
#     s = name.lower()
#     s = re.sub(r"[^a-z0-9\s]", " ", s)
#     return re.sub(r"\s+", " ", s).strip()


# def deduplicate_items(items: List[dict], threshold=0.82) -> List[dict]:
#     final = []
#     for x in items:
#         nx = normalize_name(x["item_name"])
#         matched = False

#         for y in final:
#             ny = normalize_name(y["item_name"])
#             sim = difflib.SequenceMatcher(None, nx, ny).ratio()

#             qty_match = str(x["item_quantity"]) == str(y["item_quantity"])
#             rate_match = str(x["item_rate"]) == str(y["item_rate"])

#             if sim >= threshold and (qty_match or rate_match):
#                 try:
#                     y["item_amount"] = max(
#                         float(y["item_amount"] or 0),
#                         float(x["item_amount"] or 0)
#                     )
#                 except:
#                     pass
#                 matched = True
#                 break

#         if not matched:
#             final.append(x.copy())
#     return final


# def compute_totals(pagewise: List[dict]):
#     all_items = []
#     for p in pagewise:
#         all_items += p["bill_items"]

#     dedup = deduplicate_items(all_items)
#     total = round(sum(float(i["item_amount"] or 0) for i in dedup), 2)

#     return total, dedup


# # ----------------------------------------
# #  LLM HANDLERS
# # ----------------------------------------
# def build_prompt(page_text: str) -> str:
#     return f"""
# Extract structured invoice line items from this page.

# Return ONLY valid JSON in this schema:

# {{
#   "page_type": "Bill Detail | Final Bill | Pharmacy",
#   "bill_items": [
#     {{
#       "item_name": "string",
#       "item_quantity": float or null,
#       "item_rate": float or null,
#       "item_amount": float or null
#     }}
#   ]
# }}

# Rules:
# - Preserve item_name EXACTLY.
# - If value is not extractable, use null.
# - Normalize numbers (no commas).
# - Do NOT add explanations.

# PAGE TEXT:
# \"\"\"{page_text}\"\"\"
# """


# def llm_extract(prompt: str):
#     try:
#         resp = client.chat.completions.create(
#             model="gpt-4o-mini",
#             messages=[{"role": "user", "content": prompt}],
#             temperature=0
#         )
#         return resp
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"LLM call failed: {str(e)}")


# def safe_json_parse(txt: str):
#     try:
#         start = txt.find("{")
#         end = txt.rfind("}")
#         if start != -1 and end != -1:
#             return json.loads(txt[start:end+1])
#         return {}
#     except:
#         return {}


# # ----------------------------------------
# #  MAIN EXTRACTION PIPELINE
# # ----------------------------------------
# def process_document(url: str):
#     data = download_file_bytes(url)
#     ctype = detect_content_type(data)

#     if ctype == "application/pdf":
#         pages = extract_text_from_pdf(data)
#     else:
#         pages = [extract_text_from_image(data)]

#     pagewise = []
#     total_in = 0
#     total_out = 0

#     for i, text in enumerate(pages, start=1):
#         if not text.strip():
#             pagewise.append({
#                 "page_no": str(i),
#                 "page_type": "Bill Detail",
#                 "bill_items": []
#             })
#             continue

#         prompt = build_prompt(text)
#         resp = llm_extract(prompt)

#         usage = getattr(resp, "usage", {})
#         total_in += usage.get("prompt_tokens", 0)
#         total_out += usage.get("completion_tokens", 0)

#         raw = resp.choices[0].message["content"]
#         parsed = safe_json_parse(raw)

#         items = []
#         for it in parsed.get("bill_items", []):
#             items.append({
#                 "item_name": it.get("item_name", "").strip(),
#                 "item_quantity": float(it["item_quantity"]) if it.get("item_quantity") not in ("", None) else None,
#                 "item_rate": float(it["item_rate"]) if it.get("item_rate") not in ("", None) else None,
#                 "item_amount": float(it["item_amount"]) if it.get("item_amount") not in ("", None) else None,
#             })

#         pagewise.append({
#             "page_no": str(i),
#             "page_type": parsed.get("page_type", "Bill Detail"),
#             "bill_items": items
#         })

#     final_total, _ = compute_totals(pagewise)
#     count = sum(len(p["bill_items"]) for p in pagewise)

#     return {
#         "is_success": True,
#         "token_usage": {
#             "total_tokens": total_in + total_out,
#             "input_tokens": total_in,
#             "output_tokens": total_out
#         },
#         "data": {
#             "pagewise_line_items": pagewise,
#             "total_item_count": count,
#             "final_total_amount": final_total
#         }
#     }


# # ----------------------------------------
# #  ENDPOINT
# # ----------------------------------------
# @app.post("/extract-bill-data")
# async def extract(req: DocumentRequest):
#     try:
#         return process_document(req.document)
#     except HTTPException as he:
#         return {"is_success": False, "error": he.detail}
#     except Exception as e:
#         return {"is_success": False, "error": str(e)}





from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
from utils.ocr_utils import download_file_bytes, is_pdf, extract_text_from_pdf_bytes, ocr_image_bytes
from utils.llm_utils import call_groq_llm
from schemas.bill import BillResponse, PageLineItems, BillItem, BillResponseData

app = FastAPI(title="Invoice Extraction API - Groq LLaMA 3")

class DocumentRequest(BaseModel):
    document: str

@app.post("/extract-bill-data", response_model=BillResponse)
async def extract_bill_data(req: DocumentRequest):
    try:
        data_bytes = download_file_bytes(req.document)

        if is_pdf(data_bytes):
            pages_text = extract_text_from_pdf_bytes(data_bytes)
        else:
            pages_text = [ocr_image_bytes(data_bytes)]

        pagewise_output = []
        total_input_tokens = 0
        total_output_tokens = 0

        for i, text in enumerate(pages_text, start=1):
            if not text.strip():
                pagewise_output.append(PageLineItems(
                    page_no=str(i),
                    page_type="Bill Detail",
                    bill_items=[]
                ))
                continue

            # Build prompt
            prompt = f"""
You are an invoice parser. Extract line items as JSON with this schema:
{{"page_type":"Bill Detail | Final Bill | Pharmacy",
"bill_items":[{{"item_name":"string","item_quantity":float_or_null,"item_rate":float_or_null,"item_amount":float_or_null}}],
"page_subtotal":float_or_null}}
Invoice page text:
\"\"\"{text}\"\"\"
"""

            llm_output = call_groq_llm(prompt)

            # Normalize bill items
            items = []
            for it in llm_output.get("bill_items", []):
                items.append(BillItem(
                    item_name=it.get("item_name","").strip(),
                    item_quantity=it.get("item_quantity"),
                    item_rate=it.get("item_rate"),
                    item_amount=it.get("item_amount")
                ))

            pagewise_output.append(PageLineItems(
                page_no=str(i),
                page_type=llm_output.get("page_type","Bill Detail"),
                bill_items=items
            ))

        # Compute totals
        total_items_count = sum(len(p.bill_items) for p in pagewise_output)
        reconciled_amount = sum(
            it.item_amount or 0 for p in pagewise_output for it in p.bill_items
        )

        return BillResponse(
            is_success=True,
            token_usage={
                "total_tokens": total_input_tokens + total_output_tokens,
                "input_tokens": total_input_tokens,
                "output_tokens": total_output_tokens
            },
            data=BillResponseData(
                pagewise_line_items=pagewise_output,
                total_item_count=total_items_count,
                reconciled_amount=reconciled_amount
            )
        )

    except Exception as e:
        return {
            "is_success": False,
            "token_usage": {"total_tokens":0,"input_tokens":0,"output_tokens":0},
            "data": {"pagewise_line_items":[], "total_item_count":0, "reconciled_amount":0},
            "error": str(e)
        }
