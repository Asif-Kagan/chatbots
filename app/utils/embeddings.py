from typing import List
from openai import AsyncOpenAI

from app.core.config import settings


async def get_embedding(text: str) -> List[float]:
    client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    response = await client.embeddings.create(
        model="text-embedding-ada-002",
        input=text,
    )
    return response.data[0].embedding

