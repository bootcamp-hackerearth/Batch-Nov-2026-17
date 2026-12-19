# Day 24 Notes – SQLAlchemy ORM Models & CRUD in Flask
W5D4 | 17-12-2026 | Pod plan MC-24 | Branch: `day24-sqlalchemy / feature/orm-models`

## What it is
An ORM maps Python classes to tables and instances to rows. SQLAlchemy models define columns and relationships, and the session performs add, query, update and delete, saving with `commit()`.

## Why it is used
MFG-CP-05 uses SQLAlchemy models for asset, sensor, reading, window_feature, alert, failure_event and model_version, so the endpoints work with Python objects instead of hand-written SQL.

## Key terms
- `db.Model`, `db.Column`
- `ForeignKey`, `relationship`
- `db.session` add/commit/rollback
- `to_dict()`
- PyMySQL driver

## Explain it in 5 points
1. A model class is a table; an instance is a row.
2. `relationship` lets you navigate between related objects.
3. Nothing is saved until `commit()`.
4. Rollback on errors.
5. Keep the database URL out of the code.

## Where it is used in MFG-CP-05
`Asset` has many `Sensor`; `Sensor` has many `Reading`.

## Today's project task (MFG-CP-05)
Automate acceptance tests T-03 (Silent sensor), T-04 (Work order due time), T-05 (Evaluation metrics), T-06 (False alarm budget), T-07 (Kurtosis), T-08 (Invalid readings) in pytest or Postman.

## Doubts to clear with pod or trainer
- Lazy vs eager loading for readings?
- How do tests use a separate test database?

## My own notes
(Write in your own words after the discussion.)
