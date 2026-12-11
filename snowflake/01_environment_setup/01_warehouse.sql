-- =====================================================================
-- EMADW | Virtual warehouse
-- Cost control: XSMALL by default, 60s auto-suspend, auto-resume on.
-- A larger warehouse is created for heavy rebuilds and should be dropped
-- or suspended when not in use.
-- =====================================================================
USE ROLE ACCOUNTADMIN;

CREATE WAREHOUSE IF NOT EXISTS EMADW_WH
    WAREHOUSE_SIZE = 'XSMALL'
    AUTO_SUSPEND = 60
    AUTO_RESUME = TRUE
    INITIALLY_SUSPENDED = TRUE
    COMMENT = 'Primary EMADW transformation warehouse';

CREATE WAREHOUSE IF NOT EXISTS EMADW_WH_BUILD
    WAREHOUSE_SIZE = 'MEDIUM'
    AUTO_SUSPEND = 60
    AUTO_RESUME = TRUE
    INITIALLY_SUSPENDED = TRUE
    COMMENT = 'Used only for full rebuilds of the warehouse';

-- Confirm cost posture
SHOW WAREHOUSES LIKE 'EMADW%';
