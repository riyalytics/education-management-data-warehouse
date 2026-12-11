-- =====================================================================
-- EMADW | CORE layer (star schema)
-- Implemented as dbt models in dbt/models/marts/ so that surrogate keys,
-- SCD2 snapshots and referential tests are version-controlled together.
-- This file documents the key design decisions and shows the pattern.
--
-- Surrogate keys: MD5 of the natural key, deterministic and join-safe.
-- SCD2: handled by dbt snapshot (CORE.STUDENT_SNAPSHOT) -> CORE.DIM_STUDENT.
-- Role-playing dates: every fact carries one or more date_sk columns that
--   point at the single CORE.DIM_DATE row per calendar day.
-- Grain: stated explicitly in the header of each fact model.
-- =====================================================================
USE DATABASE EDUCATION_DW_DEV;
USE SCHEMA CORE;

-- Example: institution dimension, Type 1
CREATE OR REPLACE VIEW CORE.VW_DIM_INSTITUTION AS
SELECT
    MD5(institution_id) AS institution_sk,
    institution_id,
    institution_name,
    institution_type,
    state,
    city,
    established_year,
    affiliation,
    is_active
FROM STAGING.STG_INSTITUTIONS;

-- Referential integrity probe used by the nightly DQ job
CREATE OR REPLACE VIEW CORE.VW_ORPHAN_STUDENTS AS
SELECT f.student_id
FROM CORE.FACT_ENROLMENT f
LEFT JOIN CORE.DIM_STUDENT d ON f.student_sk = d.student_sk
WHERE d.student_sk IS NULL;
