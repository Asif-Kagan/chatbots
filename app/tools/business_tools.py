from typing import Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import TenantConfiguration
from app.services.pinecone_service import PineconeService
from app.services.tenant_service import TenantService
from app.core.database import AsyncSessionLocal
from app.core.redis_client import get_redis
import json


async def get_business_faq(question: Optional[str] = None, tenant_id: Optional[int] = None, user_id: Optional[int] = None) -> str:
    async with AsyncSessionLocal() as session:
        config = await TenantService.get_configuration(session, tenant_id)
        if not config or not config.faq_data:
            return "No FAQ information available."
        
        faq_data = config.faq_data
        
        if question:
            redis = await get_redis()
            cache_key = f"faq:{tenant_id}:{question.lower()}"
            cached = await redis.get(cache_key)
            if cached:
                return cached
            
            pinecone_service = PineconeService()
            if config.pinecone_namespace:
                from app.utils.embeddings import get_embedding
                query_embedding = await get_embedding(question)
                results = await pinecone_service.query(
                    vector=query_embedding,
                    top_k=3,
                    namespace=config.pinecone_namespace,
                )
                
                if results:
                    answer = results[0].get("metadata", {}).get("answer", "")
                    if answer:
                        await redis.setex(cache_key, 3600, answer)
                        return answer
        
        if isinstance(faq_data, dict):
            faq_text = "Frequently Asked Questions:\n\n"
            for q, a in faq_data.items():
                faq_text += f"Q: {q}\nA: {a}\n\n"
            return faq_text
        
        return str(faq_data)


async def get_location(tenant_id: Optional[int] = None, user_id: Optional[int] = None) -> str:
    async with AsyncSessionLocal() as session:
        config = await TenantService.get_configuration(session, tenant_id)
        if not config or not config.location:
            return "Location information not available."
        
        location = config.location
        if isinstance(location, dict):
            location_text = "Business Location:\n"
            if "address" in location:
                location_text += f"Address: {location['address']}\n"
            if "city" in location:
                location_text += f"City: {location['city']}\n"
            if "state" in location:
                location_text += f"State: {location['state']}\n"
            if "zip_code" in location:
                location_text += f"Zip Code: {location['zip_code']}\n"
            if "country" in location:
                location_text += f"Country: {location['country']}\n"
            if "phone" in location:
                location_text += f"Phone: {location['phone']}\n"
            return location_text
        
        return str(location)

