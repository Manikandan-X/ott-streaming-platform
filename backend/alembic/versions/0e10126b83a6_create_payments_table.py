"""create_payments_table

Revision ID: 0e10126b83a6
Revises: 72cebdb402cb
Create Date: 2026-07-31 21:09:46.008424

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0e10126b83a6'
down_revision: Union[str, Sequence[str], None] = '72cebdb402cb'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    op.create_table(
        "payments",

        sa.Column(
            "id",
            sa.Integer(),
            nullable=False,
        ),

        sa.Column(
            "user_id",
            sa.Integer(),
            nullable=False,
        ),

        sa.Column(
            "subscription_id",
            sa.Integer(),
            nullable=False,
        ),

        sa.Column(
            "amount",
            sa.Numeric(10, 2),
            nullable=False,
        ),

        sa.Column(
            "discount_amount",
            sa.Numeric(10, 2),
            nullable=False,
            server_default="0",
        ),

        sa.Column(
            "final_amount",
            sa.Numeric(10, 2),
            nullable=False,
        ),

        sa.Column(
            "payment_method",
            sa.Enum(
                "CARD",
                "UPI",
                "NET_BANKING",
                "WALLET",
                name="paymentmethod",
            ),
            nullable=False,
        ),

        sa.Column(
            "status",
            sa.Enum(
                "PENDING",
                "SUCCESS",
                "FAILED",
                "REFUNDED",
                name="paymentstatus",
            ),
            nullable=False,
            server_default="PENDING",
        ),

        sa.Column(
            "transaction_id",
            sa.String(length=100),
            nullable=False,
        ),

        sa.Column(
            "paid_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
        ),

        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
        ),

        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
        ),

        sa.ForeignKeyConstraint(
            ["subscription_id"],
            ["user_subscriptions.id"],
        ),

        sa.PrimaryKeyConstraint("id"),

        sa.UniqueConstraint("transaction_id"),
    )

    op.create_index(
        op.f("ix_payments_id"),
        "payments",
        ["id"],
        unique=False,
    )


def downgrade() -> None:

    op.drop_index(
        op.f("ix_payments_id"),
        table_name="payments",
    )

    op.drop_table("payments")
