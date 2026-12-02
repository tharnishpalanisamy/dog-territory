"""Track the assignment and clinic context for each vaccination.

Revision ID: d3f9a2b7c614
Revises: c8a1f4e29d31
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "d3f9a2b7c614"
down_revision: Union[str, Sequence[str], None] = "c8a1f4e29d31"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("dog_vaccinations", sa.Column("origin_assignment_id", sa.Integer(), nullable=True))
    op.create_foreign_key("fk_dog_vaccinations_origin_assignment_id", "dog_vaccinations", "medical_assignments", ["origin_assignment_id"], ["id"], ondelete="SET NULL")
    op.create_index("ix_dog_vaccinations_origin_assignment", "dog_vaccinations", ["origin_assignment_id"])
    op.execute("""UPDATE dog_vaccinations v SET origin_assignment_id = a.id FROM medical_assignments a WHERE a.dog_id = v.dog_id AND a.veterinarian_id = (SELECT id FROM veterinarians WHERE user_id = v.veterinarian_id) AND a.clinic_id = (SELECT clinic_id FROM veterinarians WHERE user_id = v.veterinarian_id)""")


def downgrade() -> None:
    op.drop_index("ix_dog_vaccinations_origin_assignment", table_name="dog_vaccinations")
    op.drop_constraint("fk_dog_vaccinations_origin_assignment_id", "dog_vaccinations", type_="foreignkey")
    op.drop_column("dog_vaccinations", "origin_assignment_id")
