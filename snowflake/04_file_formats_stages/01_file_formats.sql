-- =====================================================================
-- EMADW | Named file formats
-- =====================================================================
USE DATABASE EDUCATION_DW_DEV;
USE SCHEMA RAW;

CREATE FILE FORMAT IF NOT EXISTS FF_CSV_STANDARD
    TYPE = CSV
    FIELD_DELIMITER = ','
    SKIP_HEADER = 1
    EMPTY_FIELD_AS_NULL = TRUE
    NULL_IF = ('', 'NULL', 'None', 'NaN')
    FIELD_OPTIONALLY_ENCLOSED_BY = '"'
    TRIM_SPACE = TRUE
    ENCODING = 'UTF8'
    COMMENT = 'Standard format for all EMADW CSV extracts';

CREATE FILE FORMAT IF NOT EXISTS FF_CSV_STRICT
    TYPE = CSV
    FIELD_DELIMITER = ','
    SKIP_HEADER = 1
    EMPTY_FIELD_AS_NULL = FALSE
    FIELD_OPTIONALLY_ENCLOSED_BY = '"'
    TRIM_SPACE = TRUE
    ENCODING = 'UTF8'
    COMMENT = 'Fails loudly on empty fields — used by DQ probes';

SHOW FILE FORMATS IN SCHEMA RAW;
