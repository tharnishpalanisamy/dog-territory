"""Add dedicated dog vaccination records and medical workflow indexes.

Revision ID: b84c2e9f610a
Revises: 9c4e1a7b2d60
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "b84c2e9f610a"
down_revision: str | Sequence[str] | None = "9c4e1a7b2d60"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "dog_vaccinations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "dog_id",
            sa.Integer(),
            sa.ForeignKey("dogs.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "veterinarian_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "legacy_veterinary_record_id",
            sa.Integer(),
            sa.ForeignKey("veterinary_records.id", ondelete="SET NULL"),
            nullable=True,
            unique=True,
        ),
        sa.Column("vaccine_name", sa.String(150), nullable=False),
        sa.Column("dosage", sa.String(100), nullable=True),
        sa.Column("administered_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("next_due_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index("ix_dog_vaccinations_id", "dog_vaccinations", ["id"])
    op.create_index("ix_dog_vaccinations_dog_id", "dog_vaccinations", ["dog_id"])
    op.create_index(
        "ix_dog_vaccinations_veterinarian_id", "dog_vaccinations", ["veterinarian_id"]
    )
    op.create_table(
        "dog_vaccination_audits",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "vaccination_id",
            sa.Integer(),
            sa.ForeignKey("dog_vaccinations.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "changed_by",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("previous_values", sa.JSON(), nullable=False),
        sa.Column(
            "changed_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.create_index(
        "ix_dog_vaccination_audits_vaccination_id",
        "dog_vaccination_audits",
        ["vaccination_id"],
    )
    op.create_index(
        "ix_dog_vaccination_audits_changed_by", "dog_vaccination_audits", ["changed_by"]
    )
    op.create_table(
        "dog_creation_vaccination_archive",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "veterinary_record_id",
            sa.Integer(),
            sa.ForeignKey("veterinary_records.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column(
            "dog_creation_request_id",
            sa.Integer(),
            sa.ForeignKey("dog_creation_requests.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "veterinarian_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "vaccination_id",
            sa.Integer(),
            sa.ForeignKey("dog_vaccinations.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "was_administered", sa.Boolean(), nullable=False, server_default=sa.true()
        ),
        sa.Column("vaccine_name", sa.String(150), nullable=False),
        sa.Column("administered_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("next_due_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
    )
    op.create_index(
        "ix_dog_creation_vaccination_archive_dog_creation_request_id",
        "dog_creation_vaccination_archive",
        ["dog_creation_request_id"],
    )

    # Preserve every legacy vaccination entry, including pending and orphaned records.
    op.execute("""
        INSERT INTO dog_creation_vaccination_archive
            (veterinary_record_id, dog_creation_request_id, veterinarian_id, vaccine_name, was_administered,
             administered_at, next_due_date, notes)
        SELECT id, dog_creation_request_id, veterinarian_id, 'Legacy vaccination', vaccination_administered,
               vaccination_date, next_booster_due_date, notes
        FROM veterinary_records WHERE vaccination_administered = true OR vaccination_date IS NOT NULL OR next_booster_due_date IS NOT NULL
    """)
    # Only registered dogs belong in the dedicated vaccination table. If the old
    # date was missing, use the examination timestamp and explain that in notes.
    op.execute("""
        INSERT INTO dog_vaccinations
            (dog_id, veterinarian_id, legacy_veterinary_record_id, vaccine_name,
             administered_at, next_due_date, notes)
        SELECT vr.dog_id, vr.veterinarian_id, vr.id, 'Legacy vaccination',
               COALESCE(vr.vaccination_date, vr.examined_at), vr.next_booster_due_date,
               CASE WHEN vr.vaccination_date IS NULL
                    THEN concat_ws(E'\\n', vr.notes, 'Legacy administration date was missing; examination time used during migration.')
                    ELSE vr.notes END
        FROM veterinary_records vr
        WHERE (vr.vaccination_administered = true OR vr.vaccination_date IS NOT NULL OR vr.next_booster_due_date IS NOT NULL)
          AND vr.dog_id IS NOT NULL
    """)
    op.execute("""
        UPDATE dog_creation_vaccination_archive a SET vaccination_id = v.id
        FROM dog_vaccinations v WHERE v.legacy_veterinary_record_id = a.veterinary_record_id
    """)
    op.execute("""
        DO $$ BEGIN
            IF (SELECT count(*) FROM dog_creation_vaccination_archive) !=
               (SELECT count(*) FROM veterinary_records WHERE vaccination_administered = true OR vaccination_date IS NOT NULL OR next_booster_due_date IS NOT NULL)
            OR (SELECT count(*) FROM dog_creation_vaccination_archive WHERE vaccination_id IS NOT NULL) !=
               (SELECT count(*) FROM veterinary_records WHERE (vaccination_administered = true OR vaccination_date IS NOT NULL OR next_booster_due_date IS NOT NULL) AND dog_id IS NOT NULL)
            OR EXISTS (
                SELECT 1 FROM dog_creation_vaccination_archive a
                JOIN veterinary_records vr ON vr.id = a.veterinary_record_id
                WHERE a.was_administered IS DISTINCT FROM vr.vaccination_administered
                   OR a.veterinarian_id IS DISTINCT FROM vr.veterinarian_id
                   OR a.administered_at IS DISTINCT FROM vr.vaccination_date
                   OR a.next_due_date IS DISTINCT FROM vr.next_booster_due_date
                   OR a.notes IS DISTINCT FROM vr.notes
            )
            OR EXISTS (
                SELECT 1 FROM dog_vaccinations v
                JOIN veterinary_records vr ON vr.id = v.legacy_veterinary_record_id
                WHERE v.dog_id IS DISTINCT FROM vr.dog_id
                   OR v.veterinarian_id IS DISTINCT FROM vr.veterinarian_id
                   OR v.administered_at IS DISTINCT FROM COALESCE(vr.vaccination_date, vr.examined_at)
                   OR v.next_due_date IS DISTINCT FROM vr.next_booster_due_date
            )
            THEN RAISE EXCEPTION 'Vaccination migration verification failed; legacy records were not fully preserved';
            END IF;
        END $$
    """)
    op.drop_column("veterinary_records", "next_booster_due_date")
    op.drop_column("veterinary_records", "vaccination_date")
    op.drop_column("veterinary_records", "vaccination_administered")


def downgrade() -> None:
    op.add_column(
        "veterinary_records",
        sa.Column(
            "vaccination_administered",
            sa.Boolean(),
            server_default=sa.false(),
            nullable=False,
        ),
    )
    op.add_column(
        "veterinary_records",
        sa.Column("vaccination_date", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "veterinary_records",
        sa.Column("next_booster_due_date", sa.DateTime(timezone=True), nullable=True),
    )
    op.execute("""
        UPDATE veterinary_records vr SET vaccination_administered = a.was_administered,
            vaccination_date = a.administered_at, next_booster_due_date = a.next_due_date
        FROM dog_creation_vaccination_archive a WHERE a.veterinary_record_id = vr.id
    """)
    op.execute("""
        UPDATE veterinary_records vr SET vaccination_date = v.administered_at,
            next_booster_due_date = v.next_due_date
        FROM dog_vaccinations v WHERE v.legacy_veterinary_record_id = vr.id
    """)
    op.execute("""
        INSERT INTO veterinary_records
            (dog_id, veterinarian_id, diagnosis, treatment, medication, notes, examined_at,
             vaccination_administered, vaccination_date, next_booster_due_date)
        SELECT dog_id, veterinarian_id, NULL, NULL, NULL, notes, administered_at,
               true, administered_at, next_due_date
        FROM dog_vaccinations WHERE legacy_veterinary_record_id IS NULL
    """)
    op.drop_index(
        "ix_dog_creation_vaccination_archive_dog_creation_request_id",
        table_name="dog_creation_vaccination_archive",
    )
    op.drop_table("dog_creation_vaccination_archive")
    op.drop_index(
        "ix_dog_vaccination_audits_changed_by", table_name="dog_vaccination_audits"
    )
    op.drop_index(
        "ix_dog_vaccination_audits_vaccination_id", table_name="dog_vaccination_audits"
    )
    op.drop_table("dog_vaccination_audits")
    op.drop_constraint(
        "dog_vaccinations_legacy_veterinary_record_id_fkey",
        "dog_vaccinations",
        type_="foreignkey",
    )
    op.drop_index("ix_dog_vaccinations_veterinarian_id", table_name="dog_vaccinations")
    op.drop_index("ix_dog_vaccinations_dog_id", table_name="dog_vaccinations")
    op.drop_index("ix_dog_vaccinations_id", table_name="dog_vaccinations")
    op.drop_table("dog_vaccinations")
