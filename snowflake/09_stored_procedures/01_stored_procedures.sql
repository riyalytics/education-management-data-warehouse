-- =====================================================================
-- EMADW | Stored procedures
-- =====================================================================
USE DATABASE EDUCATION_DW_DEV;

-- Refresh the RAW layer audit columns after a bulk load.
CREATE OR REPLACE PROCEDURE AUDIT.STAMP_LOAD_BATCH(p_batch_id STRING, p_table STRING)
RETURNS STRING
LANGUAGE SQL
AS
$$
DECLARE
    v_rows NUMBER;
BEGIN
    EXECUTE IMMEDIATE
        'UPDATE RAW.' || :p_table ||
        ' SET _load_batch_id = ''' || :p_batch_id || ''',' ||
        '     _loaded_at = CURRENT_TIMESTAMP()' ||
        ' WHERE _load_batch_id IS NULL';

    EXECUTE IMMEDIATE 'SELECT COUNT(*) FROM RAW.' || :p_table INTO :v_rows;

    INSERT INTO AUDIT.LOAD_HISTORY
        (batch_id, dataset, target_table, rows_loaded, status, completed_at)
    VALUES (:p_batch_id, LOWER(:p_table), 'RAW.' || :p_table, :v_rows,
            'SUCCESS', CURRENT_TIMESTAMP());

    RETURN :p_table || ' stamped with batch ' || :p_batch_id;
END;
$$;

-- Prune old load history to keep the audit schema small.
CREATE OR REPLACE PROCEDURE AUDIT.PRUNE_LOAD_HISTORY(p_days NUMBER)
RETURNS STRING
LANGUAGE SQL
AS
$$
DECLARE
    v_deleted NUMBER;
BEGIN
    DELETE FROM AUDIT.LOAD_HISTORY
     WHERE completed_at < DATEADD('day', -:p_days, CURRENT_TIMESTAMP());
    v_deleted := SQLROWCOUNT;
    RETURN 'Pruned ' || :v_deleted || ' audit rows older than ' || :p_days || ' days';
END;
$$;
