"""add alert deduplication fields

Revision ID: 53cebc6f1d47
Revises: fe14276e8b3b
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "53cebc6f1d47"
down_revision: Union[str, Sequence[str], None] = "fe14276e8b3b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    connection = op.get_bind()
    inspector = sa.inspect(connection)

    columns = {
        column["name"]
        for column in inspector.get_columns("alerts")
    }

    if "last_sent_at" not in columns:
        op.add_column(
            "alerts",
            sa.Column("last_sent_at", sa.DateTime(), nullable=True),
        )

    if "last_sent_price" not in columns:
        op.add_column(
            "alerts",
            sa.Column(
                "last_sent_price",
                sa.Numeric(10, 2),
                nullable=True,
            ),
        )


def downgrade() -> None:
    connection = op.get_bind()
    inspector = sa.inspect(connection)

    columns = {
        column["name"]
        for column in inspector.get_columns("alerts")
    }

    if "last_sent_price" in columns:
        op.drop_column("alerts", "last_sent_price")

    if "last_sent_at" in columns:
        op.drop_column("alerts", "last_sent_at")