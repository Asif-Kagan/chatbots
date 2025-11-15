from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.schemas import BusinessOnboardingRequest
from app.services.tenant_service import TenantService
from app.services.crawler_service import CrawlerService
from app.services.openai_service import OpenAIService
from app.services.pinecone_service import PineconeService
from app.utils.embeddings import get_embedding
from app.db.models import TenantConfiguration

router = APIRouter()
crawler_service = CrawlerService()
openai_service = OpenAIService()
pinecone_service = PineconeService()


@router.post("/business")
async def onboard_business(
    onboarding_data: BusinessOnboardingRequest,
    db: AsyncSession = Depends(get_db),
):
    tenant = await TenantService.get_by_id(db, onboarding_data.tenant_id)
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    
    crawled_data = await crawler_service.crawl_website(onboarding_data.website_url)
    if not crawled_data.get("success"):
        raise HTTPException(
            status_code=500,
            detail=f"Failed to crawl website: {crawled_data.get('error')}",
        )
    
    business_info = await crawler_service.extract_business_info(crawled_data)
    
    instructions = f"""You are a helpful assistant for {business_info.get('business_name', onboarding_data.business_name)}.
{business_info.get('description', onboarding_data.business_description or '')}

Help users with:
- Class schedules and availability
- Class registration
- Business information and FAQs
- Location information

Be friendly, professional, and concise in your responses."""
    
    assistant_id = await openai_service.create_assistant(
        onboarding_data.tenant_id,
        instructions,
    )
    
    content_chunks = _chunk_text(crawled_data.get("content", ""))
    vectors = []
    for i, chunk in enumerate(content_chunks):
        embedding = await get_embedding(chunk)
        vectors.append({
            "id": f"{onboarding_data.tenant_id}_{i}",
            "values": embedding,
            "metadata": {
                "text": chunk,
                "tenant_id": onboarding_data.tenant_id,
            },
        })
    
    namespace = f"tenant_{onboarding_data.tenant_id}"
    await pinecone_service.upsert_vectors(vectors, namespace=namespace)
    
    config = await TenantService.get_configuration(db, onboarding_data.tenant_id)
    if config:
        config.openai_assistant_id = assistant_id
        config.pinecone_namespace = namespace
        config.business_name = business_info.get("business_name")
        config.business_description = business_info.get("description")
    else:
        config = TenantConfiguration(
            tenant_id=onboarding_data.tenant_id,
            openai_assistant_id=assistant_id,
            pinecone_namespace=namespace,
            business_name=business_info.get("business_name"),
            business_description=business_info.get("description"),
        )
        db.add(config)
    
    await db.commit()
    await db.refresh(config)
    
    return {
        "success": True,
        "assistant_id": assistant_id,
        "namespace": namespace,
        "business_info": business_info,
    }


def _chunk_text(text: str, chunk_size: int = 1000) -> list:
    words = text.split()
    chunks = []
    current_chunk = []
    current_length = 0
    
    for word in words:
        word_length = len(word) + 1
        if current_length + word_length > chunk_size and current_chunk:
            chunks.append(" ".join(current_chunk))
            current_chunk = [word]
            current_length = word_length
        else:
            current_chunk.append(word)
            current_length += word_length
    
    if current_chunk:
        chunks.append(" ".join(current_chunk))
    
    return chunks

