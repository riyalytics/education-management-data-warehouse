-- =====================================================================
-- EMADW | User-defined functions
-- =====================================================================

-- Convert a 0-100 score to an Indian-style grade band.
CREATE OR REPLACE FUNCTION CORE.SCORE_TO_GRADE(score NUMBER)
RETURNS STRING
LANGUAGE SQL
AS
$$
    CASE
        WHEN score IS NULL THEN 'NA'
        WHEN score >= 90 THEN 'O'
        WHEN score >= 80 THEN 'A+'
        WHEN score >= 70 THEN 'A'
        WHEN score >= 60 THEN 'B+'
        WHEN score >= 50 THEN 'B'
        WHEN score >= 40 THEN 'C'
        ELSE 'F'
    END
$$;

-- Convert a grade band to grade points (10-point CGPA scale).
CREATE OR REPLACE FUNCTION CORE.GRADE_TO_POINTS(grade STRING)
RETURNS NUMBER(4,2)
LANGUAGE SQL
AS
$$
    CASE grade
        WHEN 'O'  THEN 10.00
        WHEN 'A+' THEN 9.00
        WHEN 'A'  THEN 8.00
        WHEN 'B+' THEN 7.00
        WHEN 'B'  THEN 6.00
        WHEN 'C'  THEN 5.00
        WHEN 'F'  THEN 0.00
        ELSE NULL
    END
$$;

-- Attendance band used by the student-services early-warning list.
CREATE OR REPLACE FUNCTION ANALYTICS.ATTENDANCE_BAND(pct NUMBER)
RETURNS STRING
LANGUAGE SQL
AS
$$
    CASE
        WHEN pct IS NULL THEN 'UNKNOWN'
        WHEN pct >= 90 THEN 'EXCELLENT'
        WHEN pct >= 75 THEN 'SATISFACTORY'
        WHEN pct >= 60 THEN 'AT_RISK'
        ELSE 'CRITICAL'
    END
$$;
