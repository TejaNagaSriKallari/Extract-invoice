# import json
# from openai import OpenAI
# from fastapi import HTTPException
# import os
# from dotenv import load_dotenv

# load_dotenv()

# # Groq LLaMA 3 integration
# GROQ_API_KEY = os.getenv("GROQ_API_KEY")
# if not GROQ_API_KEY:
#     print("Warning: GROQ_API_KEY not set.")

# # Example using Groq API (pseudo Python client)
# # Replace with actual SDK from Groq
# def call_groq_llm(prompt: str) -> dict:
#     """
#     Send prompt to Groq LLaMA 3 model and get structured JSON.
#     """
#     try:
#         # Pseudo API call (replace with Groq SDK)
#         # response = groq_client.completions.create(model="llama-3", prompt=prompt)
#         # For demo, we simulate the LLM JSON output
#         simulated_output = {
#             "page_type": "Bill Detail",
#             "bill_items": [],
#             "page_subtotal": None
#         }
#         return simulated_output
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"LLM call failed: {str(e)}")





# utils/llm_utils.py
import os
import json
from fastapi import HTTPException
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def call_groq_llm(prompt: str) -> dict:
    """
    Call LLM with the given prompt and return JSON.
    """
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role":"user","content":prompt}],
            temperature=0
        )
        raw_content = response.choices[0].message["content"]

        # Extract JSON safely
        start = raw_content.find("{")
        end = raw_content.rfind("}")
        if start == -1 or end == -1:
            return {}
        return json.loads(raw_content[start:end+1])

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM call failed: {str(e)}")
