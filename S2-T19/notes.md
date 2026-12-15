# S2-T19 – SQL JOINs

## Core Concepts

1. SQL JOINs combine related records from multiple database tables.
2. INNER JOIN retrieves records that have matching values in both tables.
3. LEFT JOIN retrieves all records from the left table, including unmatched records.
4. A self-join compares records within the same table using different aliases.
5. Multiple JOINs help generate reports using information from several related tables.

## Key SQL Components

- INNER JOIN
- LEFT JOIN
- RIGHT JOIN
- SELF JOIN
- ON
- Table aliases

## Application in MFG-CP-05

JOINs can combine asset, sensor, reading and alert information to generate meaningful condition monitoring reports.

## Practical Example

Join the assets and sensors tables using asset_id to retrieve sensor details along with their corresponding asset names.
