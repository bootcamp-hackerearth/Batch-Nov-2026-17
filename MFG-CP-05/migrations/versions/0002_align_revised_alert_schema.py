"""Align an earlier development database with revised TDD alert columns."""
from alembic import op
import sqlalchemy as sa

revision = "0002_align_alert"
down_revision = "0001_alert_work_order"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = set(inspector.get_table_names())
    if "alert" not in tables:
        return
    cols = {c["name"]: c for c in sa.inspect(bind).get_columns("alert")}
    if "raised_at" not in cols and "created_at" in cols:
        op.alter_column("alert", "created_at", new_column_name="raised_at", existing_type=sa.DateTime(), nullable=False)
    cols = {c["name"]: c for c in sa.inspect(bind).get_columns("alert")}
    if "work_order_id" not in cols:
        op.add_column("alert", sa.Column("work_order_id", sa.Integer(), nullable=True))
        if bind.dialect.name != "sqlite" and "work_order" in tables:
            op.create_foreign_key("fk_alert_work_order_id", "alert", "work_order", ["work_order_id"], ["work_order_id"])
        if bind.dialect.name != "sqlite":
            op.create_unique_constraint("uq_alert_work_order_id", "alert", ["work_order_id"])
    cols = {c["name"]: c for c in sa.inspect(bind).get_columns("alert")}
    # Older development builds had a mandatory last_reading_time column.
    # Keep it nullable during upgrade so those databases remain writable.
    if "last_reading_time" in cols and cols["last_reading_time"].get("nullable") is False:
        op.alter_column("alert", "last_reading_time", existing_type=cols["last_reading_time"]["type"], nullable=True)
    if "false_alarm_reason" in cols and getattr(cols["false_alarm_reason"]["type"], "length", None) != 200:
        op.alter_column("alert", "false_alarm_reason", existing_type=cols["false_alarm_reason"]["type"], type_=sa.String(200), existing_nullable=True)
    if bind.dialect.name != "sqlite" and "work_order" in tables:
        fk_names = {fk.get("name") for fk in sa.inspect(bind).get_foreign_keys("alert")}
        if "fk_alert_work_order_id" not in fk_names:
            op.create_foreign_key("fk_alert_work_order_id", "alert", "work_order", ["work_order_id"], ["work_order_id"])
    alert_indexes = {item["name"] for item in sa.inspect(bind).get_indexes("alert")}
    alert_columns = {c["name"] for c in sa.inspect(bind).get_columns("alert")}
    if bind.dialect.name != "sqlite" and "raised_at" in alert_columns and "ix_alert_raised_at" not in alert_indexes:
        op.create_index("ix_alert_raised_at", "alert", ["raised_at"])
    if "work_order" in tables:
        wo_cols = {c["name"]: c for c in sa.inspect(bind).get_columns("work_order")}
        if "priority" in wo_cols and wo_cols["priority"]["type"].length == 1:
            op.alter_column("work_order", "priority", existing_type=sa.String(1), type_=sa.String(2), existing_nullable=False)
            op.execute("UPDATE work_order SET priority = CASE priority WHEN 'A' THEN 'P1' WHEN 'B' THEN 'P2' WHEN 'C' THEN 'P3' ELSE priority END")


def downgrade():
    bind = op.get_bind()
    tables = set(sa.inspect(bind).get_table_names())
    if "alert" not in tables:
        return
    cols = {c["name"]: c for c in sa.inspect(bind).get_columns("alert")}
    # Only reverse the legacy compatibility transform when this database had
    # the old last_reading_time column. Fresh installs remain at revision 0001.
    if "last_reading_time" not in cols:
        return
    if bind.dialect.name != "sqlite" and "work_order_id" in cols:
        fks = {fk.get("name") for fk in sa.inspect(bind).get_foreign_keys("alert")}
        if "fk_alert_work_order_id" in fks:
            op.drop_constraint("fk_alert_work_order_id", "alert", type_="foreignkey")
    if "work_order" in tables:
        wo_cols = {c["name"]: c for c in sa.inspect(bind).get_columns("work_order")}
        if "priority" in wo_cols and getattr(wo_cols["priority"]["type"], "length", None) == 2:
            op.execute("UPDATE work_order SET priority = CASE priority WHEN 'P1' THEN 'A' WHEN 'P2' THEN 'B' WHEN 'P3' THEN 'C' ELSE priority END")
            op.alter_column("work_order", "priority", existing_type=sa.String(2), type_=sa.String(1), existing_nullable=False)
    cols = {c["name"]: c for c in sa.inspect(bind).get_columns("alert")}
    if "raised_at" in cols and "last_reading_time" in cols:
        op.execute("UPDATE alert SET last_reading_time = raised_at WHERE last_reading_time IS NULL")
        op.alter_column("alert", "last_reading_time", existing_type=cols["last_reading_time"]["type"], nullable=False)
        op.alter_column("alert", "raised_at", new_column_name="created_at", existing_type=sa.DateTime(), nullable=False)
    cols = {c["name"]: c for c in sa.inspect(bind).get_columns("alert")}
    if "work_order_id" in cols:
        op.drop_column("alert", "work_order_id")
