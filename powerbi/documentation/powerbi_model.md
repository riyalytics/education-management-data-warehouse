# Power BI Data Model and Connection Guide

## Connection

Power BI Desktop connects in **Import** mode (the marts are small enough to
import; refresh nightly) or **DirectQuery** against `REPORTING` views.

```
Server:    <account>.snowflakecomputing.com
Warehouse: EMADW_WH
Database:  EDUCATION_DW_DEV
Schema:    REPORTING  (views)  or  CORE  (star schema)
Role:      EMADW_ANALYST
Auth:      Microsoft Entra ID / username + password / key pair
```

Use `EMADW_ANALYST` — it can read `CORE`, `ANALYTICS` and `REPORTING` but
cannot modify anything, and the masking policies apply to its PII visibility.

## Import options

| Mode | Use when | Tables |
|---|---|---|
| Star schema | Full self-service model | `CORE.DIM_*`, `CORE.FACT_*` |
| Wide views | Fast single-dashboard build | `REPORTING.RPT_*` |

Never mix: a model built on star schema should not also import the wide
views, or relationships will become ambiguous.

## Relationships

All relationships are **one-to-many**, dimension (1) → fact (many),
single-direction filtering.

| From | To | Cardinality |
|---|---|---|
| `DIM_DATE[date_sk]` | every fact `*_date_sk` | 1:* |
| `DIM_STUDENT[student_sk]` | `FACT_ENROLMENT[student_sk]` etc. | 1:* |
| `DIM_INSTITUTION[institution_sk]` | facts carrying `institution_sk` | 1:* |
| `DIM_COURSE[course_sk]` | `FACT_ENROLMENT`, `FACT_EXAM_RESULTS` | 1:* |

### Role-playing dates

`DIM_DATE` is used many times. Create inactive relationships for the
secondary date roles and activate per-measure with `USERELATIONSHIP`:

```dax
Admissions on Applied Date =
CALCULATE (
    SUM ( FACT_ADMISSIONS[application_count] ),
    USERELATIONSHIP ( FACT_ADMISSIONS[applied_date_sk], DIM_DATE[date_sk] )
)
```

## Model hygiene rules

1. Mark `DIM_DATE` as the date table; Power BI's time intelligence depends on it.
2. Hide every `*_sk` column from report view — they are join keys only.
3. Hide `DIM_STUDENT` versions other than current unless a report explicitly
   needs history; filter `is_current = TRUE` at the table level.
4. Keep measures in a dedicated `_Measures` table so the field list stays clean.
5. Never join facts to facts. If two facts disagree, add an intermediate
   aggregate (as `FACT_STUDENT_PERFORMANCE` does).

## Refresh

| Item | Cadence | Notes |
|---|---|---|
| `dbt build` | nightly 02:00 IST | Triggered by the Snowflake task |
| Power BI dataset | nightly 03:00 IST | After the dbt build completes |
| DQ scorecard | nightly | Surfaces on a hidden admin page |
