"""Add active status to users."""

from alembic import op
import sqlalchemy as sa


revision = "8a1c2d3e4f56"
down_revision = "47098485a62f"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # The initial schema includes this column; keep this revision for databases
    # whose migration history already records it.
    pass


def downgrade() -> None:
    # The initial schema owns this column.
    pass
