"""Frozen reference schema. Import the untouched dataset before upgrading.

On an empty database this revision creates all five reference tables.
On a fully imported database it adopts the provided tables without changing data.
Downgrade refuses to drop nonempty reference tables.
"""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None
REFERENCE = ("asset", "sensor", "sensor_reading", "threshold", "failure_record")

def upgrade():
    bind = op.get_bind()
    existing = set(sa.inspect(bind).get_table_names()).intersection(REFERENCE)
    if existing:
        if existing != set(REFERENCE):
            raise RuntimeError("Partial reference schema; restore the provided dataset or use an empty database")
        return
    op.create_table("asset",
        sa.Column("asset_id", sa.String(20), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("asset_class", sa.String(10), nullable=False),
        sa.Column("criticality", sa.CHAR(1), nullable=False),
        sa.Column("zone", sa.String(20)), mysql_engine="InnoDB")
    op.create_table("sensor",
        sa.Column("sensor_id", sa.String(20), primary_key=True),
        sa.Column("asset_id", sa.String(20), sa.ForeignKey("asset.asset_id"), nullable=False),
        sa.Column("indicator", sa.String(20), nullable=False),
        sa.Column("unit", sa.String(10), nullable=False), mysql_engine="InnoDB")
    op.create_table("sensor_reading",
        sa.Column("reading_id", sa.BigInteger().with_variant(sa.Integer(), "sqlite"), primary_key=True, autoincrement=True),
        sa.Column("sensor_id", sa.String(20), sa.ForeignKey("sensor.sensor_id"), nullable=False),
        sa.Column("reading_time", sa.DateTime(), nullable=False),
        sa.Column("value", sa.Numeric(10, 3)),
        sa.UniqueConstraint("sensor_id", "reading_time", name="uq_sensor_time"), mysql_engine="InnoDB")
    op.create_table("threshold",
        sa.Column("indicator", sa.String(20), primary_key=True),
        sa.Column("asset_class", sa.String(10), primary_key=True),
        sa.Column("limit_value", sa.Numeric(10, 3), nullable=False), mysql_engine="InnoDB")
    op.create_table("failure_record",
        sa.Column("failure_id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("asset_id", sa.String(20), sa.ForeignKey("asset.asset_id"), nullable=False),
        sa.Column("failed_at", sa.DateTime(), nullable=False),
        sa.Column("failure_mode", sa.String(50)), mysql_engine="InnoDB")

def downgrade():
    bind = op.get_bind()
    for name in REFERENCE:
        table = sa.table(name)
        if bind.scalar(sa.select(sa.func.count()).select_from(table)):
            raise RuntimeError("Reference dataset is populated. Downgrade to 0001 only; use an empty test database for downgrade to base.")
    for name in ("failure_record", "threshold", "sensor_reading", "sensor", "asset"):
        op.drop_table(name)
