"""add_paused_subscription_status

Revision ID: fbd82066c1f4
Revises: 1fbf399a28e4
Create Date: 2026-07-31 15:57:21.318875

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'fbd82066c1f4'
down_revision: Union[str, Sequence[str], None] = '1fbf399a28e4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.execute(
        "ALTER TYPE subscriptionstatus ADD VALUE IF NOT EXISTS 'PAUSED';"
    )


def downgrade():
    pass
