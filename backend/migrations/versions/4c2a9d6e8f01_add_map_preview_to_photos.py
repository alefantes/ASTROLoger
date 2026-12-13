"""add map preview flag to photos

Revision ID: 4c2a9d6e8f01
Revises: a6d4f2c8b1e7
Create Date: 2026-07-23 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "4c2a9d6e8f01"
down_revision: Union[str, Sequence[str], None] = "a6d4f2c8b1e7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "photos",
        sa.Column(
            "use_as_map_preview",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
    )
    op.create_index(
        "ux_photos_one_map_preview_per_session",
        "photos",
        ["session_id"],
        unique=True,
        sqlite_where=sa.text("use_as_map_preview = 1"),
    )


def downgrade() -> None:
    op.drop_index("ux_photos_one_map_preview_per_session", table_name="photos")
    op.drop_column("photos", "use_as_map_preview")
