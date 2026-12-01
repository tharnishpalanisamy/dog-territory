"""add clinic registration requests

Revision ID: 9c4e1a7b2d60
Revises: 7f3b9c2d1a60
Create Date: 2026-12-01
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "9c4e1a7b2d60"
down_revision: Union[str, Sequence[str], None] = "7f3b9c2d1a60"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "clinic_registration_requests",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("clinic_name", sa.String(length=150), nullable=False),
        sa.Column("address", sa.Text(), nullable=False),
        sa.Column("city", sa.String(length=100), nullable=False),
        sa.Column("state", sa.String(length=100), nullable=False),
        sa.Column("pincode", sa.String(length=10), nullable=False),
        sa.Column("phone", sa.String(length=20), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("contact_person_name", sa.String(length=150), nullable=False),
        sa.Column("contact_person_designation", sa.String(length=100), nullable=True),
        sa.Column("contact_person_phone", sa.String(length=20), nullable=False),
        sa.Column("registration_number", sa.String(length=100), nullable=True),
        sa.Column("message", sa.Text(), nullable=True),
        sa.Column("submitted_by", sa.Integer(), nullable=True),
        sa.Column("submitted_role", sa.String(length=30), nullable=False),
        sa.Column(
            "status",
            sa.Enum("pending", "approved", "rejected", name="clinic_request_status"),
            nullable=False,
        ),
        sa.Column("reviewed_by", sa.Integer(), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("rejection_reason", sa.Text(), nullable=True),
        sa.Column("clinic_id", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["submitted_by"], ["users.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["reviewed_by"], ["users.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["clinic_id"], ["clinics.id"], ondelete="RESTRICT"),
        sa.UniqueConstraint("clinic_id"),
    )
    op.create_index("ix_clinic_registration_requests_pincode", "clinic_registration_requests", ["pincode"])
    op.create_index("ix_clinic_registration_requests_submitted_by", "clinic_registration_requests", ["submitted_by"])
    op.create_index("ix_clinic_registration_requests_status", "clinic_registration_requests", ["status"])


def downgrade() -> None:
    op.drop_index("ix_clinic_registration_requests_status", table_name="clinic_registration_requests")
    op.drop_index("ix_clinic_registration_requests_submitted_by", table_name="clinic_registration_requests")
    op.drop_index("ix_clinic_registration_requests_pincode", table_name="clinic_registration_requests")
    op.drop_table("clinic_registration_requests")
