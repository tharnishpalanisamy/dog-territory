import enum


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    VOLUNTEER = "volunteer"
    USER = "user"
    VETERINARIAN = "veterinarian"


class DogReportType(str, enum.Enum):
    AGGRESSIVE = "aggressive"
    SICK = "sick"
    INJURED = "injured"
    UNCOLLARED = "uncollared"
    DECEASED = "deceased"
    OTHER = "other"


class ReportStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    REJECTED = "rejected"


class AssignmentType(str, enum.Enum):
    DOG_IDENTIFICATION = "dog_identification"
    REGISTRATION = "registration"
    RESCUE = "rescue"
    TRANSPORT = "transport"
    VACCINATION = "vaccination"
    STERILIZATION = "sterilization"
    MEDICAL_CARE = "medical_care"
    FEEDING = "feeding"
    OTHER = "other"


class DogCreationStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    LINKED = "linked"


class DogMedicalCondition(str, enum.Enum):
    HEALTHY = "healthy"
    SICK = "sick"
    INJURED = "injured"
    UNKNOWN = "unknown"


class CollarStatus(str, enum.Enum):
    PENDING = "pending"
    PRINTED = "printed"
    ATTACHED = "attached"


class DogVaccinationStatus(str, enum.Enum):
    UNKNOWN = "unknown"
    NOT_VACCINATED = "not_vaccinated"
    VACCINATED = "vaccinated"


class AssignmentPriority(str, enum.Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class AssignmentStatus(str, enum.Enum):
    OPEN = "open"
    ASSIGNED = "assigned"
    ACCEPTED = "accepted"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class AssignmentUpdateType(str, enum.Enum):
    PROGRESS = "progress"
    NOTE = "note"
    ISSUE = "issue"
    LOCATION = "location"


class VolunteerAvailability(str, enum.Enum):
    WEEKDAYS = "weekdays"
    WEEKENDS = "weekends"
    EVERYDAY = "everyday"
    FLEXIBLE = "flexible"
    UNAVAILABLE = "unavailable"


class VolunteerApprovalStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class VolunteerApprovalDecision(str, enum.Enum):
    APPROVED = "approved"
    REJECTED = "rejected"


class VeterinarianApprovalStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    SUSPENDED = "suspended"


class MedicalAssignmentMode(str, enum.Enum):
    CLINIC = "clinic"
    FIELD = "field"


class MedicalAssignmentStatus(str, enum.Enum):
    OPEN = "open"
    CLAIMED = "claimed"
    IN_PROGRESS = "in_progress"
    READY_FOR_PICKUP = "ready_for_pickup"
    RELEASED = "released"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class MedicalIssueType(str, enum.Enum):
    INJURY = "injury"
    INFECTION = "infection"
    ILLNESS = "illness"
    WOUND = "wound"
    OTHER = "other"


class MedicalSeverity(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class MedicalRequestStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class MedicalAssignmentUpdateType(str, enum.Enum):
    NOTE = "note"
    DIAGNOSIS = "diagnosis"
    TREATMENT = "treatment"
    PROGRESS = "progress"
    READY_FOR_RELEASE = "ready_for_release"
    FOLLOW_UP = "follow_up"


class ClinicRequestStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class DogCreationImageType(str, enum.Enum):
    DOG_PHOTO = "dog_photo"
    COLLAR_EVIDENCE = "collar_evidence"
