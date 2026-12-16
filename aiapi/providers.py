
import asyncio
from openai import AsyncOpenAI
from aiapi.config import get_settings

settings = get_settings()


class AIProviderError(Exception):
    """Raised when the AI provider fails."""
    pass


class AIProvider:
    def __init__(self):
        self.client = None

        if settings.openai_api_key:
            self.client = AsyncOpenAI(
                api_key=settings.openai_api_key,
                timeout=settings.ai_timeout_seconds
            )

    async def answer(self, question: str, context: str) -> str:

        # Local fallback if OpenAI API key is not configured
        if not self.client:
            if context:
                return (
                    "Local demo answer based only on the uploaded "
                    "document context: " + context[:900]
                )

            return (
                "AI provider is not configured. "
                "Add OPENAI_API_KEY to .env to enable AI answers."
            )

        prompt = (
            "Answer only using the supplied document context. "
            "If the answer is not present, say that the documents "
            "do not contain enough information. Do not invent facts.\n\n"
            f"CONTEXT:\n{context[:12000]}\n\n"
            f"QUESTION:\n{question}"
        )

        last_error = None

        for attempt in range(settings.ai_max_retries + 1):
            try:
                response = await self.client.chat.completions.create(
                    model=settings.openai_model,
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.1,
                )

                return (
                    response.choices[0].message.content
                    or "No answer was generated."
                )

            except Exception as exc:
                last_error = exc

                if attempt < settings.ai_max_retries:
                    await asyncio.sleep(0.5 * (attempt + 1))

        raise AIProviderError(
            "The AI provider is temporarily unavailable."
        ) from last_error


# Shared provider instance
provider = AIProvider()
providers = provider
