from app.api.v1.routers import chat_router, detector_router, health_router
from fastapi import APIRouter

router = APIRouter(prefix="/api/v1")

router.include_router(health_router)
router.include_router(chat_router)
router.include_router(detector_router)
