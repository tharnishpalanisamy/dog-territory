from .auth_dependency import (
    admin_required,
    get_auth_service,
    get_current_user,
    require_roles,
)
from .chat_dependency import get_ai_client, get_chat_service, get_http_client
from .clinic_dependency import get_clinic_service
from .conversation_dependency import (
    get_conversation_repository,
    get_conversation_service,
)
from .dashboard_dependency import get_dashboard_repository, get_dashboard_service
from .dog_dependency import get_dog_service
from .dog_vaccination_dependency import get_dog_vaccination_service
from .medical_assignment_rependecny import (
    get_medical_assignment_repository,
    get_medical_assignment_service,
    get_medical_assignment_update_repository,
    get_medical_assignment_update_service,
)
from .medical_assistance_request_dependency import (
    get_medical_assistance_request_service,
)
from .password_reset_dependency import get_password_reset_service
from .public_dependency import get_public_service
from .reports_dependency import get_reports_service
from .user_dependency import get_user_repository, get_user_service
from .veterinarian_dependency import (
    get_veterinarian_repository,
    get_veterinarian_service,
)
from .veterinary_record_dependency import (
    get_veterinary_record_repository,
    get_veterinary_record_service,
)
from .volunteers_dependency import (
    get_volunteer_repository,
    get_volunteer_service,
    require_approved_volunteer_access,
)
from .work_assignment_dependency import (
    get_work_assignment_service,
    get_work_assignment_update_service,
)

__all__ = [
    "admin_required",
    "get_ai_client",
    "get_auth_service",
    "get_chat_service",
    "get_clinic_service",
    "get_conversation_repository",
    "get_conversation_service",
    "get_current_user",
    "get_dashboard_repository",
    "get_dashboard_service",
    "get_dog_service",
    "get_dog_vaccination_service",
    "get_http_client",
    "get_medical_assignment_repository",
    "get_medical_assignment_service",
    "get_medical_assignment_update_repository",
    "get_medical_assignment_update_service",
    "get_medical_assistance_request_service",
    "get_password_reset_service",
    "get_public_service",
    "get_reports_service",
    "get_user_repository",
    "get_user_service",
    "get_veterinarian_repository",
    "get_veterinarian_service",
    "get_veterinary_record_repository",
    "get_veterinary_record_service",
    "get_volunteer_repository",
    "get_volunteer_service",
    "get_work_assignment_service",
    "get_work_assignment_update_service",
    "require_approved_volunteer_access",
    "require_roles",
]
