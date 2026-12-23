from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None
REFERENCE = ("asset", "sensor", "sensor_reading", "threshold", "failure_record")


def reference_schema():
    schema = sa.MetaData()
    sa.Table(
        "asset",
        schema,
        sa.Column("asset_id", sa.String(20), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("asset_class", sa.String(10), nullable=False),
        sa.Column("criticality", sa.CHAR(1), nullable=False),
        sa.Column("zone", sa.String(20)),
        mysql_engine="InnoDB",
    )
    sa.Table(
        "sensor",
        schema,
        sa.Column("sensor_id", sa.String(20), primary_key=True),
        sa.Column(
            "asset_id", sa.String(20), sa.ForeignKey("asset.asset_id"), nullable=False
        ),
        sa.Column("indicator", sa.String(20), nullable=False),
        sa.Column("unit", sa.String(10), nullable=False),
        mysql_engine="InnoDB",
    )
    sa.Table(
        "sensor_reading",
        schema,
        sa.Column(
            "reading_id",
            sa.BigInteger().with_variant(sa.Integer(), "sqlite"),
            primary_key=True,
            autoincrement=True,
        ),
        sa.Column(
            "sensor_id",
            sa.String(20),
            sa.ForeignKey("sensor.sensor_id"),
            nullable=False,
        ),
        sa.Column("reading_time", sa.DateTime(), nullable=False),
        sa.Column("value", sa.Numeric(10, 3)),
        sa.UniqueConstraint("sensor_id", "reading_time", name="uq_sensor_time"),
        mysql_engine="InnoDB",
    )
    sa.Table(
        "threshold",
        schema,
        sa.Column("indicator", sa.String(20), primary_key=True),
        sa.Column("asset_class", sa.String(10), primary_key=True),
        sa.Column("limit_value", sa.Numeric(10, 3), nullable=False),
        mysql_engine="InnoDB",
    )
    sa.Table(
        "failure_record",
        schema,
        sa.Column("failure_id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            "asset_id", sa.String(20), sa.ForeignKey("asset.asset_id"), nullable=False
        ),
        sa.Column("failed_at", sa.DateTime(), nullable=False),
        sa.Column("failure_mode", sa.String(50)),
        mysql_engine="InnoDB",
    )
    return schema


def _type_signature(column_type):
    """Normalize reflected dialect types while preserving required dimensions."""
    generic = column_type.as_generic()
    if isinstance(column_type, sa.CHAR):
        kind = sa.CHAR
    elif isinstance(column_type, sa.TIMESTAMP):
        kind = sa.TIMESTAMP
    else:
        kind = type(generic)
    return (
        kind,
        getattr(generic, "length", None),
        getattr(generic, "precision", None),
        getattr(generic, "scale", None),
        bool(getattr(column_type, "unsigned", False)),
        getattr(column_type, "fsp", 0) or 0,
    )


def _validate_reference_schema(bind, inspector, schema):
    """Fail fast on an incompatible pre-existing schema; never repair or drop it."""
    errors = []
    for table in schema.sorted_tables:
        name = table.name
        actual = {col["name"]: col for col in inspector.get_columns(name)}
        expected_names = set(table.columns.keys())
        missing = expected_names - actual.keys()
        extra = actual.keys() - expected_names
        if missing:
            errors.append(f"{name}: missing columns {', '.join(sorted(missing))}")
        if extra:
            errors.append(f"{name}: unexpected columns {', '.join(sorted(extra))}")
        for col in table.columns:
            found = actual.get(col.name)
            if found is None:
                continue
            target_type = col.type.dialect_impl(bind.dialect)
            if _type_signature(found["type"]) != _type_signature(target_type):
                errors.append(f"{name}.{col.name}: incompatible type")
            if found["nullable"] != col.nullable:
                errors.append(f"{name}.{col.name}: incompatible nullability")
            if (
                bind.dialect.name == "mysql"
                and col.autoincrement is True
                and not found.get("autoincrement")
            ):
                errors.append(f"{name}.{col.name}: missing AUTO_INCREMENT")

        expected_pk = tuple(col.name for col in table.primary_key.columns)
        actual_pk = tuple(inspector.get_pk_constraint(name)["constrained_columns"])
        if actual_pk != expected_pk:
            errors.append(f"{name}: incompatible primary key")

        expected_fks = {
            (
                tuple(fk.column_keys),
                fk.referred_table.name,
                tuple(element.column.name for element in fk.elements),
            )
            for fk in table.foreign_key_constraints
        }
        actual_fks = {
            (
                tuple(fk["constrained_columns"]),
                fk["referred_table"],
                tuple(fk["referred_columns"]),
            )
            for fk in inspector.get_foreign_keys(name)
            if fk.get("referred_schema") in (None, inspector.default_schema_name)
        }
        if actual_fks != expected_fks:
            errors.append(f"{name}: incompatible foreign keys")

        expected_unique = {
            tuple(col.name for col in constraint.columns)
            for constraint in table.constraints
            if isinstance(constraint, sa.UniqueConstraint)
        }
        actual_unique = {
            tuple(constraint["column_names"])
            for constraint in inspector.get_unique_constraints(name)
        }
        actual_unique.update(
            tuple(index["column_names"])
            for index in inspector.get_indexes(name)
            if index.get("unique")
        )
        if not expected_unique <= actual_unique:
            errors.append(f"{name}: missing unique constraint(s)")

    if errors:
        raise RuntimeError(
            "Incompatible reference schema; no reference data was changed. "
            "Restore the provided schema or use an empty database. " + "; ".join(errors)
        )


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing = set(inspector.get_table_names()).intersection(REFERENCE)
    schema = reference_schema()
    if existing:
        if existing != set(REFERENCE):
            raise RuntimeError(
                "Partial reference schema; restore the provided dataset "
                "or use an empty database"
            )
        _validate_reference_schema(bind, inspector, schema)
        return
    schema.create_all(bind, checkfirst=False)


def downgrade():
    bind = op.get_bind()
    for name in REFERENCE:
        table = sa.table(name)
        if bind.scalar(sa.select(sa.func.count()).select_from(table)):
            raise RuntimeError(
                "Reference dataset is populated. Downgrade to 0001 only; "
                "use an empty test database for downgrade to base."
            )
    for name in ("failure_record", "threshold", "sensor_reading", "sensor", "asset"):
        op.drop_table(name)
