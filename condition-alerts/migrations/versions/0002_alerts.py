"""Frozen trainee-owned schema: explicit keys, constraints and circular FK."""
from alembic import op
import sqlalchemy as sa

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

def upgrade():
    sqlite = op.get_bind().dialect.name == "sqlite"
    cols = [
        sa.Column("alert_id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("asset_id", sa.String(20), sa.ForeignKey("asset.asset_id"), nullable=False),
        sa.Column("indicator", sa.String(20), nullable=False),
        sa.Column("alert_type", sa.String(10), nullable=False),
        sa.Column("first_reading_time", sa.DateTime(), nullable=False),
        sa.Column("raised_at", sa.DateTime(), nullable=False),
        sa.Column("status", sa.String(15), nullable=False, server_default="open"),
        sa.Column("false_alarm_reason", sa.String(200)),
        sa.Column("work_order_id", sa.Integer()),
        sa.CheckConstraint("alert_type IN ('threshold','trend')", name="ck_alert_type"),
        sa.CheckConstraint("status IN ('open','confirmed','false_alarm')", name="ck_alert_status"),
    ]
    if sqlite:
        cols.append(sa.ForeignKeyConstraint(["work_order_id"], ["work_order.work_order_id"], name="fk_alert_work_order"))
    op.create_table("alert", *cols, mysql_engine="InnoDB")
    op.create_index("ix_alert_asset_indicator_status", "alert", ["asset_id","indicator","status"])
    op.create_index("ix_alert_asset_raised", "alert", ["asset_id","raised_at"])
    op.create_table("work_order",
        sa.Column("work_order_id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("alert_id", sa.Integer(), sa.ForeignKey("alert.alert_id"), nullable=False, unique=True),
        sa.Column("asset_id", sa.String(20), sa.ForeignKey("asset.asset_id"), nullable=False),
        sa.Column("priority", sa.CHAR(2), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("due_by", sa.DateTime(), nullable=False),
        sa.Column("status", sa.String(15), nullable=False, server_default="open"),
        sa.CheckConstraint("priority IN ('P1','P2','P3')", name="ck_work_order_priority"),
        sa.CheckConstraint("status IN ('open','closed')", name="ck_work_order_status"),
        mysql_engine="InnoDB")
    if not sqlite:
        op.create_foreign_key("fk_alert_work_order", "alert", "work_order", ["work_order_id"], ["work_order_id"])

def downgrade():
    if op.get_bind().dialect.name != "sqlite":
        op.drop_constraint("fk_alert_work_order", "alert", type_="foreignkey")
    op.drop_table("work_order")
    op.drop_table("alert")
