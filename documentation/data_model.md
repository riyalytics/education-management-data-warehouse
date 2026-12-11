# Data Model — EMADW

## 1. Star schema

Eleven facts share eight conformed dimensions; five specialist dimensions
serve single facts. Every relationship is one-to-many from dimension to fact.

```
                    ┌──────────────────┐
                    │   DIM_DATE       │  (role-played 12×)
                    └────────┬─────────┘
                             │
┌──────────────┐    ┌────────┴─────────┐    ┌──────────────┐
│ DIM_INSTITUTION ├──┤  FACT_ENROLMENT  ├──┤  DIM_COURSE  │
└──────────────┘    └────────┬─────────┘    └──────────────┘
                             │
                    ┌────────┴─────────┐
                    │   DIM_STUDENT    │  SCD Type 2
                    └────────┬─────────┘
                             │
     ┌───────────┬───────────┼───────────┬────────────┐
     │           │           │           │            │
FACT_       FACT_        FACT_       FACT_        FACT_
ATTENDANCE  EXAM_RESULTS FEE_TXN     LMS_ACTIVITY PLACEMENTS
```

## 2. Bus matrix

| Fact | Date | Institution | Student | Program | Course | Faculty | Class | Term | Fee type | Payment | Book | Supplier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FACT_ADMISSIONS | ✓ | ✓ | | ✓ | | | | | | | | |
| FACT_ENROLMENT | ✓ | | ✓ | | ✓ | | ✓ | ✓ | | | | |
| FACT_ATTENDANCE | ✓ | | ✓ | | | | ✓ | ✓ | | | | |
| FACT_EXAM_RESULTS | ✓ | | ✓ | | ✓ | | | ✓ | | | | |
| FACT_STUDENT_PERFORMANCE | | | ✓ | | | | | ✓ | | | | |
| FACT_FEE_TRANSACTIONS | ✓ | ✓ | ✓ | | | | | | ✓ | ✓ | | |
| FACT_LMS_ACTIVITY | ✓ | | ✓ | | ✓ | | | ✓ | | | | |
| FACT_LIBRARY_TRANSACTIONS | ✓ | | ✓ | | | | | | | | ✓ | |
| FACT_FACULTY_ATTENDANCE | ✓ | | | | | ✓ | | | | | | |
| FACT_INVENTORY_MOVEMENTS | ✓ | | | | | | | | | | | ✓ |
| FACT_PLACEMENTS | ✓ | | ✓ | ✓ | | | | | | | | |
| FACT_HOSTEL_OCCUPANCY | | ✓ | ✓ | | | | | | | | | |
| FACT_TRANSPORT_USAGE | | ✓ | ✓ | | | | | | | | | |

## 3. Grain statements

| Fact | Grain | Why this grain |
|---|---|---|
| FACT_ADMISSIONS | One row per application | Conversions are counted per application, not per applicant |
| FACT_ENROLMENT | One row per course registration | Enables both student-level and course-level roll-ups without double counting |
| FACT_ATTENDANCE | One row per attendance event | Highest fidelity; aggregates to session / term / student |
| FACT_EXAM_RESULTS | One row per exam result | A student can sit the same course exam more than once |
| FACT_STUDENT_PERFORMANCE | One row per student per term | Pre-aggregated to avoid fanning three facts together |
| FACT_FEE_TRANSACTIONS | One row per transaction | Required for ledger reconciliation |
| FACT_PLACEMENTS | One row per placement application | One student applies to several companies |

## 4. Slowly changing dimensions

`DIM_STUDENT` is Type 2, tracking `program_id`, `student_status`, `category`
and `campus_id`. History is captured by dbt snapshot
(`CORE.STUDENT_SNAPSHOT`) using the `check` strategy.

Facts resolve the student dimension **as of the event date**:

```sql
join dim_student d
  on e.student_id = d.student_id
 and to_timestamp(e.enrolled_date) >= d.valid_from
 and (d.valid_to is null or to_timestamp(e.enrolled_date) < d.valid_to)
```

so a programme change mid-degree does not rewrite history. Facts that have
no meaningful as-of date (LMS, library) join the current version instead.

Every other dimension is Type 1 — corrections overwrite in place, which is
correct for slowly-changing reference data such as a course title.
