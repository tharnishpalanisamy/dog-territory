"""Enforce one work assignment per report.

Revision ID: c8a1f4e29d31
Revises: b84c2e9f610a
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "c8a1f4e29d31"
down_revision: Union[str, Sequence[str], None] = "b84c2e9f610a"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    duplicates = bind.execute(sa.text("SELECT report_id FROM work_assignments GROUP BY report_id HAVING count(*) > 1 LIMIT 1")).first()
    if duplicates:
        raise RuntimeError("Cannot enforce one assignment per report: duplicate assignments already exist")
    op.create_unique_constraint("uq_work_assignments_report_id", "work_assignments", ["report_id"])


def downgrade() -> None:
    op.drop_constraint("uq_work_assignments_report_id", "work_assignments", type_="unique")
