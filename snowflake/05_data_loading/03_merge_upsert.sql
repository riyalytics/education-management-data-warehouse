-- =====================================================================
-- EMADW | MERGE (upsert) pattern
-- Used for reference dimensions that must be refreshed in place rather
-- than truncated — institution and campus master data in particular.
-- =====================================================================
USE DATABASE EDUCATION_DW_DEV;

CREATE TABLE IF NOT EXISTS STAGING.INSTITUTIONS_DELTA LIKE RAW.INSTITUTIONS;

MERGE INTO STAGING.INSTITUTIONS_TARGET t
USING (
    SELECT institution_id, institution_name, institution_type, state, city,
           established_year, affiliation, is_active
    FROM RAW.INSTITUTIONS
    QUALIFY ROW_NUMBER() OVER (PARTITION BY institution_id
                               ORDER BY _loaded_at DESC) = 1
) s
ON t.institution_id = s.institution_id
WHEN MATCHED AND (
        t.institution_name <> s.institution_name
        OR t.is_active <> s.is_active
     ) THEN UPDATE SET
        t.institution_name = s.institution_name,
        t.is_active        = s.is_active,
        t.updated_at       = CURRENT_TIMESTAMP()
WHEN NOT MATCHED THEN INSERT (
        institution_id, institution_name, institution_type, state, city,
        established_year, affiliation, is_active, updated_at
     ) VALUES (
        s.institution_id, s.institution_name, s.institution_type, s.state,
        s.city, s.established_year, s.affiliation, s.is_active,
        CURRENT_TIMESTAMP()
     );
