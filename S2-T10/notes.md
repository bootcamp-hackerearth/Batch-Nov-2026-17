# S2-T10 – SQL DDL: Databases, Tables & Constraints

## Core Concepts

1. SQL DDL defines and modifies database structures using commands such as CREATE, ALTER, DROP and TRUNCATE.

2. A relational database stores data in tables consisting of rows and columns. Data types define the kind of information each column can store.

3. A primary key uniquely identifies a record, while a foreign key establishes relationships between tables and maintains referential integrity.

4. Constraints such as NOT NULL, UNIQUE and CHECK prevent invalid or inconsistent data from entering the database.

5. MySQL provides persistent storage, unlike Python lists that lose their contents when the application restarts.

## Key Tools and Components

- MySQL Server
- MySQL Workbench
- SQL schema files
- Data types
- Primary and foreign keys
- Database constraints

## Application in MFG-CP-05

SQL DDL is used to define tables for assets, sensors, readings, alerts, failure events and model versions.

### Practical Example

An asset table contains asset_id as its primary key. A sensor table references asset_id through a foreign key. This prevents sensors from being associated with nonexistent assets.
