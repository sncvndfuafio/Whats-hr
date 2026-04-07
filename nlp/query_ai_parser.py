import os
import json
import logging
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
logger = logging.getLogger(__name__)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY missing. Please add it to your .env file.")

client = Groq(api_key=GROQ_API_KEY)
MODEL_NAME = "llama-3.1-8b-instant"
TIMEOUT = 15

PROMPT_TEMPLATE = """You are an expert at extracting information from user questions about HR data.

Extract the following fields from the query:
- intent: one of ["count", "salary", "commission", "field", "supervisor", "general"]
- name: the person's name (in English, if present)
- supervisor: the supervisor's name (in English, if present)
- field: the field/role (in English, if present)
- time: one of ["today", "month", "none"] (if time mentioned)

Rules:
- Convert Urdu names to English equivalents (e.g., "قاسم" -> "Qasim", "جمال" -> "Jamal").
- Normalise field names to standard forms.
- Output ONLY valid JSON, no extra text.

Examples:

Input: "Qasim ki salary kitni hai"
Output: {"intent": "salary", "name": "Qasim", "time": "none"}

Input: "Jamal ka commission kya hai"
Output: {"intent": "commission", "name": "Jamal", "time": "none"}

Input: "نمان کی سوپر ویژن میں کتنے candidates ہیں"
Output: {"intent": "count", "supervisor": "Noman", "time": "none"}

Input: "کاسم کی کتنی سیلری ہے"
Output: {"intent": "salary", "name": "Qasim", "time": "none"}

Input: "جمال کا کمیشن کتنا ہے"
Output: {"intent": "commission", "name": "Jamal", "time": "none"}

Input: "آج کتنے candidates register ہوئے"
Output: {"intent": "count", "time": "today"}

Input: "Web developer ke under kitne candidates hain"
Output: {"intent": "count", "field": "Web Developer", "time": "none"}

Now process this query: {query}
Output ONLY JSON:"""

def parse_query(query: str) -> dict:
    if not query:
        return {}
    prompt = PROMPT_TEMPLATE.replace('{query}', query)
    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=MODEL_NAME,
            temperature=0.0,
            max_tokens=150,
            timeout=TIMEOUT,
        )
        response = chat_completion.choices[0].message.content.strip()
        logger.debug(f"Raw AI response: {response}")
        start = response.find('{')
        end = response.rfind('}') + 1
        if start != -1 and end != -1:
            json_str = response[start:end]
            return json.loads(json_str)
        else:
            logger.error("No JSON in AI response")
            return {}
    except Exception as e:
        logger.error(f"Groq API error: {e}")
        return {}