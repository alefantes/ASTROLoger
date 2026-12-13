"""add eula acceptances

Revision ID: 9c1d2e3f4a5b
Revises: 4c2a9d6e8f01
Create Date: 2026-08-24 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "9c1d2e3f4a5b"
down_revision: Union[str, Sequence[str], None] = "4c2a9d6e8f01"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "eula_acceptances",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("eula_version", sa.String(), nullable=False),
        sa.Column("accepted", sa.Boolean(), nullable=False),
        sa.Column("accepted_at", sa.DateTime(), nullable=False),
        sa.Column("source", sa.String(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("eula_version"),
    )
    op.create_index(op.f("ix_eula_acceptances_id"), "eula_acceptances", ["id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_eula_acceptances_id"), table_name="eula_acceptances")
    op.drop_table("eula_acceptances")
