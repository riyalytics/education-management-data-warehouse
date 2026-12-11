-- =====================================================================
-- EMADW | Data quality checks
-- Every check returns the offending rows. A check that returns zero rows
-- passes. These mirror the dbt tests but are runnable without dbt, which
-- makes them usable from a scheduled task or an incident runbook.
-- =====================================================================
USE DATABASE EDUCATION_DW_DEV;

-- DQ-01 Duplicate students (same email, different student_id)
SELECT 'DQ-01 duplicate_student_email' AS check_name, student_id, email
FROM STAGING.STG_STUDENTS
WHERE email IN (
    SELECT email FROM STAGING.STG_STUDENTS
    GROUP BY email HAVING COUNT(DISTINCT student_id) > 1
)
LIMIT 50;

-- DQ-02 Enrolments referencing an unknown student
SELECT 'DQ-02 orphan_enrolment' AS check_name, e.enrolment_id, e.student_id
FROM CORE.FACT_ENROLMENT e
LEFT JOIN CORE.DIM_STUDENT d ON e.student_sk = d.student_sk
WHERE d.student_sk IS NULL
LIMIT 50;

-- DQ-03 Negative fee amounts
SELECT 'DQ-03 negative_fee_amount' AS check_name, fee_transaction_id, amount_paid
FROM CORE.FACT_FEE_TRANSACTIONS
WHERE amount_paid < 0
LIMIT 50;

-- DQ-04 Exam scores outside 0-100
SELECT 'DQ-04 invalid_exam_score' AS check_name, exam_result_id, score_pct
FROM CORE.FACT_EXAM_RESULTS
WHERE score_pct < 0 OR score_pct > 100
LIMIT 50;

-- DQ-05 Attendance with a null status (badge reader outage)
SELECT 'DQ-05 null_attendance_status' AS check_name, attendance_id, attendance_status
FROM CORE.FACT_ATTENDANCE
WHERE attendance_status IS NULL
LIMIT 50;

-- DQ-06 Enrolment date before the term started (late-arriving extract)
SELECT 'DQ-06 enrolment_before_term' AS check_name, e.enrolment_id, e.enrolled_date_sk
FROM CORE.FACT_ENROLMENT e
JOIN STAGING.STG_TERMS t ON e.term_id = t.term_id
WHERE e.enrolled_date_sk < TO_NUMBER(TO_CHAR(t.start_date, 'YYYYMMDD'), 10, 0)
LIMIT 50;

-- DQ-07 Duplicate receipts
SELECT 'DQ-07 duplicate_receipt' AS check_name, receipt_number, COUNT(*) AS occurrences
FROM STAGING.STG_FEE_TRANSACTIONS
GROUP BY receipt_number
HAVING COUNT(*) > 1
LIMIT 50;

-- DQ-08 Impossible date sequences (drop before enrolment)
SELECT 'DQ-08 invalid_date_sequence' AS check_name, enrolment_id
FROM STAGING.STG_COURSE_REGISTRATIONS
WHERE enrolled_date > CURRENT_DATE()
LIMIT 50;
