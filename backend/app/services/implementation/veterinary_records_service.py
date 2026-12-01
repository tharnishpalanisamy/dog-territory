from fastapi import HTTPException
from sqlalchemy import select

from app.core import DogVaccinationStatus, MedicalAssignmentStatus, UserRole, VeterinarianApprovalStatus
from app.models import Dog, MedicalAssignment, MedicalAssistanceRequest, VeterinaryRecord, Veterinarian


class VeterinaryRecordService:
    def __init__(self, db, repository):
        self.db = db
        self.repository = repository

    async def create_veterinary_record(self, data, user):
        veterinarian = await self.db.scalar(select(Veterinarian).where(Veterinarian.user_id == user.id))
        if user.role != UserRole.VETERINARIAN or veterinarian is None or veterinarian.approval_status != VeterinarianApprovalStatus.APPROVED:
            raise HTTPException(403, "An approved veterinarian profile is required")
        assignment = await self.db.get(MedicalAssignment, data.medical_assignment_id)
        if assignment is None or assignment.veterinarian_id != veterinarian.id or assignment.status != MedicalAssignmentStatus.IN_PROGRESS:
            raise HTTPException(403, "An in progress assignment assigned to you is required")
        medical_request = await self.db.get(MedicalAssistanceRequest, assignment.medical_request_id) if assignment.medical_request_id else None
        provisional_id = medical_request.dog_creation_request_id if medical_request else None
        dog_id = assignment.dog_id or (medical_request.dog_id if medical_request else None)
        if dog_id is None and provisional_id is None:
            raise HTTPException(422, "The medical assignment is not associated with a dog")
        values = data.model_dump(exclude={"medical_assignment_id"})
        veterinary_record = VeterinaryRecord(**values, medical_assignment_id=assignment.id,
            assignment_id=assignment.work_assignment_id, dog_id=dog_id, dog_creation_request_id=provisional_id)

        try:
            result = await self.repository.create(veterinary_record)
            if data.vaccination_administered and dog_id is not None:
                dog = await self.db.get(Dog, dog_id)
                if dog is not None:
                    dog.vaccination_status = DogVaccinationStatus.VACCINATED
                    dog.vaccination_date = data.vaccination_date
                    dog.next_booster_due_date = data.next_booster_due_date
            await self.db.commit()

            return result
        except Exception:
            await self.db.rollback()
            raise
