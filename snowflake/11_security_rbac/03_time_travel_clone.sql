-- =====================================================================
-- EMADW | Time Travel and zero-copy cloning
-- Demonstrates instant, zero-storage-cost environment promotion.
-- =====================================================================
USE ROLE EMADW_ADMIN;
USE DATABASE EDUCATION_DW_DEV;

-- Point-in-time query (default retention is 1 day on Standard)
SELECT COUNT(*) AS rows_now FROM CORE.DIM_STUDENT;
SELECT COUNT(*) AS rows_one_hour_ago
FROM CORE.DIM_STUDENT AT (OFFSET => -3600);

-- Zero-copy clone for a release candidate
CREATE DATABASE IF NOT EXISTS EDUCATION_DW_DEV_CLONE
    CLONE EDUCATION_DW_DEV;

-- Undo an accidental truncate
-- TRUNCATE TABLE STAGING.STG_STUDENTS;          -- simulate incident
-- CREATE OR REPLACE TABLE STAGING.STG_STUDENTS
--     CLONE STAGING.STG_STUDENTS AT (OFFSET => -300);

-- Drop the clone when finished (it shares micro-partitions, so this is cheap)
-- DROP DATABASE EDUCATION_DW_DEV_CLONE;
