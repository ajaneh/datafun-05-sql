BEGIN TRANSACTION;
--
--
-- ============================================================
-- STEP 1: DROP TABLES (CHILD FIRST, THEN PARENT)
-- ============================================================
-- IMPORTANT:
-- When removing tables in a 1:M relationship, drop the dependent/child table first.
-- In Civic Event, attendance depends on civic_event. Therefore, drop the attendance table before the civic_event table.
--
-- Drop the dependent/child table (M) first.
DROP TABLE IF EXISTS attendance;

-- Drop the independent/parent table (1) second.
DROP TABLE IF EXISTS civic_event;
--
--
-- ============================================================
-- FINISH EXECUTION: ATOMIC CLEAN (ALL OR NOTHING)
-- ============================================================
-- If we reach this point, all operations succeeded.
-- Therefore, commit the transaction to make the changes permanent.
COMMIT;
