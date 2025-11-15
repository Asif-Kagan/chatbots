from fastapi import APIRouter

from app.api.v1.endpoints import webhook, admin, onboarding

api_router = APIRouter()

api_router.include_router(webhook.router, prefix="/webhook", tags=["webhook"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
api_router.include_router(onboarding.router, prefix="/onboarding", tags=["onboarding"])

