"""seed categories

Revision ID: 99078d0a0192
Revises: 69e31a166c91
Create Date: 2026-07-24 15:02:38.163294

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '99078d0a0192'
down_revision: Union[str, Sequence[str], None] = '69e31a166c91'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.execute("""
        INSERT INTO categories
        (
            name,
            description,
            is_active,
            created_at,
            updated_at
        )
        VALUES
        ('Action', 'Action movies and series', TRUE, NOW(), NOW()),
        ('Comedy', 'Comedy movies and series', TRUE, NOW(), NOW()),
        ('Drama', 'Drama movies and series', TRUE, NOW(), NOW()),
        ('Thriller', 'Thriller movies and series', TRUE, NOW(), NOW()),
        ('Horror', 'Horror movies and series', TRUE, NOW(), NOW()),
        ('Romance', 'Romantic movies and series', TRUE, NOW(), NOW()),
        ('Sci-Fi', 'Science fiction content', TRUE, NOW(), NOW()),
        ('Documentary', 'Documentary content', TRUE, NOW(), NOW()),
        ('Music', 'Music and albums', TRUE, NOW(), NOW());
    """)


def downgrade():
    op.execute("""
        DELETE FROM categories;
    """)
