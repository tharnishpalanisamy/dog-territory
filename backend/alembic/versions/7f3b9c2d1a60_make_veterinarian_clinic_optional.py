"""allow admins to remove a veterinarian clinic association

Revision ID: 7f3b9c2d1a60
Revises: 5b72c9e140ad
Create Date: 2026-12-01
"""

from typing import Sequence, Union

from alembic import op

revision: str = "7f3b9c2d1a60"
down_revision: Union[str, Sequence[str], None] = "5b72c9e140ad"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column("veterinarians", "clinic_id", nullable=True)


def downgrade() -> None:
    op.alter_column("veterinarians", "clinic_id", nullable=False)
