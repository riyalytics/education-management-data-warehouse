-- =====================================================================
-- EMADW | Streams and Tasks
-- Demonstrates change data capture on RAW plus a scheduled refresh.
-- Note: Tasks require the warehouse to be running at fire time, which is
-- why the schedule is aligned with the nightly load window.
-- =====================================================================
USE DATABASE EDUCATION_DW_DEV;
USE SCHEMA RAW;

CREATE STREAM IF NOT EXISTS STR_STUDENTS
    ON TABLE RAW.STUDENTS
    APPEND_ONLY = FALSE
    COMMENT = 'CDC stream on the student extract';

CREATE STREAM IF NOT EXISTS STR_FEE_TRANSACTIONS
    ON TABLE RAW.FEE_TRANSACTIONS
    APPEND_ONLY = TRUE
    COMMENT = 'Append-only CDC on fee transactions';

CREATE STREAM IF NOT EXISTS STR_APPLICATIONS
    ON TABLE RAW.APPLICATIONS
    APPEND_ONLY = FALSE;

-- Nightly task: rebuild the analytics KPIs after the extract lands.
CREATE TASK IF NOT EXISTS AUDIT.TASK_NIGHTLY_KPI_REFRESH
    WAREHOUSE = EMADW_WH
    SCHEDULE = 'USING CRON 30 2 * * * Asia/Kolkata'
    COMMENT = 'Rebuild analytics marts after the nightly extract'
AS
    CALL AUDIT.RUN_DQ_CHECKS();

-- Dependency task: only run once the DQ gate has passed.
CREATE TASK IF NOT EXISTS AUDIT.TASK_DQ_GATE
    WAREHOUSE = EMADW_WH
    AFTER AUDIT.TASK_NIGHTLY_KPI_REFRESH
AS
    INSERT INTO AUDIT.DQ_RESULTS (check_id, check_name, severity, failures, status)
    SELECT 'DQ-99', 'post_refresh_gate', 'INFO', COUNT(*),
           IFF(COUNT(*) = 0, 'PASS', 'FAIL')
    FROM AUDIT.DQ_RESULTS
    WHERE checked_at > DATEADD('hour', -1, CURRENT_TIMESTAMP())
      AND status = 'FAIL';

-- Tasks are created suspended. Resume them when the schedule is agreed.
-- ALTER TASK AUDIT.TASK_NIGHTLY_KPI_REFRESH RESUME;
-- ALTER TASK AUDIT.TASK_DQ_GATE RESUME;

SHOW TASKS IN SCHEMA AUDIT;
