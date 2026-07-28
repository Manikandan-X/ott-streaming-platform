"""seed subscription plans

Revision ID: 077f6f2e514f
Revises: 6749259e2f34
Create Date: 2026-07-24 13:57:54.426395

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '077f6f2e514f'
down_revision: Union[str, Sequence[str], None] = '6749259e2f34'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.execute("""
INSERT INTO subscription_plans
(
    name,
    description,
    price,
    duration_days,
    max_devices,
    video_quality,
    download_allowed,
    is_active,
    created_at,
    updated_at
)
VALUES
(
    'Free',
    'Free streaming plan',
    0,
    30,
    1,
    '480p',
    FALSE,
    TRUE,
    NOW(),
    NOW()
),
(
    'Basic',
    'Basic monthly subscription',
    199,
    30,
    2,
    '720p',
    TRUE,
    TRUE,
    NOW(),
    NOW()
),
(
    'Premium',
    'Premium monthly subscription',
    499,
    30,
    4,
    '1080p',
    TRUE,
    TRUE,
    NOW(),
    NOW()
);
""")


def downgrade():
    op.execute("""
        DELETE FROM subscription_plans
        WHERE name IN ('Free', 'Basic', 'Premium');
    """)
