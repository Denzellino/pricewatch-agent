"""add product monitoring status

Revision ID: fe14276e8b3b
Revises: 465003b3825f
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "fe14276e8b3b"
down_revision: Union[str, Sequence[str], None] = "465003b3825f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    connection = op.get_bind()
    inspector = sa.inspect(connection)

    columns = {
        column["name"]
        for column in inspector.get_columns("products")
    }

    if "last_checked_at" not in columns:
        op.add_column(
            "products",
            sa.Column("last_checked_at", sa.DateTime(), nullable=True),
        )

    if "last_success_at" not in columns:
        op.add_column(
            "products",
            sa.Column("last_success_at", sa.DateTime(), nullable=True),
        )

    if "last_error" not in columns:
        op.add_column(
            "products",
            sa.Column("last_error", sa.Text(), nullable=True),
        )

    if "consecutive_failures" not in columns:
        op.add_column(
            "products",
            sa.Column(
                "consecutive_failures",
                sa.Integer(),
                nullable=False,
                server_default="0",
            ),
        )


def downgrade() -> None:
    connection = op.get_bind()
    inspector = sa.inspect(connection)

    columns = {
        column["name"]
        for column in inspector.get_columns("products")
    }

    if "consecutive_failures" in columns:
        op.drop_column("products", "consecutive_failures")

    if "last_error" in columns:
        op.drop_column("products", "last_error")

    if "last_success_at" in columns:
        op.drop_column("products", "last_success_at")

    if "last_checked_at" in columns:
        op.drop_column("products", "last_checked_at")