"""add catalog sources

Revision ID: c4d9a78e2f10
Revises: 8b3f3d82c1a4
Create Date: 2026-06-21

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c4d9a78e2f10"
down_revision: Union[str, Sequence[str], None] = "8b3f3d82c1a4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "catalog_sources",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("code", sa.String(), nullable=False),
        sa.Column("display_name", sa.String(), nullable=False),
        sa.Column("source_filename", sa.String(), nullable=True),
        sa.Column("object_count", sa.Integer(), nullable=False),
        sa.Column("imported_at", sa.DateTime(), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_index(op.f("ix_catalog_sources_code"), "catalog_sources", ["code"], unique=True)
    op.create_index(op.f("ix_catalog_sources_id"), "catalog_sources", ["id"], unique=False)

def downgrade() -> None:
    op.drop_index(op.f("ix_catalog_sources_id"), table_name="catalog_sources")
    op.drop_index(op.f("ix_catalog_sources_code"), table_name="catalog_sources")
    op.drop_table("catalog_sources")
