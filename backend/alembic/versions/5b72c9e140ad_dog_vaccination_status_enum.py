"""store dog vaccination status as a PostgreSQL enum

Revision ID: 5b72c9e140ad
Revises: 43d2a0f7c891
Create Date: 2026-12-01
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "5b72c9e140ad"
down_revision: Union[str, Sequence[str], None] = "43d2a0f7c891"
branch_labels = None
depends_on = None


def upgrade() -> None:
    status = sa.Enum(
        "unknown",
        "not_vaccinated",
        "vaccinated",
        name="dog_vaccination_status_enum",
    )
    status.create(op.get_bind(), checkfirst=True)
    op.execute(
        """
        ALTER TABLE dogs
        ALTER COLUMN vaccination_status TYPE dog_vaccination_status_enum
        USING CASE
            WHEN vaccination_status IN ('unknown', 'not_vaccinated', 'vaccinated')
                THEN vaccination_status::dog_vaccination_status_enum
            ELSE 'unknown'::dog_vaccination_status_enum
        END
        """
    )


def downgrade() -> None:
    op.alter_column(
        "dogs",
        "vaccination_status",
        existing_type=sa.Enum(
            "unknown",
            "not_vaccinated",
            "vaccinated",
            name="dog_vaccination_status_enum",
        ),
        type_=sa.String(length=20),
        postgresql_using="vaccination_status::text",
        existing_nullable=False,
    )
    sa.Enum(name="dog_vaccination_status_enum").drop(op.get_bind(), checkfirst=True)
