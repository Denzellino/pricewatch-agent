"""add alert target reached field

Revision ID: d3e5dd1d01b0
Revises: 53cebc6f1d47
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "d3e5dd1d01b0"
down_revision: Union[str, Sequence[str], None] = "53cebc6f1d47"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    connection = op.get_bind()
    inspector = sa.inspect(connection)

    columns = {
        column["name"]
        for column in inspector.get_columns("alerts")
    }

    if "target_reached_at" not in columns:
        op.add_column(
            "alerts",
            sa.Column("target_reached_at", sa.DateTime(), nullable=True),
        )


def downgrade() -> None:
    connection = op.get_bind()
    inspector = sa.inspect(connection)

    columns = {
        column["name"]
        for column in inspector.get_columns("alerts")
    }

    if "target_reached_at" in columns:
        op.drop_column("alerts", "target_reached_at")