# Dashboard 1 — Institutional Management

![mockup](../screenshots/dashboard_1_institutional.png)

**Purpose:** one page leadership can open to answer "how big is the network
and where is it growing?"

## KPI cards

| KPI | DAX measure | Source |
|---|---|---|
| Total institutions | `Total Institutions` | `DIM_INSTITUTION` |
| Total campuses | `Total Campuses` | `DIM_CAMPUS` |
| Total students | `Total Students` | `DIM_STUDENT` (current versions) |
| Total faculty | `Total Faculty` | `DIM_FACULTY` (active) |
| Student : faculty | `DIVIDE([Total Students],[Total Faculty])` | derived |
| Applications | `Total Applications` | `FACT_ADMISSIONS` |

## Visuals

| Visual | Type | Fields |
|---|---|---|
| Institutions by type | Donut | `DIM_INSTITUTION[institution_type]` |
| Enrolment by academic year | Column | `DIM_ACADEMIC_YEAR[year_label]` × `FACT_ENROLMENT[enrolment_count]` |
| Student population trend | Line | `DIM_DATE[year_month]` × `[Total Students]` |
| Campus comparison | Bar | `DIM_CAMPUS[campus_name]` × `[Students per Campus]` |

## Slicers and interaction

- Slicer: `institution_type` (single select, default all)
- Slicer: `state`
- Drill-through: institution → campus → programme
- Row-level security: `EMADW_READER` sees all institutions; a future
  institution-scoped role would filter on `DIM_INSTITUTION[institution_id]`.

## Model notes

The `DIM_STUDENT` relationship must filter on `is_current = TRUE`, otherwise
SCD2 versions double-count students. This is enforced by the measure, not by
the relationship.
