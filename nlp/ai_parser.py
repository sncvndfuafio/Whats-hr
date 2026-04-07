import os
import json
import logging
import re
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from utils.date_extractor import DateExtractor

load_dotenv()
logger = logging.getLogger(__name__)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY missing. Please add it to your .env file.")

client = Groq(api_key=GROQ_API_KEY)
MODEL_NAME = "llama-3.1-8b-instant"
TIMEOUT = 30

PROMPT_TEMPLATE = """You are an expert data extractor. Extract all meaningful information from the user's message as key-value pairs.

Rules:
- Convert any Urdu text to English.
- Extract the following fields if present: name, field, joining_date, salary, commission.
- name: person's name (string). If not present, use "".
- field: job role (string). If not present, use "".
- joining_date: date in "DD Month" format (e.g., "12 March"). If not present, use "unknown".
- salary: numeric amount (integer, no commas). If not present, omit.
- commission: percentage (string with %, e.g., "20%"). If not present, omit.
- intent: always "data".
- Output ONLY valid JSON, no extra text.

Examples:

Input: "Arham SEO Expert joining date 12 March salary 50000 commission 20%"
Output: {"name": "Arham", "field": "SEO Expert", "joining_date": "12 March", "salary": 50000, "commission": "20%", "intent": "data"}

Input: "Sara graphic designer salary 60k commission 15%"
Output: {"name": "Sara", "field": "Graphic Designer", "salary": 60000, "commission": "15%", "intent": "data"}

Input: "Ali web developer joining date 1 April salary 50,000"
Output: {"name": "Ali", "field": "Web Developer", "joining_date": "1 April", "salary": 50000, "intent": "data"}

Input: "Bilal data scientist commission 20 percent"
Output: {"name": "Bilal", "field": "Data Scientist", "commission": "20%", "intent": "data"}

Input: "Ahsan machine learner"
Output: {"name": "Ahsan", "field": "Machine Learner", "joining_date": "unknown", "intent": "data"}

Now process this message: {text}
Output ONLY JSON:"""

def parse_with_ai(text: str) -> dict:
    if len(text) > 1500:
        text = text[:1500] + "..."
        logger.debug("Truncated input to 1500 chars.")

    prompt = PROMPT_TEMPLATE.replace('{text}', text)

    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=MODEL_NAME,
            temperature=0.0,
            max_tokens=300,
            timeout=TIMEOUT,
        )
        response_text = chat_completion.choices[0].message.content.strip()
        logger.debug(f"Raw Groq response: {response_text}")

        start = response_text.find('{')
        end = response_text.rfind('}') + 1
        if start != -1 and end != -1:
            json_str = response_text[start:end]
            parsed = json.loads(json_str)
        else:
            parsed = {}
    except Exception as e:
        logger.error(f"Groq API error: {e}")
        parsed = {}

    # Post-process salary and commission to normalise formats
    if 'salary' in parsed:
        salary = parsed['salary']
        if isinstance(salary, str):
            # Remove commas, spaces, and convert "k" to thousands
            salary = salary.replace(',', '').replace(' ', '').lower()
            if 'k' in salary:
                salary = float(salary.replace('k', '')) * 1000
            # Remove any non-numeric characters except dot
            salary = re.sub(r'[^0-9.]', '', str(salary))
            try:
                parsed['salary'] = int(float(salary))
            except:
                pass
    if 'commission' in parsed:
        commission = parsed['commission']
        if isinstance(commission, str):
            # Normalise "20 percent" to "20%"
            if 'percent' in commission.lower():
                commission = commission.lower().replace('percent', '%').strip()
            # Ensure it ends with %
            if not commission.endswith('%'):
                commission = commission + '%'
            parsed['commission'] = commission

    # Second pass: extract date using regex if AI missed it
    if parsed.get('joining_date') in [None, "", "unknown"]:
        extracted_date = DateExtractor.extract(text)
        if extracted_date:
            parsed['joining_date'] = extracted_date
            logger.info(f"Recovered date via regex: {extracted_date}")

    # Ensure required keys exist
    parsed.setdefault('name', '')
    parsed.setdefault('field', '')
    parsed.setdefault('joining_date', 'unknown')
    parsed.setdefault('intent', 'data')
    return parsed