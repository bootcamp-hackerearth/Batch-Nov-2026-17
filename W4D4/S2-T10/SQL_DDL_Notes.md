# S2-T10 – SQL DDL: Databases, Tables & Constraints

## 1. What I Learned Today

Today, I learned about SQL DDL (Data Definition Language). DDL is used to create, modify and delete database structures such as databases and tables.

I understood that database structure is important because it defines how data is stored and organized.

## 2. DDL Commands

I learned five important DDL commands:

### CREATE
- Used to create a new database or table.
- Example: `CREATE TABLE asset (...);`

### ALTER
- Used to modify an existing table.
- We can add, modify or remove columns.

### DROP
- Used to permanently delete a table or database.

### TRUNCATE
- Used to remove all records from a table while keeping its structure.

### RENAME
- Used to change the name of an existing table.

## 3. SQL Constraints

Constraints are rules applied to table columns to maintain data accuracy and integrity.

I learned the following constraints:

| Constraint | What I understood |
|---|---|
| PRIMARY KEY | Uniquely identifies each record. |
| FOREIGN KEY | Connects two related tables. |
| UNIQUE | Prevents duplicate values. |
| NOT NULL | Does not allow empty NULL values. |
| CHECK | Allows only values that satisfy a condition. |
| DEFAULT | Assigns a predefined value when no value is provided. |

## 4. Where I Can Apply These Concepts

In our MFG-CP-05 Predictive Maintenance project, we store information about machines, sensors, readings, alerts and failures.

For example:
- The `asset` table stores machine details.
- The `alert` table stores machine alert information.
- The `failure_event` table stores machine failure information.

We use Primary Keys to identify records and Foreign Keys to establish relationships between tables.

We use CHECK constraints to restrict values such as alert type, alert status and failure mode.

## 5. What I Practised

- Creating databases and tables using MySQL.
- Adding and modifying table columns.
- Understanding Primary Key and Foreign Key relationships.
- Applying UNIQUE, NOT NULL, CHECK and DEFAULT constraints.
- Testing invalid data to understand how constraints work.
- Understanding how database tables are related in our project.

## 6. My Understanding

I understood that DDL is mainly used to manage the structure of a database.

Constraints help us maintain correct and reliable data.

These concepts are useful when designing the database for our Predictive Maintenance project.

## 7. Key Takeaway

DDL defines the database structure, and constraints help ensure that the data follows the required rules.