-- S2-T26 separate MySQL practice database
-- Run this script in MySQL Workbench.
-- Do not use or modify the main condition_monitoring database.

CREATE DATABASE IF NOT EXISTS s2_t26_library_practice;
USE s2_t26_library_practice;

-- The Author, Book, and Member tables are created by SQLAlchemy
-- when you run: python seed.py
-- Verify after running seed.py:
SHOW TABLES;
-- SELECT * FROM author;
-- SELECT * FROM book;
-- SELECT * FROM member;
