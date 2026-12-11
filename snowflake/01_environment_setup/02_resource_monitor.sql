-- =====================================================================
-- EMADW | Resource monitor
-- Hard stop at 50 credits, notify at 40. The whole project is designed
-- to cost a couple of credits per full rebuild.
-- =====================================================================
USE ROLE ACCOUNTADMIN;

CREATE OR REPLACE RESOURCE MONITOR EMADW_MONITOR
    WITH CREDIT_QUOTA = 50
    FREQUENCY = MONTHLY
    START_TIMESTAMP = IMMEDIATELY
    TRIGGERS
        ON 75 PERCENT DO NOTIFY
        ON 90 PERCENT DO NOTIFY
        ON 100 PERCENT DO SUSPEND;

ALTER WAREHOUSE EMADW_WH SET RESOURCE_MONITOR = EMADW_MONITOR;
ALTER WAREHOUSE EMADW_WH_BUILD SET RESOURCE_MONITOR = EMADW_MONITOR;

SHOW RESOURCE MONITORS;
