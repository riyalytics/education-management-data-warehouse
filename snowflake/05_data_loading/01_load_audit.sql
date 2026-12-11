-- =====================================================================
-- EMADW | Load audit ledger
-- Every COPY INTO records a batch row here: what loaded, how many rows,
-- and whether it succeeded. This is the backbone of lineage reporting.
-- =====================================================================
USE DATABASE EDUCATION_DW_DEV;
USE SCHEMA AUDIT;

CREATE TABLE IF NOT EXISTS LOAD_HISTORY (
    batch_id        VARCHAR(64)     NOT NULL,
    dataset         VARCHAR(64)     NOT NULL,
    target_table    VARCHAR(64)     NOT NULL,
    source_file     VARCHAR(512),
    rows_loaded     NUMBER(12,0),
    rows_rejected   NUMBER(12,0) DEFAULT 0,
    status          VARCHAR(16),
    error_message   VARCHAR(4000),
    started_at      TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
    completed_at    TIMESTAMP_NTZ
);

CREATE SEQUENCE IF NOT EXISTS AUDIT.BATCH_SEQ START = 1 INCREMENT = 1;
