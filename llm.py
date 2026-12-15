# llm.py: one shared call_llm used by baseline.py and brewbuddy.py
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = "gemini-3.5-flash-lite"  # AI Studio me jo free model dikhe, wahi naam yahan likho

def call_llm(system, user):
    """Returns (answer_text, input_tokens, output_tokens) from the API's own usage numbers."""
    resp = client.models.generate_content(
        model=MODEL,
        contents=user,
        config=types.GenerateContentConfig(system_instruction=system),
    )
    u = resp.usage_metadata
    return resp.text, u.prompt_token_count, u.candidates_token_count