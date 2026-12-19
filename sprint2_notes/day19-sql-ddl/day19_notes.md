# Day 19 Notes – SQL DDL: Databases, Tables & Constraints
W4D4 | 10-12-2026 | Pod plan MC-19 | Branch: `day19-sql-ddl / feature/schema`

## What it is
DDL (Data Definition Language) defines the structure of a database: `CREATE`, `ALTER`, `DROP`. Constraints (PRIMARY KEY, FOREIGN KEY, UNIQUE, NOT NULL, CHECK, DEFAULT) make the database enforce data rules.

## Why it is used
The reliability of MFG-CP-05 depends on correct data: a reading must belong to a real sensor, a sensor to a real asset, an alert to a real asset. Constraints guarantee that even if the application has a bug.

## Key terms
- `CREATE TABLE`, data types
- PRIMARY KEY, FOREIGN KEY
- UNIQUE, NOT NULL, CHECK, DEFAULT
- Parent and child tables
- `schema.sql`

## Explain it in 5 points
1. Create parent tables before child tables.
2. Foreign keys protect relationships between tables.
3. CHECK and UNIQUE stop bad data at the source.
4. Choose data types deliberately (DECIMAL, DATETIME, VARCHAR length).
5. Keep the schema in version control.

## Where it is used in MFG-CP-05
`reading.sensor_id` is a foreign key to `sensor.sensor_id`, so a reading for a non-existent sensor cannot be stored.

## Today's project task (MFG-CP-05)
Create MySQL table `model_version` with its SQLAlchemy model. Implement `POST /api/v1/readings` (batch of readings); error 422 for an unknown sensor.

## Doubts to clear with pod or trainer
- Which columns need an index?
- ON DELETE behaviour for foreign keys?

## My own notes
(Write in your own words after the discussion.)
