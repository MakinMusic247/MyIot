"""create telemetry table

Revision ID: 514af5461aaf
Revises: db05533a5849
Create Date: 2026-12-09 20:48:41.274891

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '514af5461aaf'
down_revision: Union[str, Sequence[str], None] = 'db05533a5849'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "telemetry",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("device_id", sa.String(255), nullable=False),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("metric", sa.String(64), nullable=False),
        sa.Column("value", sa.Float(), nullable=False),
        sa.Column("unit", sa.String(16), nullable=True),
        sa.UniqueConstraint("device_id", "metric", "ts", name="uq_telemetry_sample"),
    )
    op.create_index("ix_telemetry_device_ts", "telemetry", ["device_id", "ts"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_telemetry_device_ts", table_name="telemetry")
    op.drop_table("telemetry")
