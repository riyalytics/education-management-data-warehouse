# Business Rules — EMADW

Each rule is stated once, owned by one model, and enforced by a test where
it can be.

## Enrolment and census

| ID | Rule | Implemented in | Tested by |
|---|---|---|---|
| BR-01 | One row per `enrolment_id`; a student may not be registered twice for the same class in the same term | `fact_enrolment` | `unique` on `enrolment_id` |
| BR-02 | A student is **active at census** if enrolled on or before the term census date and not dropped before it | `fact_enrolment` | `kpi_enrolment_trends` reconciliation |
| BR-03 | `DROPPED` means withdrawn before census; `WITHDRAWN` means after. Only `DROPPED` counts against retention | `stg_course_registrations` | business-rule test |
| BR-04 | Credits are earned only when the enrolment status is `COMPLETED` | `fact_enrolment` | `earned_credits` consistency |

## Academic outcomes

| ID | Rule | Implemented in | Tested by |
|---|---|---|---|
| BR-05 | A score ≥ 40 is a pass; below 40 is a fail | `stg_exam_results.is_pass` | `accepted_values` on `result_status` |
| BR-06 | Grade bands: O ≥ 90, A+ ≥ 80, A ≥ 70, B+ ≥ 60, B ≥ 50, C ≥ 40, F < 40 | `CORE.SCORE_TO_GRADE` UDF | SQL unit cases in `09_stored_procedures` |
| BR-07 | GPA is the mean grade point of graded results in a term; non-graded results (W, I) are excluded | `fact_student_performance` | `gpa` range test |
| BR-08 | Scores outside 0–100 are impossible and are excluded from pass-rate maths but retained for audit | `fact_exam_results.is_valid_score` | singular test + DQ check |

## Attendance

| ID | Rule | Implemented in | Tested by |
|---|---|---|---|
| BR-09 | Attendance percentage = present sessions / total sessions per student per term | `fact_student_performance` | `attendance_pct` range |
| BR-10 | Below 75% triggers the early-warning list | `kpi_attendance_summary` | `attendance_threshold_pct` var |
| BR-11 | A missing attendance status is a reader outage, not an absence; it is flagged, never coerced to absent | `fact_attendance.unknown_status_count` | DQ-05 |

## Finance

| ID | Rule | Implemented in | Tested by |
|---|---|---|---|
| BR-12 | Charges are positive; payments, scholarships and refunds reduce the balance | `fact_fee_transactions` | non-negative measure test |
| BR-13 | Collection rate = amount paid / amount due, per institution per year | `kpi_finance_summary` | range check 0–100 |
| BR-14 | A payment recorded with a positive amount is a sign-inversion defect and is flagged | `negative_amount_flag` logic inverted in DQ | DQ-03 |
| BR-15 | Scholarship amounts reduce the outstanding balance but are reported separately from cash collected | `kpi_finance_summary` | reconciliation test |

## Admissions

| ID | Rule | Implemented in | Tested by |
|---|---|---|---|
| BR-16 | The funnel is `ENQUIRY → APPLIED → SHORTLISTED → INTERVIEWED → OFFERED → ADMITTED`, with `REJECTED` terminal at any stage | `kpi_admission_funnel` | `accepted_values` |
| BR-17 | Conversion rate = admitted / applications, per institution per year | `kpi_admission_funnel` | range check |

## Operations

| ID | Rule | Implemented in | Tested by |
|---|---|---|---|
| BR-18 | Student-to-faculty ratio counts only active students and active faculty | `kpi_faculty_operations` | sanity range test |
| BR-19 | Placement rate = offers / applications, not offers / students | `kpi_placement_summary` | reconciliation |
| BR-20 | Library overdue days are counted to return date, or to today if unreturned | `fact_library_transactions` | `overdue_days >= 0` |
