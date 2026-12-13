"""add shared N.I.N.A. equipment identity mapping

Revision ID: b1c2d3e4f5a6
Revises: 9c1d2e3f4a5b
Create Date: 2026-11-21
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b1c2d3e4f5a6"
down_revision: Union[str, Sequence[str], None] = "9c1d2e3f4a5b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "nina_equipment_imports",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("source", sa.String(length=512), nullable=False),
        sa.Column("device_id", sa.String(length=512), nullable=False),
        sa.Column("equipment_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["equipment_id"], ["equipment.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("equipment_id"),
        sa.UniqueConstraint("source", "device_id", name="uq_nina_equipment_source_device"),
    )
    op.create_index(
        op.f("ix_nina_equipment_imports_id"),
        "nina_equipment_imports",
        ["id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_nina_equipment_imports_id"), table_name="nina_equipment_imports")
    op.drop_table("nina_equipment_imports")
