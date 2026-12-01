"""add provisional dog creation workflow

Revision ID: 43d2a0f7c891
Revises: 2d5e8af0e97d
Create Date: 2026-12-01
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "43d2a0f7c891"
down_revision: Union[str, Sequence[str], None] = "2d5e8af0e97d"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("ALTER TYPE assignment_type_enum ADD VALUE IF NOT EXISTS 'dog_identification'")
    # These types are created explicitly with checkfirst below. Disable the
    # table-level Enum create hook so an existing type is not created twice.
    condition = sa.Enum("healthy", "sick", "injured", "unknown", name="dog_medical_condition_enum", create_type=False)
    collar = sa.Enum("pending", "printed", "attached", name="collar_status_enum", create_type=False)
    status = sa.Enum("pending", "approved", "rejected", "linked", name="dog_creation_status_enum", create_type=False)
    condition.create(op.get_bind(), checkfirst=True)
    collar.create(op.get_bind(), checkfirst=True)
    status.create(op.get_bind(), checkfirst=True)
    op.create_table(
        "dog_creation_requests",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("dog_code", sa.String(20), nullable=True),
        sa.Column("dog_number", sa.Integer(), nullable=True),
        sa.Column("estimated_age", sa.Integer(), nullable=True),
        sa.Column("color", sa.String(50), nullable=True),
        sa.Column("description", sa.String(255), nullable=True),
        sa.Column("state", sa.String(50), nullable=False),
        sa.Column("district", sa.String(50), nullable=False),
        sa.Column("area_name", sa.String(100), nullable=False),
        sa.Column("pincode", sa.String(6), nullable=False),
        sa.Column("latitude", sa.Numeric(10, 7), nullable=True),
        sa.Column("longitude", sa.Numeric(10, 7), nullable=True),
        sa.Column("medical_condition", condition, nullable=False, server_default="unknown"),
        sa.Column("medical_notes", sa.Text(), nullable=True),
        sa.Column("collar_status", collar, nullable=False, server_default="pending"),
        sa.Column("collar_attached_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("collar_failure_reason", sa.Text(), nullable=True),
        sa.Column("status", status, nullable=False, server_default="pending"),
        sa.Column("submitted_by", sa.Integer(), sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("reviewed_by", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("rejection_reason", sa.Text(), nullable=True),
        sa.Column("dog_id", sa.Integer(), sa.ForeignKey("dogs.id", ondelete="SET NULL"), nullable=True),
        sa.Column("work_assignment_id", sa.Integer(), sa.ForeignKey("work_assignments.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_dog_creation_requests_status", "dog_creation_requests", ["status"])
    op.create_index("ix_dog_creation_requests_dog_code", "dog_creation_requests", ["dog_code"], unique=True)
    op.create_index("ix_dog_creation_requests_pincode", "dog_creation_requests", ["pincode"])
    op.create_index("ix_dog_creation_requests_submitted_by", "dog_creation_requests", ["submitted_by"])
    op.create_index("ix_dog_creation_requests_dog_id", "dog_creation_requests", ["dog_id"])
    op.create_index("ix_dog_creation_requests_work_assignment_id", "dog_creation_requests", ["work_assignment_id"])
    op.alter_column("medical_assistance_requests", "work_assignment_id", existing_type=sa.Integer(), nullable=True)
    op.add_column("medical_assistance_requests", sa.Column("dog_creation_request_id", sa.Integer(), nullable=True))
    op.create_foreign_key("fk_medical_assistance_requests_dog_creation_request_id", "medical_assistance_requests", "dog_creation_requests", ["dog_creation_request_id"], ["id"], ondelete="SET NULL")
    op.create_index("ix_medical_assistance_requests_dog_creation_request_id", "medical_assistance_requests", ["dog_creation_request_id"])
    op.drop_constraint("veterinary_records_dog_id_fkey", "veterinary_records", type_="foreignkey")
    op.create_foreign_key("fk_veterinary_records_dog_id", "veterinary_records", "dogs", ["dog_id"], ["id"], ondelete="SET NULL")
    op.alter_column("veterinary_records", "dog_id", existing_type=sa.Integer(), nullable=True)
    op.add_column("veterinary_records", sa.Column("dog_creation_request_id", sa.Integer(), nullable=True))
    op.add_column("veterinary_records", sa.Column("medical_assignment_id", sa.Integer(), nullable=True))
    op.add_column("veterinary_records", sa.Column("vaccination_administered", sa.Boolean(), server_default=sa.false(), nullable=False))
    op.add_column("veterinary_records", sa.Column("vaccination_date", sa.DateTime(timezone=True), nullable=True))
    op.add_column("veterinary_records", sa.Column("next_booster_due_date", sa.DateTime(timezone=True), nullable=True))
    op.create_foreign_key("fk_veterinary_records_dog_creation_request_id", "veterinary_records", "dog_creation_requests", ["dog_creation_request_id"], ["id"], ondelete="SET NULL")
    op.create_foreign_key("fk_veterinary_records_medical_assignment_id", "veterinary_records", "medical_assignments", ["medical_assignment_id"], ["id"], ondelete="SET NULL")
    op.create_index("ix_veterinary_records_dog_creation_request_id", "veterinary_records", ["dog_creation_request_id"])
    op.create_index("ix_veterinary_records_medical_assignment_id", "veterinary_records", ["medical_assignment_id"])
    image_type = sa.Enum("dog_photo", "collar_evidence", name="dog_creation_image_type", create_type=False)
    image_type.create(op.get_bind(), checkfirst=True)
    op.create_table(
        "dog_creation_request_images",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("request_id", sa.Integer(), sa.ForeignKey("dog_creation_requests.id", ondelete="CASCADE"), nullable=False),
        sa.Column("storage_key", sa.String(500), nullable=False, unique=True),
        sa.Column("image_url", sa.String(1000), nullable=True),
        sa.Column("image_type", image_type, nullable=False, server_default="dog_photo"),
        sa.Column("uploaded_by", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_dog_creation_request_images_request_id", "dog_creation_request_images", ["request_id"])


def downgrade() -> None:
    op.drop_index("ix_veterinary_records_medical_assignment_id", table_name="veterinary_records")
    op.drop_index("ix_veterinary_records_dog_creation_request_id", table_name="veterinary_records")
    op.drop_constraint("fk_veterinary_records_medical_assignment_id", "veterinary_records", type_="foreignkey")
    op.drop_constraint("fk_veterinary_records_dog_creation_request_id", "veterinary_records", type_="foreignkey")
    op.drop_column("veterinary_records", "next_booster_due_date")
    op.drop_column("veterinary_records", "vaccination_date")
    op.drop_column("veterinary_records", "vaccination_administered")
    op.drop_column("veterinary_records", "medical_assignment_id")
    op.drop_column("veterinary_records", "dog_creation_request_id")
    op.alter_column("veterinary_records", "dog_id", existing_type=sa.Integer(), nullable=False)
    op.drop_constraint("fk_veterinary_records_dog_id", "veterinary_records", type_="foreignkey")
    op.create_foreign_key("veterinary_records_dog_id_fkey", "veterinary_records", "dogs", ["dog_id"], ["id"], ondelete="CASCADE")
    op.drop_index("ix_medical_assistance_requests_dog_creation_request_id", table_name="medical_assistance_requests")
    op.drop_constraint("fk_medical_assistance_requests_dog_creation_request_id", "medical_assistance_requests", type_="foreignkey")
    op.drop_column("medical_assistance_requests", "dog_creation_request_id")
    op.alter_column("medical_assistance_requests", "work_assignment_id", existing_type=sa.Integer(), nullable=False)
    op.drop_index("ix_dog_creation_request_images_request_id", table_name="dog_creation_request_images")
    op.drop_table("dog_creation_request_images")
    op.execute("DROP TYPE IF EXISTS dog_creation_image_type")
    for index in ("ix_dog_creation_requests_work_assignment_id", "ix_dog_creation_requests_dog_id", "ix_dog_creation_requests_submitted_by", "ix_dog_creation_requests_pincode", "ix_dog_creation_requests_dog_code", "ix_dog_creation_requests_status"):
        op.drop_index(index, table_name="dog_creation_requests")
    op.drop_table("dog_creation_requests")
    op.execute("DROP TYPE IF EXISTS dog_creation_status_enum")
    op.execute("DROP TYPE IF EXISTS collar_status_enum")
    op.execute("DROP TYPE IF EXISTS dog_medical_condition_enum")
