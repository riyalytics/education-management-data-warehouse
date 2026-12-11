# Data Dictionary — EMADW

Generated from `python/utils/generate_ddl.py`, which is the single
source of truth for column names and types.

---

## 1. RAW layer

All RAW tables carry four audit columns:

| Column | Type | Meaning |
|---|---|---|
| `_load_batch_id` | VARCHAR(64) | Identifier of the load batch |
| `_source_file` | VARCHAR(512) | Absolute path of the CSV loaded |
| `_loaded_at` | TIMESTAMP_NTZ | When the row was loaded |
| `_is_deleted` | BOOLEAN | Soft-delete flag (reserved) |

### `RAW.INSTITUTIONS`

Source domain: **institution**. 8 business columns.

| Column | Type |
|---|---|
| `institution_id` | VARCHAR(16) |
| `institution_name` | VARCHAR(255) |
| `institution_type` | VARCHAR(16) |
| `state` | VARCHAR(64) |
| `city` | VARCHAR(64) |
| `established_year` | NUMBER(4,0) |
| `affiliation` | VARCHAR(128) |
| `is_active` | BOOLEAN |

### `RAW.CAMPUSES`

Source domain: **institution**. 7 business columns.

| Column | Type |
|---|---|
| `campus_id` | VARCHAR(16) |
| `institution_id` | VARCHAR(16) |
| `campus_name` | VARCHAR(128) |
| `address` | VARCHAR(255) |
| `city` | VARCHAR(64) |
| `state` | VARCHAR(64) |
| `capacity` | NUMBER(8,0) |

### `RAW.DEPARTMENTS`

Source domain: **academic**. 5 business columns.

| Column | Type |
|---|---|
| `department_id` | VARCHAR(16) |
| `institution_id` | VARCHAR(16) |
| `department_name` | VARCHAR(128) |
| `faculty_name` | VARCHAR(128) |
| `headcount_budget` | NUMBER(6,0) |

### `RAW.PROGRAMS`

Source domain: **academic**. 8 business columns.

| Column | Type |
|---|---|
| `program_id` | VARCHAR(16) |
| `institution_id` | VARCHAR(16) |
| `department_id` | VARCHAR(16) |
| `program_name` | VARCHAR(128) |
| `program_level` | VARCHAR(16) |
| `duration_years` | NUMBER(2,0) |
| `total_credits` | NUMBER(4,0) |
| `is_active` | BOOLEAN |

### `RAW.COURSES`

Source domain: **academic**. 8 business columns.

| Column | Type |
|---|---|
| `course_id` | VARCHAR(16) |
| `program_id` | VARCHAR(16) |
| `department_id` | VARCHAR(16) |
| `course_code` | VARCHAR(32) |
| `course_name` | VARCHAR(128) |
| `credits` | NUMBER(2,0) |
| `semester_number` | NUMBER(2,0) |
| `is_active` | BOOLEAN |

### `RAW.ACADEMIC_YEARS`

Source domain: **academic**. 5 business columns.

| Column | Type |
|---|---|
| `academic_year_id` | VARCHAR(16) |
| `year_label` | VARCHAR(16) |
| `start_date` | DATE |
| `end_date` | DATE |
| `is_current` | BOOLEAN |

### `RAW.TERMS`

Source domain: **academic**. 7 business columns.

| Column | Type |
|---|---|
| `term_id` | VARCHAR(32) |
| `academic_year_id` | VARCHAR(16) |
| `term_name` | VARCHAR(32) |
| `start_date` | DATE |
| `end_date` | DATE |
| `census_date` | DATE |
| `academic_year` | NUMBER(4,0) |

### `RAW.STUDENTS`

Source domain: **student**. 15 business columns.

| Column | Type |
|---|---|
| `student_id` | VARCHAR(16) |
| `institution_id` | VARCHAR(16) |
| `campus_id` | VARCHAR(16) |
| `program_id` | VARCHAR(16) |
| `first_name` | VARCHAR(64) |
| `last_name` | VARCHAR(64) |
| `gender` | VARCHAR(4) |
| `date_of_birth` | DATE |
| `email` | VARCHAR(255) |
| `phone` | VARCHAR(20) |
| `state` | VARCHAR(64) |
| `admission_year` | NUMBER(4,0) |
| `student_status` | VARCHAR(16) |
| `category` | VARCHAR(16) |
| `institution_type` | VARCHAR(16) |

### `RAW.GUARDIANS`

Source domain: **student**. 7 business columns.

| Column | Type |
|---|---|
| `guardian_id` | VARCHAR(16) |
| `student_id` | VARCHAR(16) |
| `guardian_name` | VARCHAR(128) |
| `relation` | VARCHAR(16) |
| `phone` | VARCHAR(20) |
| `email` | VARCHAR(255) |
| `occupation` | VARCHAR(32) |

### `RAW.EMPLOYEES`

Source domain: **hr**. 11 business columns.

| Column | Type |
|---|---|
| `employee_id` | VARCHAR(16) |
| `institution_id` | VARCHAR(16) |
| `department_id` | VARCHAR(16) |
| `first_name` | VARCHAR(64) |
| `last_name` | VARCHAR(64) |
| `designation` | VARCHAR(64) |
| `employee_type` | VARCHAR(16) |
| `employment_type` | VARCHAR(16) |
| `hire_date` | DATE |
| `monthly_salary` | NUMBER(12,2) |
| `employee_status` | VARCHAR(16) |

### `RAW.COMPANIES`

Source domain: **placements**. 5 business columns.

| Column | Type |
|---|---|
| `company_id` | VARCHAR(16) |
| `company_name` | VARCHAR(255) |
| `industry` | VARCHAR(32) |
| `city` | VARCHAR(64) |
| `company_size` | VARCHAR(16) |

### `RAW.SUPPLIERS`

Source domain: **inventory**. 6 business columns.

| Column | Type |
|---|---|
| `supplier_id` | VARCHAR(16) |
| `supplier_name` | VARCHAR(255) |
| `category` | VARCHAR(32) |
| `city` | VARCHAR(64) |
| `state` | VARCHAR(64) |
| `status` | VARCHAR(16) |

### `RAW.CAMPAIGNS`

Source domain: **admissions**. 6 business columns.

| Column | Type |
|---|---|
| `campaign_id` | VARCHAR(16) |
| `campaign_name` | VARCHAR(128) |
| `channel` | VARCHAR(32) |
| `academic_year` | NUMBER(4,0) |
| `budget` | NUMBER(14,2) |
| `duration_weeks` | NUMBER(3,0) |

### `RAW.APPLICATIONS`

Source domain: **admissions**. 13 business columns.

| Column | Type |
|---|---|
| `application_id` | VARCHAR(16) |
| `applicant_first_name` | VARCHAR(64) |
| `applicant_last_name` | VARCHAR(64) |
| `institution_id` | VARCHAR(16) |
| `program_id` | VARCHAR(16) |
| `campaign_id` | VARCHAR(16) |
| `application_source` | VARCHAR(32) |
| `academic_year` | NUMBER(4,0) |
| `applied_date` | DATE |
| `application_status` | VARCHAR(16) |
| `entrance_score` | NUMBER(6,2) |
| `eligibility_verified` | BOOLEAN |
| `admission_date` | DATE |

### `RAW.CLASSES`

Source domain: **academic**. 10 business columns.

| Column | Type |
|---|---|
| `class_id` | VARCHAR(16) |
| `course_id` | VARCHAR(16) |
| `term_id` | VARCHAR(32) |
| `faculty_employee_id` | VARCHAR(16) |
| `campus_id` | VARCHAR(16) |
| `section_code` | VARCHAR(8) |
| `capacity` | NUMBER(5,0) |
| `delivery_mode` | VARCHAR(16) |
| `department_id` | VARCHAR(16) |
| `program_id` | VARCHAR(16) |

### `RAW.COURSE_REGISTRATIONS`

Source domain: **academic**. 9 business columns.

| Column | Type |
|---|---|
| `enrolment_id` | VARCHAR(16) |
| `student_id` | VARCHAR(16) |
| `course_id` | VARCHAR(16) |
| `class_id` | VARCHAR(16) |
| `term_id` | VARCHAR(32) |
| `academic_year` | NUMBER(4,0) |
| `enrolled_date` | DATE |
| `enrolment_status` | VARCHAR(16) |
| `credits` | NUMBER(2,0) |

### `RAW.EXAM_SCHEDULE`

Source domain: **examination**. 7 business columns.

| Column | Type |
|---|---|
| `exam_id` | VARCHAR(16) |
| `course_id` | VARCHAR(16) |
| `term_id` | VARCHAR(32) |
| `exam_type` | VARCHAR(16) |
| `exam_date` | DATE |
| `max_marks` | NUMBER(5,0) |
| `duration_minutes` | NUMBER(4,0) |

### `RAW.EXAM_RESULTS`

Source domain: **examination**. 12 business columns.

| Column | Type |
|---|---|
| `exam_result_id` | VARCHAR(16) |
| `enrolment_id` | VARCHAR(16) |
| `student_id` | VARCHAR(16) |
| `course_id` | VARCHAR(16) |
| `term_id` | VARCHAR(32) |
| `exam_type` | VARCHAR(16) |
| `marks_obtained` | NUMBER(6,2) |
| `max_marks` | NUMBER(5,0) |
| `grade` | VARCHAR(4) |
| `grade_points` | NUMBER(4,2) |
| `result_status` | VARCHAR(8) |
| `exam_date` | DATE |

### `RAW.STUDENT_ATTENDANCE`

Source domain: **attendance**. 8 business columns.

| Column | Type |
|---|---|
| `attendance_id` | VARCHAR(16) |
| `enrolment_id` | VARCHAR(16) |
| `student_id` | VARCHAR(16) |
| `class_id` | VARCHAR(16) |
| `term_id` | VARCHAR(32) |
| `session_date` | DATE |
| `attendance_status` | VARCHAR(16) |
| `session_number` | NUMBER(3,0) |

### `RAW.FACULTY_ATTENDANCE`

Source domain: **attendance**. 5 business columns.

| Column | Type |
|---|---|
| `faculty_attendance_id` | VARCHAR(16) |
| `employee_id` | VARCHAR(16) |
| `attendance_date` | DATE |
| `attendance_status` | VARCHAR(16) |
| `classes_taken` | NUMBER(2,0) |

### `RAW.FEE_STRUCTURES`

Source domain: **finance**. 6 business columns.

| Column | Type |
|---|---|
| `fee_structure_id` | VARCHAR(16) |
| `program_id` | VARCHAR(16) |
| `institution_id` | VARCHAR(16) |
| `fee_type` | VARCHAR(32) |
| `amount` | NUMBER(12,2) |
| `frequency` | VARCHAR(16) |

### `RAW.FEE_TRANSACTIONS`

Source domain: **finance**. 14 business columns.

| Column | Type |
|---|---|
| `fee_transaction_id` | VARCHAR(16) |
| `student_id` | VARCHAR(16) |
| `institution_id` | VARCHAR(16) |
| `term_id` | VARCHAR(32) |
| `academic_year` | NUMBER(4,0) |
| `fee_type` | VARCHAR(32) |
| `amount_due` | NUMBER(12,2) |
| `amount_paid` | NUMBER(12,2) |
| `scholarship_amount` | NUMBER(12,2) |
| `outstanding_amount` | NUMBER(12,2) |
| `payment_mode` | VARCHAR(16) |
| `transaction_date` | DATE |
| `payment_status` | VARCHAR(16) |
| `receipt_number` | VARCHAR(32) |

### `RAW.SCHOLARSHIPS`

Source domain: **finance**. 7 business columns.

| Column | Type |
|---|---|
| `scholarship_id` | VARCHAR(16) |
| `student_id` | VARCHAR(16) |
| `institution_id` | VARCHAR(16) |
| `scholarship_type` | VARCHAR(32) |
| `amount` | NUMBER(12,2) |
| `academic_year` | NUMBER(4,0) |
| `status` | VARCHAR(16) |

### `RAW.LMS_ACTIVITY`

Source domain: **lms**. 10 business columns.

| Column | Type |
|---|---|
| `lms_activity_id` | VARCHAR(16) |
| `student_id` | VARCHAR(16) |
| `course_id` | VARCHAR(16) |
| `class_id` | VARCHAR(16) |
| `term_id` | VARCHAR(32) |
| `activity_type` | VARCHAR(32) |
| `activity_date` | DATE |
| `duration_minutes` | NUMBER(8,1) |
| `completion_flag` | BOOLEAN |
| `score` | NUMBER(6,2) |

### `RAW.LIBRARY_BOOKS`

Source domain: **library**. 8 business columns.

| Column | Type |
|---|---|
| `book_id` | VARCHAR(16) |
| `category` | VARCHAR(32) |
| `title` | VARCHAR(255) |
| `author` | VARCHAR(128) |
| `isbn` | VARCHAR(32) |
| `campus_id` | VARCHAR(16) |
| `total_copies` | NUMBER(4,0) |
| `published_year` | NUMBER(4,0) |

### `RAW.LIBRARY_TRANSACTIONS`

Source domain: **library**. 10 business columns.

| Column | Type |
|---|---|
| `library_transaction_id` | VARCHAR(16) |
| `book_id` | VARCHAR(16) |
| `student_id` | VARCHAR(16) |
| `campus_id` | VARCHAR(16) |
| `issue_date` | DATE |
| `due_date` | DATE |
| `return_date` | DATE |
| `is_returned` | BOOLEAN |
| `overdue_days` | NUMBER(6,0) |
| `fine_amount` | NUMBER(10,2) |

### `RAW.INVENTORY_ITEMS`

Source domain: **inventory**. 8 business columns.

| Column | Type |
|---|---|
| `item_id` | VARCHAR(16) |
| `item_name` | VARCHAR(128) |
| `category` | VARCHAR(32) |
| `campus_id` | VARCHAR(16) |
| `supplier_id` | VARCHAR(16) |
| `quantity_on_hand` | NUMBER(8,0) |
| `reorder_level` | NUMBER(6,0) |
| `unit_cost` | NUMBER(12,2) |

### `RAW.INVENTORY_MOVEMENTS`

Source domain: **inventory**. 10 business columns.

| Column | Type |
|---|---|
| `movement_id` | VARCHAR(16) |
| `item_id` | VARCHAR(16) |
| `campus_id` | VARCHAR(16) |
| `supplier_id` | VARCHAR(16) |
| `movement_type` | VARCHAR(16) |
| `quantity` | NUMBER(8,0) |
| `unit_cost` | NUMBER(12,2) |
| `movement_value` | NUMBER(14,2) |
| `movement_date` | DATE |
| `purchase_order_ref` | VARCHAR(32) |

### `RAW.HOSTEL_ALLOCATIONS`

Source domain: **placements**. 11 business columns.

| Column | Type |
|---|---|
| `hostel_allocation_id` | VARCHAR(16) |
| `student_id` | VARCHAR(16) |
| `institution_id` | VARCHAR(16) |
| `campus_id` | VARCHAR(16) |
| `block_name` | VARCHAR(8) |
| `room_number` | VARCHAR(16) |
| `bed_code` | VARCHAR(8) |
| `allocated_from` | DATE |
| `allocated_to` | DATE |
| `monthly_fee` | NUMBER(10,2) |
| `occupancy_status` | VARCHAR(16) |

### `RAW.TRANSPORT_ALLOCATIONS`

Source domain: **placements**. 10 business columns.

| Column | Type |
|---|---|
| `transport_allocation_id` | VARCHAR(16) |
| `student_id` | VARCHAR(16) |
| `institution_id` | VARCHAR(16) |
| `route_code` | VARCHAR(8) |
| `vehicle_type` | VARCHAR(16) |
| `stop_name` | VARCHAR(64) |
| `allocated_from` | DATE |
| `allocated_to` | DATE |
| `monthly_fee` | NUMBER(10,2) |
| `is_active` | BOOLEAN |

### `RAW.PLACEMENT_APPLICATIONS`

Source domain: **placements**. 12 business columns.

| Column | Type |
|---|---|
| `placement_id` | VARCHAR(16) |
| `student_id` | VARCHAR(16) |
| `institution_id` | VARCHAR(16) |
| `program_id` | VARCHAR(16) |
| `company_id` | VARCHAR(16) |
| `company_name` | VARCHAR(255) |
| `industry` | VARCHAR(32) |
| `job_role` | VARCHAR(64) |
| `application_date` | DATE |
| `placement_status` | VARCHAR(16) |
| `package_lpa` | NUMBER(10,2) |
| `offer_date` | DATE |

---

## 2. CORE dimensions

| Dimension | Description |
|---|---|
| `CORE.DIM_INSTITUTION` | Institution master (school, college, university). Type 1. |
| `CORE.DIM_CAMPUS` | Campus belonging to an institution. Type 1. |
| `CORE.DIM_DEPARTMENT` | Academic department within an institution. Type 1. |
| `CORE.DIM_PROGRAM` | Degree / programme offered by a department. Type 1. |
| `CORE.DIM_COURSE` | Course within a programme. Type 1. |
| `CORE.DIM_ACADEMIC_YEAR` | Academic year with start and end dates. Type 1. |
| `CORE.DIM_STUDENT` | Student master. Type 2 — programme, status, category and campus are tracked. |
| `CORE.DIM_EMPLOYEE` | All employees. Type 1. |
| `CORE.DIM_FACULTY` | Conformed subset of DIM_EMPLOYEE where employee_type = FACULTY. |
| `CORE.DIM_CLASS` | Course section delivered in a term by a faculty member. |
| `CORE.DIM_EXAM` | Scheduled examination per course and term. |
| `CORE.DIM_DATE` | Generated calendar spine, 2019-01-01 to 2028-12-31. |
| `CORE.DIM_FEE_TYPE` | Fee category lookup with description. |
| `CORE.DIM_PAYMENT_METHOD` | Payment mode with channel classification. |
| `CORE.DIM_LIBRARY_BOOK` | Book master with category and copies. |
| `CORE.DIM_SUPPLIER` | Procurement supplier master. |

---

## 3. CORE facts

Every fact declares its grain explicitly. There are no
many-to-many relationships between facts.

| Fact | Grain | Business key |
|---|---|---|
| `CORE.FACT_ADMISSIONS` | One row per admission application | `application_id` |
| `CORE.FACT_ENROLMENT` | One row per course registration | `enrolment_id` |
| `CORE.FACT_ATTENDANCE` | One row per attendance event | `attendance_id` |
| `CORE.FACT_EXAM_RESULTS` | One row per exam result | `exam_result_id` |
| `CORE.FACT_STUDENT_PERFORMANCE` | One row per student per term | `student_id + term_id` |
| `CORE.FACT_FEE_TRANSACTIONS` | One row per fee transaction | `fee_transaction_id` |
| `CORE.FACT_LMS_ACTIVITY` | One row per LMS activity event | `lms_activity_id` |
| `CORE.FACT_LIBRARY_TRANSACTIONS` | One row per book issue | `library_transaction_id` |
| `CORE.FACT_FACULTY_ATTENDANCE` | One row per faculty attendance record | `faculty_attendance_id` |
| `CORE.FACT_INVENTORY_MOVEMENTS` | One row per stock movement | `movement_id` |
| `CORE.FACT_PLACEMENTS` | One row per placement application | `placement_id` |
| `CORE.FACT_HOSTEL_OCCUPANCY` | One row per hostel allocation | `hostel_allocation_id` |
| `CORE.FACT_TRANSPORT_USAGE` | One row per transport allocation | `transport_allocation_id` |

---

## 4. Surrogate keys

| Pattern | Example | Used in |
|---|---|---|
| `MD5(natural_key)` | `MD5(institution_id)` | All Type 1 dimensions |
| `dbt_scd_id` | snapshot-generated hash | `DIM_STUDENT` (SCD2) |
| `TO_NUMBER(TO_CHAR(date,'YYYYMMDD'))` | `20240615` | `DIM_DATE`, all date foreign keys |

Surrogate keys are deterministic: rebuilding the warehouse reproduces
exactly the same key values, which keeps BI extracts stable across
refreshes.

---

## 5. Measured columns

| Fact | Additive measures | Non-additive / derived |
|---|---|---|
| `FACT_ENROLMENT` | `enrolment_count`, `active_enrolment_count`, `earned_credits` | `dropout_count` (semi-additive) |
| `FACT_ATTENDANCE` | `session_count`, `present_count`, `absent_count` | attendance rate (ratio) |
| `FACT_EXAM_RESULTS` | `pass_count`, `fail_count` | `score_pct`, `grade_points` |
| `FACT_FEE_TRANSACTIONS` | `amount_due`, `amount_paid`, `scholarship_amount` | `outstanding_amount` (snapshot) |
| `FACT_PLACEMENTS` | `application_count`, `offer_count` | `package_lpa` (non-additive) |
| `FACT_LMS_ACTIVITY` | `activity_count`, `duration_minutes` | completion rate |
