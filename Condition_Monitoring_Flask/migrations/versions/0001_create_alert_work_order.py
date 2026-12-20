"""Create trainee alert and work_order tables; the five dataset tables are preloaded."""
from alembic import op
import sqlalchemy as sa

revision = '0001_alert_work_order'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        'alert',
        sa.Column('alert_id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('asset_id', sa.String(length=20), nullable=False),
        sa.Column('indicator', sa.String(length=20), nullable=False),
        sa.Column('alert_type', sa.String(length=10), nullable=False),
        sa.Column('first_reading_time', sa.DateTime(), nullable=False),
        sa.Column('last_reading_time', sa.DateTime(), nullable=True),
        sa.Column('raised_at', sa.DateTime(), nullable=False),
        sa.Column('status', sa.String(length=15), nullable=False),
        sa.Column('false_alarm_reason', sa.String(length=200), nullable=True),
        sa.Column('work_order_id', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['asset_id'], ['asset.asset_id']),
        sa.PrimaryKeyConstraint('alert_id')
    )
    op.create_index('ix_alert_asset_id', 'alert', ['asset_id'])
    op.create_index('ix_alert_status', 'alert', ['status'])
    op.create_table(
        'work_order',
        sa.Column('work_order_id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('alert_id', sa.Integer(), nullable=False),
        sa.Column('asset_id', sa.String(length=20), nullable=False),
        sa.Column('priority', sa.String(length=2), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('due_by', sa.DateTime(), nullable=False),
        sa.Column('status', sa.String(length=15), nullable=False),
        sa.ForeignKeyConstraint(['alert_id'], ['alert.alert_id']),
        sa.ForeignKeyConstraint(['asset_id'], ['asset.asset_id']),
        sa.PrimaryKeyConstraint('work_order_id'),
        sa.UniqueConstraint('alert_id', name='uq_work_order_alert')
    )
    op.create_index('ix_work_order_asset_id', 'work_order', ['asset_id'])
    # The design has a nullable reverse link from alert to its generated work order.
    op.create_foreign_key('fk_alert_work_order', 'alert', 'work_order', ['work_order_id'], ['work_order_id'])

def downgrade():
    op.drop_constraint('fk_alert_work_order', 'alert', type_='foreignkey')
    op.drop_index('ix_work_order_asset_id', table_name='work_order')
    op.drop_table('work_order')
    op.drop_index('ix_alert_status', table_name='alert')
    op.drop_index('ix_alert_asset_id', table_name='alert')
    op.drop_table('alert')
