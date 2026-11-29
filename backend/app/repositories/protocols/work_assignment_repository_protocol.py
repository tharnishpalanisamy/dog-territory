from typing import Protocol

from app.models import WorkAssignment
from app.models.volunteer import Volunteer


class WorkAssignmentRepositoryProtocol(Protocol):
    async def create(self, assignment) -> WorkAssignment: ...

    async def get_all(self, filters, limit, offset) -> list[WorkAssignment]: ...

    async def get_available(
        self, filters, limit, offset, service_pincodes: list[str] | None = None
    ) -> list[WorkAssignment]: ...

    async def get_assignments_by_volunteer_id(
        self, id: int, filters
    ) -> list[WorkAssignment]: ...

    async def update_assigned_to(
        self, assignment: WorkAssignment, assigned_to: int, assigned_by: int
    ) -> WorkAssignment: ...

    async def get_by_id(self, id) -> WorkAssignment | None: ...

    async def get_volunteer_by_user_id(self, user_id: int) -> Volunteer | None: ...

    async def claim_assignment(
        self, assignment: WorkAssignment, assigned_to
    ) -> WorkAssignment: ...

    async def update_status(self, assignment, status) -> WorkAssignment: ...

    async def update(
        self, assignment: WorkAssignment, fields: dict
    ) -> WorkAssignment: ...

    async def delete(self, assignment: WorkAssignment) -> None: ...
