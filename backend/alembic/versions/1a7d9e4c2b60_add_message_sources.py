"""add source metadata to messages

Revision ID: 1a7d9e4c2b60
Revises: 5f49ce32736e
Create Date: 2026-12-31

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "1a7d9e4c2b60"
down_revision: Union[str, Sequence[str], None] = "5f49ce32736e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "messages",
        sa.Column(
            "sources",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'"),
        ),
    )


def downgrade() -> None:
    op.drop_column("messages", "sources")
