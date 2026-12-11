-- =====================================================================
-- EMADW | STAGING layer
-- The staging views are implemented as dbt models (dbt/models/staging/),
-- which is the production path: dbt handles dependency ordering, testing
-- and documentation. This file shows the equivalent hand-written SQL for
-- the two most important views, and explains the layering contract.
--
-- Contract for every staging view:
--   * one row per business key (dedupe by latest _loaded_at)
--   * types already correct — RAW is typed by the loader DDL
--   * derived flags only where they are trivially obvious
--   * no joins, no business rules, no aggregation
-- =====================================================================
USE DATABASE EDUCATION_DW_DEV;
USE SCHEMA STAGING;

CREATE OR REPLACE VIEW STAGING.VW_STG_STUDENTS AS
WITH source AS (
    SELECT * FROM RAW.STUDENTS
),
deduplicated AS (
    SELECT * FROM source
    QUALIFY ROW_NUMBER() OVER (PARTITION BY student_id ORDER BY _loaded_at DESC) = 1
)
SELECT
    student_id, institution_id, campus_id, program_id,
    first_name, last_name,
    first_name || ' ' || last_name AS full_name,
    gender, date_of_birth, email, phone, state, admission_year,
    student_status, category, institution_type,
    student_status = 'ACTIVE' AS is_active,
    _load_batch_id, _loaded_at
FROM deduplicated;

CREATE OR REPLACE VIEW STAGING.VW_STG_EXAM_RESULTS AS
WITH source AS (
    SELECT * FROM RAW.EXAM_RESULTS
),
deduplicated AS (
    SELECT * FROM source
    QUALIFY ROW_NUMBER() OVER (PARTITION BY exam_result_id ORDER BY _loaded_at DESC) = 1
)
SELECT
    exam_result_id, enrolment_id, student_id, course_id, term_id, exam_type,
    marks_obtained, max_marks, grade, grade_points, result_status, exam_date,
    ROUND(marks_obtained / NULLIF(max_marks, 0) * 100, 2) AS score_pct,
    result_status = 'PASS' AS is_pass,
    _load_batch_id, _loaded_at
FROM deduplicated;
