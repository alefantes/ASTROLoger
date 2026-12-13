"""add source folder to sessions

Revision ID: a6d4f2c8b1e7
Revises: f2a7c8d9e1b3
Create Date: 2026-07-06
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a6d4f2c8b1e7"
down_revision: Union[str, Sequence[str], None] = "f2a7c8d9e1b3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("sessions", sa.Column("source_folder_path", sa.String(), nullable=True))


def downgrade() -> None:
    op.drop_column("sessions", "source_folder_path")
