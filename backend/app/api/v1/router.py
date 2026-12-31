from app.api.v1.admin import admin_router
from app.api.v1.assignment import assignment_router
from app.api.v1.assignment_updates import assignment_update_router
from app.api.v1.auth import auth_router
from app.api.v1.chat import chat_router
from app.api.v1.clinic import clinic_router
from app.api.v1.conversation import conversation_router
from app.api.v1.dogs import dog_router
from app.api.v1.dogs.dog_creation_router import (
    admin_router as admin_dog_creation_router,
)
from app.api.v1.dogs.dog_creation_router import router as dog_creation_router
from app.api.v1.dogs.dog_vaccination_router import router as dog_vaccination_router
from app.api.v1.medical_assignment import (
    medical_assignment_router,
    medical_assignment_update_router,
)
from app.api.v1.medical_assignment.medical_assistance_request_router import (
    router as medical_assistance_request_router,
)
from app.api.v1.public import public_router
from app.api.v1.reports import reports_router
from app.api.v1.user import user_router
from app.api.v1.veterinarian import veterinarian_router
from app.api.v1.veterinary_record import (
    veterinary_record_legacy_router,
    veterinary_record_router,
)
from app.api.v1.volunteer import volunteer_router
from fastapi import APIRouter

router = APIRouter(prefix="/api/v1")

router.include_router(public_router)
router.include_router(user_router)
router.include_router(conversation_router)

router.include_router(admin_router)

router.include_router(auth_router)
router.include_router(clinic_router)
router.include_router(volunteer_router)
router.include_router(veterinarian_router)
router.include_router(dog_router)
router.include_router(dog_vaccination_router)
router.include_router(dog_creation_router)
router.include_router(admin_dog_creation_router)
router.include_router(reports_router)
router.include_router(assignment_router)
router.include_router(assignment_update_router)
router.include_router(medical_assignment_router)
router.include_router(medical_assistance_request_router)
router.include_router(medical_assignment_update_router)
router.include_router(veterinary_record_router)
router.include_router(veterinary_record_legacy_router)
router.include_router(chat_router)
