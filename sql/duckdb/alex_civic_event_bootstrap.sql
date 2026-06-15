BEGIN TRANSACTION;
--
--
-- ============================================================
-- STEP 1: CREATE TABLES (PARENT FIRST, THEN CHILD)
-- ============================================================
-- The independent table must be created first.
-- In Civic Event, Civic Events exist independently of attendance.
-- Therefore, create the civic_event table before the attendance table.
--
-- Create the `civic_event` table using DuckDB SQL syntax and data types.
-- In our table, all the fields are required (NOT NULL).
-- This means that every record must have a value for these fields.
-- The primary key is civic_event_id, which uniquely identifies each civic_event.
CREATE TABLE IF NOT EXISTS civic_event (
  -- Every table must have a primary key that uniquely identifies each record.
  civic_event_id TEXT PRIMARY KEY,
  event_name TEXT NOT NULL,
  event_location TEXT NOT NULL,
  organizer TEXT NOT NULL
);
-- Create the `attendance` table using DuckDB SQL syntax and data types.
CREATE TABLE IF NOT EXISTS attendance (
  -- Every table must have a primary key that uniquely identifies each record.
  attendance_id TEXT PRIMARY KEY,
  -- Foreign key that references the primary key in the civic_event table. It cannot be NULL.
  civic_event_id TEXT NOT NULL,
  -- All remaining fields are also required (NOT NULL).
  attendee_type TEXT NOT NULL,
  checked_in INTEGER NOT NULL,
  contribution DOUBLE NOT NULL,
  attend_date TEXT NOT NULL
);
--
--
-- ============================================================
-- STEP 2: LOAD DATA (PARENT FIRST, THEN CHILD)
-- ============================================================
-- DUCKDB SPECIFIC:
-- DuckDB allows us to load data from CSV files using the DuckDB COPY command.
--
-- The independent table must be loaded first.
-- In Civic Event, Civic Events exist independently of attendance.
-- Therefore, load the civic_event table before the attendance table.
--
-- SQLITE ALTERNATIVE:
-- If we used SQLite, we would load data using Python and pandas.
-- Load the parent (independent) table first.
COPY civic_event
FROM 'data/raw/civic_event_alex/alex_civic_event.csv'
(HEADER, DELIMITER ',', QUOTE '"', ESCAPE '"');

-- Load the child (dependent) table second.
COPY attendance
FROM 'data/raw/civic_event_alex/alex_attendance.csv'
(HEADER 1, DELIMITER ',', QUOTE '"', ESCAPE '"');

--
--
-- ============================================================
-- FINISH EXECUTION: ATOMIC BOOTSTRAP (ALL OR NOTHING)
-- ============================================================
-- If we reach this point, all operations succeeded.
-- Therefore, commit the transaction to make the changes permanent.
COMMIT;
--
--
-- ============================================================
-- REFERENCE: DUCKDB COPY CSV OPTIONS
-- ============================================================
-- CUSTOM: WHEN USING DUCKDB COPY COMMAND, the last line tells how to read the CSV file.
--
-- HEADER 1:
-- The first row in the CSV file contains column headers (not data).
-- Use HEADER 0 if no header row.
--
-- DELIMITER ',':
-- Columns are separated by commas.
--
-- QUOTE '"':
-- Text fields are enclosed in double quotes.
--
-- ESCAPE '"':
-- Double quotes within text fields are escaped by doubling them.
