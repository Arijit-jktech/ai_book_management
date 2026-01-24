import asyncio
from typing import Optional

from app.core.config import settings

class LLMService:
    def __init__(self):
        if not settings.GROQ_API_KEY:
            raise RuntimeError("GROQ_API_KEY is not set")
        self._api_key = settings.GROQ_API_KEY
        self.model = settings.GROQ_MODEL
        self._client = None

    def _init_client(self):
        if self._client is not None:
            return
        try:
            from groq import Groq
        except Exception as exc:
            raise RuntimeError("Groq SDK is not available or failed to import") from exc

        try:
            self._client = Groq(api_key=self.api_key)
        except TypeError as exc:
            raise RuntimeError(
                "Groq client initialization failed (likely incompatible groq/httpx versions). "
                "Try upgrading/downgrading `httpx` or `groq`, or use a REST fallback."
            ) from exc
        except Exception as exc:
            raise RuntimeError("Failed to create Groq client") from exc


    async def generate_summary(self, prompt: str) -> str:
        """
        Groq SDK is synchronous, so we call it in async-safe way later if needed.
        For now, we call directly (acceptable for assignment).
        """
        self._init_client()
        
        def _sync_call():
            return self._client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that summarizes books and reviews."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                max_tokens=300,
            )

        loop = asyncio.get_running_loop()
        try:
            return await loop.run_in_executor(None, _sync_call)
        except Exception as exc:
            raise RuntimeError("LLM request failed") from exc
        