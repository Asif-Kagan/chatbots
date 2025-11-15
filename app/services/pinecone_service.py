from typing import List, Dict, Any, Optional
from pinecone import Pinecone, ServerlessSpec
from pinecone.grpc import PineconeGRPC

from app.core.config import settings


class PineconeService:
    def __init__(self):
        self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        self.index_name = settings.PINECONE_INDEX_NAME
        self._ensure_index()

    def _ensure_index(self):
        if self.index_name not in self.pc.list_indexes().names():
            self.pc.create_index(
                name=self.index_name,
                dimension=1536,
                metric="cosine",
                spec=ServerlessSpec(
                    cloud="aws",
                    region="us-east-1",
                ),
            )
        
        self.index = self.pc.Index(self.index_name)

    async def upsert_vectors(
        self,
        vectors: List[Dict[str, Any]],
        namespace: Optional[str] = None,
    ) -> None:
        self.index.upsert(vectors=vectors, namespace=namespace)

    async def query(
        self,
        vector: List[float],
        top_k: int = 5,
        namespace: Optional[str] = None,
        filter: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        results = self.index.query(
            vector=vector,
            top_k=top_k,
            namespace=namespace,
            filter=filter,
        )
        return results.matches

    async def delete_vectors(
        self,
        ids: List[str],
        namespace: Optional[str] = None,
    ) -> None:
        self.index.delete(ids=ids, namespace=namespace)

