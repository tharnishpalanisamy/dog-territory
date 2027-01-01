from .chat_router import router as chat_router
from .detections import router as detector_router
from .health_router import router as health_router

__all__ = ["chat_router", "detector_router", "health_router"]
