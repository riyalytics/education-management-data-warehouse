-- =====================================================================
-- EMADW | COPY INTO RAW
-- The Python loader issues these statements after PUT-ing each CSV to the
-- matching internal stage. ON_ERROR=ABORT_STATEMENT means a malformed
-- file fails the load instead of silently losing rows.
-- =====================================================================
USE DATABASE EDUCATION_DW_DEV;
USE SCHEMA RAW;

-- Pattern (repeated per dataset by python/ingestion/loader.py):
--
--   PUT file:///<abs>/institutions.csv @RAW.STG_INSTITUTION/<batch_id>
--       AUTO_COMPRESS=TRUE OVERWRITE=TRUE PARALLEL=4;
--
--   COPY INTO RAW.INSTITUTIONS (institution_id, institution_name, ...)
--   FROM (SELECT $1, $2, ... FROM @RAW.STG_INSTITUTION/<batch_id>)
--   FILE_FORMAT = (FORMAT_NAME = RAW.FF_CSV_STANDARD)
--   ON_ERROR = 'ABORT_STATEMENT'
--   PURGE = TRUE;
--
-- Then the audit columns are stamped:
--
--   UPDATE RAW.INSTITUTIONS
--      SET _load_batch_id = :batch_id,
--          _source_file   = :source_file,
--          _loaded_at     = CURRENT_TIMESTAMP()
--    WHERE _load_batch_id IS NULL;
--
-- Idempotency: the loader truncates the target before each load, so
-- re-running a batch reproduces exactly the same final state.

-- Validate a load without consuming the file:
-- COPY INTO RAW.INSTITUTIONS FROM @RAW.STG_INSTITUTION
--   FILE_FORMAT = (FORMAT_NAME = FF_CSV_STANDARD)
--   VALIDATION_MODE = 'RETURN_ERRORS';

SELECT 'See python/ingestion/loader.py for the executable implementation' AS note;
