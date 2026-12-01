from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.core import MedicalRequestStatus, MedicalSeverity
from app.models import DogCreationRequest, MedicalAssignment, MedicalAssistanceRequest, WorkAssignment


class MedicalAssistanceRequestRepository:
    def __init__(self, db):
        self.db = db

    async def create(self, request):
        self.db.add(request)
        await self.db.flush()
        await self.db.refresh(request)
        return request

    async def get_by_id(self, request_id: int):
        return await self.db.scalar(
            select(MedicalAssistanceRequest)
            .options(
                selectinload(MedicalAssistanceRequest.requester),
                selectinload(MedicalAssistanceRequest.dog),
                selectinload(MedicalAssistanceRequest.dog_creation_request).selectinload(DogCreationRequest.images),
                selectinload(MedicalAssistanceRequest.work_assignment),
                selectinload(MedicalAssistanceRequest.medical_assignment),
            )
            .where(MedicalAssistanceRequest.id == request_id)
        )

    async def get_for_assignment(self, assignment_id: int):
        return await self.db.scalar(
            select(MedicalAssistanceRequest)
            .options(
                selectinload(MedicalAssistanceRequest.medical_assignment),
                selectinload(MedicalAssistanceRequest.dog_creation_request).selectinload(DogCreationRequest.images),
            )
            .where(MedicalAssistanceRequest.work_assignment_id == assignment_id)
            .order_by(MedicalAssistanceRequest.created_at.desc())
        )

    async def has_pending(self, assignment_id: int):
        return await self.db.scalar(
            select(MedicalAssistanceRequest.id).where(
                MedicalAssistanceRequest.work_assignment_id == assignment_id,
                MedicalAssistanceRequest.status == MedicalRequestStatus.PENDING,
            ).limit(1)
        ) is not None

    async def list(self, status_filter, severity, limit: int, offset: int):
        query = select(MedicalAssistanceRequest).options(
            selectinload(MedicalAssistanceRequest.requester),
            selectinload(MedicalAssistanceRequest.dog),
            selectinload(MedicalAssistanceRequest.dog_creation_request).selectinload(DogCreationRequest.images),
            selectinload(MedicalAssistanceRequest.work_assignment),
            selectinload(MedicalAssistanceRequest.medical_assignment),
        )
        count_query = select(func.count(MedicalAssistanceRequest.id))
        conditions = []
        if status_filter is not None:
            conditions.append(MedicalAssistanceRequest.status == status_filter)
        if severity is not None:
            conditions.append(MedicalAssistanceRequest.severity == severity)
        result = await self.db.scalars(query.where(*conditions).order_by(
            (MedicalAssistanceRequest.severity == MedicalSeverity.CRITICAL).desc(),
            MedicalAssistanceRequest.created_at.desc(),
        ).limit(limit).offset(offset))
        total = await self.db.scalar(count_query.where(*conditions))
        return result.unique().all(), total or 0

    async def get_work_assignment(self, assignment_id):
        return await self.db.scalar(
            select(WorkAssignment).options(selectinload(WorkAssignment.report))
            .where(WorkAssignment.id == assignment_id)
        )

    async def get_medical_assignment_for_request(self, request_id):
        return await self.db.scalar(select(MedicalAssignment).where(
            MedicalAssignment.medical_request_id == request_id
        ))
