"""Add active status to users."""

from alembic import op
import sqlalchemy as sa


revision = "8a1c2d3e4f56"
down_revision = "47098485a62f"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
    )


def downgrade() -> None:
    op.drop_column("users", "is_active")
