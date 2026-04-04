from fastapi import APIRouter
from config.settings import settings

router = APIRouter()


@router.get("/health")
async def health():
    return {
        "status": "ok",
        "provider": settings.llm_provider,
        "model": settings.model_id,
    }
