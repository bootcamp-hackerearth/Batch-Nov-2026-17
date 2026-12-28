"""Create the application-owned alert and work_order tables.

The five source tables are created by the supplied SQL dataset. The migration
adds the two trainee-owned tables and safely skips them if already present.
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_alert_work_order"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    tables = set(sa.inspect(bind).get_table_names())
    if "alert" not in tables:
        op.create_table(
            "alert",
            sa.Column("alert_id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("asset_id", sa.String(20), sa.ForeignKey("asset.asset_id"), nullable=False),
            sa.Column("indicator", sa.String(20), nullable=False),
            sa.Column("alert_type", sa.String(10), nullable=False),
            sa.Column("first_reading_time", sa.DateTime(), nullable=False),
            sa.Column("raised_at", sa.DateTime(), nullable=False),
            sa.Column("status", sa.String(15), nullable=False, server_default="open"),
            sa.Column("false_alarm_reason", sa.String(200)),
            sa.Column("work_order_id", sa.Integer(), nullable=True, unique=True),
        )
        tables.add("alert")
    if "work_order" not in tables:
        op.create_table(
            "work_order",
            sa.Column("work_order_id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("alert_id", sa.Integer(), sa.ForeignKey("alert.alert_id"), nullable=False, unique=True),
            sa.Column("asset_id", sa.String(20), sa.ForeignKey("asset.asset_id"), nullable=False),
            sa.Column("priority", sa.String(2), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("due_by", sa.DateTime(), nullable=False),
            sa.Column("status", sa.String(15), nullable=False, server_default="open"),
        )
    # Add the reverse FK only after work_order exists. SQLite does not support
    # ALTER ADD CONSTRAINT, so the ORM's FK is enforced by MySQL migrations.
    if bind.dialect.name != "sqlite":
        alert_columns = {c["name"] for c in sa.inspect(bind).get_columns("alert")}
        fk_names = {fk.get("name") for fk in sa.inspect(bind).get_foreign_keys("alert")}
        if "work_order_id" in alert_columns and "fk_alert_work_order_id" not in fk_names:
            op.create_foreign_key(
                "fk_alert_work_order_id", "alert", "work_order",
                ["work_order_id"], ["work_order_id"]
            )
    inspector = sa.inspect(bind)
    indexes = {item["name"] for item in inspector.get_indexes("alert")}
    if "ix_alert_asset_id" not in indexes:
        op.create_index("ix_alert_asset_id", "alert", ["asset_id"])
    if "ix_alert_status" not in indexes:
        op.create_index("ix_alert_status", "alert", ["status"])
    alert_columns = {c["name"] for c in sa.inspect(bind).get_columns("alert")}
    if "raised_at" in alert_columns and "ix_alert_raised_at" not in indexes:
        op.create_index("ix_alert_raised_at", "alert", ["raised_at"])
    if "ix_alert_open_asset_indicator" not in indexes:
        op.create_index("ix_alert_open_asset_indicator", "alert", ["asset_id", "indicator", "status"])


def downgrade():
    bind = op.get_bind()
    tables = set(sa.inspect(bind).get_table_names())
    if "alert" in tables and bind.dialect.name != "sqlite":
        fks = {fk.get("name") for fk in sa.inspect(bind).get_foreign_keys("alert")}
        if "fk_alert_work_order_id" in fks:
            op.drop_constraint("fk_alert_work_order_id", "alert", type_="foreignkey")
    if "work_order" in tables:
        op.drop_table("work_order")
    if "alert" in tables:
        op.drop_table("alert")
