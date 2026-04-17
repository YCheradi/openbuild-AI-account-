"""fix subscription schema

Revision ID: d1f7c3b2a901
Revises: 8ab8519c9e56
Create Date: 2026-04-17 14:55:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd1f7c3b2a901'
down_revision: Union[str, None] = '8ab8519c9e56'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


old_status_enum = sa.Enum('ACTIVE', 'CANCELED', 'EXPIRED', 'PAST_DUE', name='subscriptionstatus')
new_status_enum = sa.Enum('ACTIVE', 'CANCELED', 'EXPIRED', name='subscriptionstatus_new')


def upgrade() -> None:
    op.add_column('subscriptions', sa.Column('plan_name', sa.Enum('BASIC', 'PRO', 'ENTERPRISE', name='subscriptionplan'), nullable=True))
    op.add_column('subscriptions', sa.Column('monthly_generation_limit', sa.Integer(), nullable=True))
    op.add_column('subscriptions', sa.Column('used_generations_this_month', sa.Integer(), nullable=True))
    op.add_column('subscriptions', sa.Column('renewal_date', sa.DateTime(timezone=True), nullable=True))

    op.execute("""
        UPDATE subscriptions
        SET
            plan_name = plan,
            monthly_generation_limit = COALESCE(generations_limit, 10),
            used_generations_this_month = COALESCE(generations_used, 0),
            renewal_date = COALESCE(current_period_end, NOW() + INTERVAL '30 days')
    """)

    op.alter_column('subscriptions', 'plan_name', nullable=False)
    op.alter_column('subscriptions', 'monthly_generation_limit', nullable=False)
    op.alter_column('subscriptions', 'used_generations_this_month', nullable=False)
    op.alter_column('subscriptions', 'renewal_date', nullable=False)

    new_status_enum.create(op.get_bind(), checkfirst=True)
    op.execute("""
        ALTER TABLE subscriptions
        ALTER COLUMN status TYPE subscriptionstatus_new
        USING (
            CASE
                WHEN status::text = 'PAST_DUE' THEN 'EXPIRED'::subscriptionstatus_new
                ELSE status::text::subscriptionstatus_new
            END
        )
    """)
    old_status_enum.drop(op.get_bind(), checkfirst=True)
    op.execute("ALTER TYPE subscriptionstatus_new RENAME TO subscriptionstatus")

    op.drop_column('subscriptions', 'plan')
    op.drop_column('subscriptions', 'stripe_customer_id')
    op.drop_column('subscriptions', 'stripe_subscription_id')
    op.drop_column('subscriptions', 'generations_used')
    op.drop_column('subscriptions', 'generations_limit')
    op.drop_column('subscriptions', 'current_period_start')
    op.drop_column('subscriptions', 'current_period_end')
    op.drop_column('subscriptions', 'canceled_at')


def downgrade() -> None:
    op.add_column('subscriptions', sa.Column('canceled_at', sa.DateTime(timezone=True), nullable=True))
    op.add_column('subscriptions', sa.Column('current_period_end', sa.DateTime(timezone=True), nullable=True))
    op.add_column('subscriptions', sa.Column('current_period_start', sa.DateTime(timezone=True), nullable=True))
    op.add_column('subscriptions', sa.Column('generations_limit', sa.Integer(), nullable=True))
    op.add_column('subscriptions', sa.Column('generations_used', sa.Integer(), nullable=True))
    op.add_column('subscriptions', sa.Column('stripe_subscription_id', sa.String(length=100), nullable=True))
    op.add_column('subscriptions', sa.Column('stripe_customer_id', sa.String(length=100), nullable=True))
    op.add_column('subscriptions', sa.Column('plan', sa.Enum('BASIC', 'PRO', 'ENTERPRISE', name='subscriptionplan'), nullable=True))

    op.execute("""
        UPDATE subscriptions
        SET
            plan = plan_name,
            generations_limit = monthly_generation_limit,
            generations_used = used_generations_this_month,
            current_period_end = renewal_date
    """)

    op.alter_column('subscriptions', 'plan', nullable=False)

    restored_status_enum = sa.Enum('ACTIVE', 'CANCELED', 'EXPIRED', 'PAST_DUE', name='subscriptionstatus_old')
    restored_status_enum.create(op.get_bind(), checkfirst=True)
    op.execute("""
        ALTER TABLE subscriptions
        ALTER COLUMN status TYPE subscriptionstatus_old
        USING status::text::subscriptionstatus_old
    """)
    sa.Enum('ACTIVE', 'CANCELED', 'EXPIRED', name='subscriptionstatus').drop(op.get_bind(), checkfirst=True)
    op.execute("ALTER TYPE subscriptionstatus_old RENAME TO subscriptionstatus")

    op.drop_column('subscriptions', 'renewal_date')
    op.drop_column('subscriptions', 'used_generations_this_month')
    op.drop_column('subscriptions', 'monthly_generation_limit')
    op.drop_column('subscriptions', 'plan_name')
