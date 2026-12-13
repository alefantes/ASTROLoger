"""add catalog object reference to sessions

Revision ID: 8b3f3d82c1a4
Revises: e0a2c321ef3b
Create Date: 2026-06-21

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "8b3f3d82c1a4"
down_revision: Union[str, Sequence[str], None] = "e0a2c321ef3b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("sessions") as batch_op:
        batch_op.add_column(sa.Column("catalog_object_id", sa.Integer(), nullable=True))
        batch_op.create_index(
            "ix_sessions_catalog_object_id", ["catalog_object_id"], unique=False
        )
        batch_op.create_foreign_key(
            "fk_sessions_catalog_object_id",
            "catalog_objects",
            ["catalog_object_id"],
            ["id"],
            ondelete="SET NULL",
        )

    # Связываем старые сессии с каталогом там, где имя совпадает точно.
    # MIN(id) делает перенос детерминированным даже при дублях в каталоге.
    op.execute(
        sa.text(
            """
            UPDATE sessions
            SET catalog_object_id = (
                SELECT MIN(catalog_objects.id)
                FROM catalog_objects
                WHERE catalog_objects.name = sessions.object_name
            )
            WHERE object_name IS NOT NULL
              AND EXISTS (
                  SELECT 1
                  FROM catalog_objects
                  WHERE catalog_objects.name = sessions.object_name
              )
            """
        )
    )


def downgrade() -> None:
    with op.batch_alter_table("sessions") as batch_op:
        batch_op.drop_constraint("fk_sessions_catalog_object_id", type_="foreignkey")
        batch_op.drop_index("ix_sessions_catalog_object_id")
        batch_op.drop_column("catalog_object_id")
