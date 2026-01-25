from groq import Groq
from app.core.config import settings
import json

client = Groq(api_key=settings.GROQ_API_KEY)

SYSTEM_PROMPT = """
    You are an intent parser for a book recommendation system.

    From the user query, extract:
    - preferred_genres: list of genres user wants (if any)
    - excluded_genres: list of genres user does NOT want (if any)
    - keywords: important topics or themes
    - level: beginner | intermediate | advanced | null

    Return ONLY valid JSON in this format:

    {
    "preferred_genres": [],
    "excluded_genres": [],
    "keywords": [],
    "level": null
    }
"""

def parse_user_intent(user_input: str) -> dict:
    completion = client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_input},
        ],
        temperature=0.0,
        max_tokens=200,
    )

    content = completion.choices[0].message.content.strip()

    try:
        return json.loads(content)
    except Exception:
        # Fallback if LLM fails
        return {
            "preferred_genres": [],
            "excluded_genres": [],
            "keywords": [],
            "level": None,
        }
