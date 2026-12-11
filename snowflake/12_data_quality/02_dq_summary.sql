-- =====================================================================
-- EMADW | Data quality scorecard
-- A single table the BI layer can chart: one row per check per run.
-- =====================================================================
USE DATABASE EDUCATION_DW_DEV;
USE SCHEMA AUDIT;

CREATE TABLE IF NOT EXISTS DQ_RESULTS (
    check_id      VARCHAR(16),
    check_name    VARCHAR(128),
    severity      VARCHAR(16),
    failures      NUMBER(12,0),
    status        VARCHAR(16),
    checked_at    TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

CREATE OR REPLACE PROCEDURE AUDIT.RUN_DQ_CHECKS()
RETURNS STRING
LANGUAGE SQL
AS
$$
DECLARE
    v_count NUMBER;
BEGIN
    DELETE FROM AUDIT.DQ_RESULTS WHERE checked_at < DATEADD('day', -7, CURRENT_TIMESTAMP());

    SELECT COUNT(*) INTO v_count FROM CORE.FACT_FEE_TRANSACTIONS WHERE amount_paid < 0;
    INSERT INTO AUDIT.DQ_RESULTS (check_id, check_name, severity, failures, status)
    VALUES ('DQ-03', 'negative_fee_amount', 'ERROR', :v_count,
            IFF(:v_count = 0, 'PASS', 'FAIL'));

    SELECT COUNT(*) INTO v_count FROM CORE.FACT_EXAM_RESULTS
     WHERE score_pct < 0 OR score_pct > 100;
    INSERT INTO AUDIT.DQ_RESULTS (check_id, check_name, severity, failures, status)
    VALUES ('DQ-04', 'invalid_exam_score', 'ERROR', :v_count,
            IFF(:v_count = 0, 'PASS', 'FAIL'));

    SELECT COUNT(*) INTO v_count FROM CORE.FACT_ATTENDANCE WHERE attendance_status IS NULL;
    INSERT INTO AUDIT.DQ_RESULTS (check_id, check_name, severity, failures, status)
    VALUES ('DQ-05', 'null_attendance_status', 'WARN', :v_count,
            IFF(:v_count = 0, 'PASS', 'WARN'));

    SELECT COUNT(*) INTO v_count
      FROM CORE.FACT_ENROLMENT e
      LEFT JOIN CORE.DIM_STUDENT d ON e.student_sk = d.student_sk
     WHERE d.student_sk IS NULL;
    INSERT INTO AUDIT.DQ_RESULTS (check_id, check_name, severity, failures, status)
    VALUES ('DQ-02', 'orphan_enrolment', 'ERROR', :v_count,
            IFF(:v_count = 0, 'PASS', 'FAIL'));

    RETURN 'DQ run complete';
END;
$$;
