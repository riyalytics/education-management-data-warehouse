# Source-to-Target Mapping — EMADW

Raw extract → staging view → core model. All 31 datasets are mapped; the
table below covers every fact-producing source.

| Source extract | Staging model | Core target(s) | Transformation applied |
|---|---|---|---|
| `institutions.csv` | `stg_institutions` | `DIM_INSTITUTION` | MD5 surrogate key, dedupe on `institution_id` |
| `campuses.csv` | `stg_campuses` | `DIM_CAMPUS` | MD5 surrogate key |
| `departments.csv` | `stg_departments` | `DIM_DEPARTMENT` | MD5 surrogate key |
| `programs.csv` | `stg_programs` | `DIM_PROGRAM` | MD5 surrogate key |
| `courses.csv` | `stg_courses` | `DIM_COURSE` | MD5 surrogate key |
| `academic_years.csv` | `stg_academic_years` | `DIM_ACADEMIC_YEAR` | MD5 surrogate key |
| `students.csv` | `stg_students` | `DIM_STUDENT` (SCD2) | Dedupe, `full_name`, `is_active`, snapshot for history |
| `employees.csv` | `stg_employees` | `DIM_EMPLOYEE`, `DIM_FACULTY` | Dedupe, `full_name`, tenure months |
| `classes.csv` | `stg_classes` | `DIM_CLASS` | MD5 surrogate key |
| `exam_schedule.csv` | `stg_exam_schedule` | `DIM_EXAM` | MD5 surrogate key |
| `fee_transactions.csv` | `stg_fee_transactions` | `DIM_FEE_TYPE`, `DIM_PAYMENT_METHOD`, `FACT_FEE_TRANSACTIONS` | Distinct-value dimensions; collection %; sign-defect flag |
| `library_books.csv` | `stg_library_books` | `DIM_LIBRARY_BOOK` | MD5 surrogate key |
| `suppliers.csv` | `stg_suppliers` | `DIM_SUPPLIER` | MD5 surrogate key |
| `applications.csv` | `stg_applications` | `FACT_ADMISSIONS` | `is_admitted` flag, date role-play |
| `course_registrations.csv` | `stg_course_registrations` | `FACT_ENROLMENT` | Active/dropout flags, as-of student join |
| `student_attendance.csv` | `stg_student_attendance` | `FACT_ATTENDANCE` | `is_present`, unknown-status flag |
| `exam_results.csv` | `stg_exam_results` | `FACT_EXAM_RESULTS` | `score_pct`, `is_pass`, validity flag |
| `lms_activity.csv` | `stg_lms_activity` | `FACT_LMS_ACTIVITY` | Completion minutes |
| `library_transactions.csv` | `stg_library_transactions` | `FACT_LIBRARY_TRANSACTIONS` | `is_overdue` |
| `faculty_attendance.csv` | `stg_faculty_attendance` | `FACT_FACULTY_ATTENDANCE` | `is_present` |
| `inventory_movements.csv` | `stg_inventory_movements` | `FACT_INVENTORY_MOVEMENTS` | Purchase value, issued quantity |
| `placement_applications.csv` | `stg_placement_applications` | `FACT_PLACEMENTS` | `is_placed`, placed package |
| `hostel_allocations.csv` | `stg_hostel_allocations` | `FACT_HOSTEL_OCCUPANCY` | `is_occupied`, months, fee value |
| `transport_allocations.csv` | `stg_transport_allocations` | `FACT_TRANSPORT_USAGE` | Active flag, fee value |

Datasets with no core target (`guardians`, `companies`, `campaigns`,
`scholarships`, `fee_structures`, `inventory_items`) are consumed by
analytic queries and by `DIM_*` lookups rather than modelled as facts.

## Common transformations

| Transformation | Applied where | Rule |
|---|---|---|
| Dedupe | Every staging model | `ROW_NUMBER()` over business key, latest `_loaded_at` |
| Surrogate keys | All dimensions | `MD5(natural_key)` |
| Date keys | All facts | `TO_NUMBER(TO_CHAR(date,'YYYYMMDD'))` |
| As-of join | `FACT_ENROLMENT` | `valid_from <= event_date < valid_to` |
| Unknown handling | Attendance, exams | Flagged, never coerced |
