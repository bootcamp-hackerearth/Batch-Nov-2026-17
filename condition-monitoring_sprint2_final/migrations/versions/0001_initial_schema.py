"""initial schema: the 5 provided tables and the 2 tables created by the application

Tables that already exist are skipped. That is why both set-ups work:
  A) empty database      -> flask db upgrade creates all 7 tables, flask load-data fills them
  B) sql/dataset.sql run -> flask db upgrade only adds alert and work_order
"""
import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

MYSQL = {"mysql_engine": "InnoDB"}


def upgrade():
    existing = sa.inspect(op.get_bind())

    def missing(name):
        return not existing.has_table(name)

    # ---- provided tables (same definitions as sql/dataset.sql) ----
    if missing("asset"):
        op.create_table(
            "asset",
            sa.Column("asset_id", sa.String(20), primary_key=True),
            sa.Column("name", sa.String(100), nullable=False),
            sa.Column("asset_class", sa.String(10), nullable=False),
            sa.Column("criticality", sa.CHAR(1), nullable=False),
            sa.Column("zone", sa.String(20)),
            **MYSQL)

    if missing("sensor"):
        op.create_table(
            "sensor",
            sa.Column("sensor_id", sa.String(20), primary_key=True),
            sa.Column("asset_id", sa.String(20), sa.ForeignKey("asset.asset_id"), nullable=False),
            sa.Column("indicator", sa.String(20), nullable=False),
            sa.Column("unit", sa.String(10), nullable=False),
            **MYSQL)

    if missing("sensor_reading"):
        op.create_table(
            "sensor_reading",
            sa.Column("reading_id", sa.BigInteger, primary_key=True, autoincrement=True),
            sa.Column("sensor_id", sa.String(20), sa.ForeignKey("sensor.sensor_id"), nullable=False),
            sa.Column("reading_time", sa.DateTime, nullable=False),
            sa.Column("value", sa.Numeric(10, 3)),
            sa.UniqueConstraint("sensor_id", "reading_time", name="uq_sensor_time"),
            **MYSQL)

    if missing("threshold"):
        op.create_table(
            "threshold",
            sa.Column("indicator", sa.String(20), primary_key=True),
            sa.Column("asset_class", sa.String(10), primary_key=True),
            sa.Column("limit_value", sa.Numeric(10, 3), nullable=False),
            **MYSQL)

    if missing("failure_record"):
        op.create_table(
            "failure_record",
            sa.Column("failure_id", sa.Integer, primary_key=True, autoincrement=True),
            sa.Column("asset_id", sa.String(20), sa.ForeignKey("asset.asset_id"), nullable=False),
            sa.Column("failed_at", sa.DateTime, nullable=False),
            sa.Column("failure_mode", sa.String(50)),
            **MYSQL)

    # ---- tables created by the application ----
    if missing("alert"):
        op.create_table(
            "alert",
            sa.Column("alert_id", sa.Integer, primary_key=True, autoincrement=True),
            sa.Column("asset_id", sa.String(20), sa.ForeignKey("asset.asset_id"), nullable=False),
            sa.Column("indicator", sa.String(20), nullable=False),
            sa.Column("alert_type", sa.String(10), nullable=False),
            sa.Column("first_reading_time", sa.DateTime, nullable=False),
            sa.Column("raised_at", sa.DateTime, nullable=False),
            sa.Column("status", sa.String(15), nullable=False, server_default="open"),
            sa.Column("false_alarm_reason", sa.String(200)),
            sa.Column("work_order_id", sa.Integer),            # foreign key added below
            sa.CheckConstraint("alert_type IN ('threshold', 'trend')", name="ck_alert_type"),
            sa.CheckConstraint("status IN ('open', 'confirmed', 'false_alarm')", name="ck_alert_status"),
            **MYSQL)

    if missing("work_order"):
        op.create_table(
            "work_order",
            sa.Column("work_order_id", sa.Integer, primary_key=True, autoincrement=True),
            sa.Column("alert_id", sa.Integer, sa.ForeignKey("alert.alert_id"), nullable=False, unique=True),
            sa.Column("asset_id", sa.String(20), sa.ForeignKey("asset.asset_id"), nullable=False),
            sa.Column("priority", sa.CHAR(2), nullable=False),
            sa.Column("created_at", sa.DateTime, nullable=False),
            sa.Column("due_by", sa.DateTime, nullable=False),
            sa.Column("status", sa.String(15), nullable=False, server_default="open"),
            sa.CheckConstraint("priority IN ('P1', 'P2', 'P3')", name="ck_work_order_priority"),
            sa.CheckConstraint("status IN ('open', 'closed')", name="ck_work_order_status"),
            **MYSQL)
        # alert and work_order point at each other, so this key is added after both exist
        op.create_foreign_key("fk_alert_work_order", "alert", "work_order", ["work_order_id"], ["work_order_id"])


def downgrade():
    op.drop_constraint("fk_alert_work_order", "alert", type_="foreignkey")
    op.drop_table("work_order")
    op.drop_table("alert")
    # the provided tables are not dropped: they belong to the dataset, not to the application
