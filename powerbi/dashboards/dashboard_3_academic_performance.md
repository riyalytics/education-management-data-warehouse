# Dashboard 3 — Academic Performance

![mockup](../screenshots/dashboard_3_academic_performance.png)

**Purpose:** identify which departments, courses and student cohorts need
academic intervention.

## KPI cards

| KPI | DAX measure |
|---|---|
| Average attendance | `Average Attendance %` |
| Average marks | `Average Marks` |
| Pass percentage | `Pass Percentage %` |
| Failure percentage | `Failure Percentage %` |
| Average CGPA | `Average CGPA` |
| Students below threshold | `Students Below Attendance Threshold` |

## Visuals

| Visual | Type | Fields |
|---|---|---|
| Department performance | Clustered bar | `DIM_DEPARTMENT` × pass %, avg score |
| Course performance | Bar with rank | `DIM_COURSE[course_code]` × failure % |
| Attendance trend | Line | `DIM_DATE[year_month]` × `Average Attendance %` |
| Attendance vs grade | Scatter | attendance band × average score |
| Movers and shakers | Table | `Pass Rate Rank in Department` with conditional formatting |

## Notes

Scores outside 0–100 are excluded from every pass-rate measure via
`is_valid_score = 1`. They remain visible in the data-quality page as a
control total.
