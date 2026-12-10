# Day 19 – SQL DDL: Databases, Tables & Constraints

## 1. Relational Database Fundamentals

- **SQL:** Structured Query Language, used to work with relational databases.
- **DDL (Data Definition Language):** Used to create, modify and remove database structures.
- **Database:** An organised collection of data that persists after an application restarts.
- **Table:** Stores related data in rows and columns.
- **Row:** A single record. **Column:** A field with a defined data type.
- **Schema:** The structure of a database, including tables, columns and relationships.
- **Normalisation:** Organising related data into separate tables to reduce duplication and inconsistencies.

### ACID properties

- **Atomicity:** All steps of a transaction succeed together or none do.
- **Consistency:** Transactions preserve database rules.
- **Isolation:** Concurrent transactions do not improperly interfere with each other.
- **Durability:** Committed data survives crashes and restarts.

## 2. Creating Databases and Tables

```sql
CREATE DATABASE IF NOT EXISTS sprint2_db;
USE sprint2_db;

CREATE TABLE batches (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    started_on DATE NOT NULL
);

DESCRIBE batches;
```

- `CREATE DATABASE`: Creates a database.
- `USE`: Selects the database to work with.
- `CREATE TABLE`: Defines a table and its columns.
- `DESCRIBE`: Displays the table structure.
- `AUTO_INCREMENT`: Automatically generates numeric IDs.

### Common data types

| Data type | Purpose |
|---|---|
| INT / BIGINT | Whole numbers |
| DECIMAL(p,s) | Exact numbers; p is total digits and s is decimal places |
| FLOAT / DOUBLE | Approximate decimal numbers |
| VARCHAR(n) | Text with a specified maximum length |
| TEXT | Long text |
| DATE | Date only |
| DATETIME / TIMESTAMP | Date and time |
| BOOLEAN | True or false values |

Use DECIMAL instead of FLOAT for money or scores that require exact precision.

## 3. Constraints

Constraints enforce data rules directly in the database, even when data is written outside the application.

| Constraint | Purpose | Example |
|---|---|---|
| PRIMARY KEY | Uniquely identifies a row; cannot be NULL | `id INT PRIMARY KEY` |
| NOT NULL | Prevents NULL values | `name VARCHAR(100) NOT NULL` |
| UNIQUE | Prevents duplicate non-NULL values | `email VARCHAR(255) UNIQUE` |
| DEFAULT | Supplies a value when omitted | `score INT DEFAULT 0` |
| CHECK | Validates a condition | `CHECK (score BETWEEN 0 AND 100)` |
| FOREIGN KEY | Maintains relationships between tables | `FOREIGN KEY (batch_id) REFERENCES batches(id)` |

- **Surrogate key:** An artificial identifier, such as an auto-incremented ID.
- **Natural key:** An existing real-world identifier used as a key.
- The training programme prefers surrogate keys because they are simple and stable.

## 4. Foreign Keys and Referential Integrity

A foreign key links a child table to a parent table. Referential integrity prevents records from referencing nonexistent parent records.

```sql
FOREIGN KEY (batch_id) REFERENCES batches(id)
    ON DELETE RESTRICT
```

| Behaviour | Effect when the parent is deleted |
|---|---|
| CASCADE | Deletes related child records automatically |
| SET NULL | Clears the foreign key; the column must allow NULL |
| RESTRICT | Blocks deletion while related child records exist |

`ON UPDATE` similarly controls what happens when a referenced key changes.

## 5. ALTER, DROP, TRUNCATE and Indexes

| Command | Purpose |
|---|---|
| ALTER TABLE | Changes an existing table structure |
| ADD COLUMN | Adds a column |
| MODIFY COLUMN | Changes a column definition |
| DROP COLUMN | Removes a column and its stored values |
| ADD CONSTRAINT | Adds a database rule |
| DROP TABLE | Removes the table and its data |
| TRUNCATE TABLE | Removes all rows, keeps the structure and resets AUTO_INCREMENT |
| DELETE | Removes rows, optionally using WHERE; it is a DML command |
| CREATE INDEX | Speeds up searches and joins |

```sql
ALTER TABLE trainees ADD COLUMN joined DATETIME DEFAULT CURRENT_TIMESTAMP;
CREATE INDEX idx_trainees_batch_id ON trainees(batch_id);
```

Indexes improve lookup speed but require extra storage and maintenance during writes. Check existing indexes before adding one to a foreign key column.

## 6. Trainee Database Schema Design

Design tables, data types, keys, constraints and relationships before writing SQL.

| Table | Purpose |
|---|---|
| batches | Stores batch details |
| trainees | Stores trainee details, email, score and batch reference |
| submissions | Stores assignment submissions and scores |

Relationship: `batches (1) → (many) trainees (1) → (many) submissions`.

- `trainees.batch_id` references `batches.id` using RESTRICT to prevent accidental batch deletion.
- `submissions.trainee_id` references `trainees.id` using CASCADE to remove dependent submissions when a trainee is deleted.
- Trainee scores use INT with a 0–100 CHECK; submission scores use DECIMAL(5,2) with a non-negative CHECK.


