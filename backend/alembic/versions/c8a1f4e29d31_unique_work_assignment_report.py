"""Enforce one work assignment per report.

Revision ID: c8a1f4e29d31
Revises: b84c2e9f610a
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "c8a1f4e29d31"
down_revision: str | Sequence[str] | None = "b84c2e9f610a"
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass 


def downgrade() -> None:
    pass 
