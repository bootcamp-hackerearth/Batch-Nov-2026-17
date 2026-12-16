# S2-T19 – SQL JOINS – Foundation Notes

## 1. What is a SQL JOIN?

A JOIN is used to combine data from two or more tables based on a related column between them.

**Example:** We have an `asset` table and a `sensor` table. Both tables contain `asset_id`. We can use JOIN to display asset names along with their sensor details.

## 2. Why do we use JOINs?

- To retrieve related information from multiple tables.
- To avoid storing the same information repeatedly.
- To connect tables using primary keys and foreign keys.
- To generate meaningful reports from related data.

## 3. Types of SQL JOINs

### A. INNER JOIN

**Definition:** Returns only the matching records from both tables.

**Example:**
```sql
SELECT asset.name, sensor.sensor_id
FROM asset
INNER JOIN sensor
ON asset.asset_id = sensor.asset_id;
```

**Remember:** Only matching records.

### B. LEFT JOIN

**Definition:** Returns all records from the left table and matching records from the right table. If there is no match, the right-side values are NULL.

**Example:**
```sql
SELECT asset.name, sensor.sensor_id
FROM asset
LEFT JOIN sensor
ON asset.asset_id = sensor.asset_id;
```

**Remember:** All left-table records.

### C. RIGHT JOIN

**Definition:** Returns all records from the right table and matching records from the left table. If there is no match, the left-side values are NULL.

**Example:**
```sql
SELECT asset.name, sensor.sensor_id
FROM asset
RIGHT JOIN sensor
ON asset.asset_id = sensor.asset_id;
```

**Remember:** All right-table records.

### D. SELF JOIN

**Definition:** A table is joined with itself to compare records within the same table.

**Example:**
```sql
SELECT A.asset_id, B.asset_id
FROM asset A
JOIN asset B
ON A.criticality = B.criticality
AND A.asset_id < B.asset_id;
```

**Remember:** Same table joined with itself.

## 4. Difference Between JOIN Types

| JOIN Type | What it returns |
|---|---|
| INNER JOIN | Only matching records |
| LEFT JOIN | All left records and matching right records |
| RIGHT JOIN | All right records and matching left records |
| SELF JOIN | Compares records within the same table |

## 5. Primary Key and Foreign Key in JOINs

- **Primary Key:** Uniquely identifies each record in a table.
- **Foreign Key:** Connects one table to another by referring to its primary key.

Example:
- `asset.asset_id` – Primary Key.
- `sensor.asset_id` – Foreign Key.

These columns help us connect the asset and sensor tables.

## 6. Where JOINs Are Used in MFG-CP-05

In the Predictive Maintenance and Condition Monitoring project, JOINs help retrieve related information.

Examples:

1. **Asset and Sensor:** Display which sensors belong to each machine.
2. **Sensor and Reading:** Retrieve sensor readings with sensor details.
3. **Asset and Alert:** Display alerts related to each machine.
4. **Alert and Work Order:** Display maintenance work orders associated with alerts.

Example query:

```sql
SELECT a.asset_id, a.name, al.alert_id, al.status
FROM asset a
INNER JOIN alert al
ON a.asset_id = al.asset_id;
```

This query displays asset information along with its matching alerts.

## 7. Key Takeaways

- JOIN combines data from multiple tables.
- INNER JOIN returns matching records.
- LEFT JOIN keeps all records from the left table.
- RIGHT JOIN keeps all records from the right table.
- SELF JOIN joins a table with itself.
- JOINs are commonly used in reports and real-world applications.

**Conclusion:** SQL JOINs help us retrieve related information from different tables efficiently. They are important for working with relational databases and the MFG-CP-05 project.