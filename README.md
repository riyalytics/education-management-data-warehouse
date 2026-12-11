# Education Management & Analytics Data Warehouse

A cloud data warehouse for the education sector, built with Python, Snowflake, dbt and Power BI.
It ingests data from the core operational systems of a school, college or university and models it
into a star schema for institutional reporting.

1.6M rows · 31 source datasets · 16 dimensions · 13 fact tables · 140 dbt models and tests

---

## Overview

Institutions hold their operational data across several disconnected systems: an admissions portal,
a fees ledger, an attendance register, an examination system, a library system and an HR tool. Each
system reports on itself, but none of them can answer a question that spans the institution, such as
how many applicants converted to enrolled students this year, or which courses are losing the most
students to failure.

This warehouse consolidates those sources into a single analytical model. Definitions are agreed
once and enforced by tests, so the numbers reported by admissions and finance reconcile instead of
contradicting each other.

The data is synthetic. It is generated to behave like a real institution rather than copied from
one, which keeps the repository free of any client data while still exercising the full pipeline.

### Institution types

The model covers schools, colleges and universities through a single `DIM_INSTITUTION` with an
`institution_type` attribute. The generated data reflects the structural differences between them.

| | Schools | Colleges | Universities |
|---|---|---|---|
| **Structure** | Classes and sections, single campus | Programmes across a few departments | Faculties, departments, many programmes, multiple campuses |
| **Academic unit** | Class and section | Semester and course | Semester, course and credit system |
| **Financial model** | Tuition, transport, activities | Tuition, exam and lab fees | Tuition, hostel, lab, development, scholarships |
| **Typical reporting** | Attendance, fee defaulters, results | Pass rate, placements, faculty load | Retention, hostel occupancy, placement packages |

The student lifecycle is modelled end to end: enquiry, application, admission, enrolment, attendance,
examination, graduation and placement, with fees, library, hostel and transport alongside it.

---

## Architecture

```
Python generators           31 CSV extracts, ~1.6M rows
        |
        v
Snowflake internal stages   @RAW.STG_<DOMAIN>/<batch_id>
        |                   COPY INTO, ON_ERROR = ABORT_STATEMENT
        v
EDUCATION_DW_DEV
  RAW          typed landing tables with load audit columns
  STAGING      one deduplicated view per source table
  CORE         16 dimensions and 13 facts
  ANALYTICS    10 KPI models
  REPORTING    5 views for Power BI
  AUDIT        load history and data quality results
        |
        v
Power BI                    5 dashboards
```

Each layer has a single responsibility:

| Layer | Responsibility | Does not |
|---|---|---|
| RAW | Exact copy of the source, plus load metadata | Cleanse or join |
| STAGING | Type casting, deduplication, derived flags | Join or aggregate |
| CORE | Conformed dimensions, facts at a declared grain | Apply institutional policy |
| ANALYTICS | Business definitions and KPI calculations | Read RAW directly |
| REPORTING | Presentation shapes for BI | Introduce new logic |
| AUDIT | Lineage, load status, quality results | Store business data |

---

## Data model

**Dimensions:** `INSTITUTION`, `CAMPUS`, `DEPARTMENT`, `PROGRAM`, `COURSE`, `ACADEMIC_YEAR`, `DATE`,
`STUDENT`, `EMPLOYEE`, `FACULTY`, `CLASS`, `EXAM`, `FEE_TYPE`, `PAYMENT_METHOD`, `LIBRARY_BOOK`,
`SUPPLIER`

**Facts:** `ADMISSIONS`, `ENROLMENT`, `ATTENDANCE`, `EXAM_RESULTS`, `STUDENT_PERFORMANCE`,
`FEE_TRANSACTIONS`, `LMS_ACTIVITY`, `LIBRARY_TRANSACTIONS`, `FACULTY_ATTENDANCE`,
`INVENTORY_MOVEMENTS`, `PLACEMENTS`, `HOSTEL_OCCUPANCY`, `TRANSPORT_USAGE`

Two modelling points worth noting:

- `DIM_STUDENT` is a Type 2 dimension tracking programme, status, category and campus. Facts join
  the version of the student that was current on the event date, so a programme change does not
  retroactively alter historical enrolments.
- Every fact declares its grain in the model header, and the bus matrix in
  `documentation/data_model.md` records which dimensions each fact is conformed to.

Details: [data_model.md](documentation/data_model.md) and
[data_dictionary.md](documentation/data_dictionary.md).

---

## Technology

| Component | Purpose |
|---|---|
| Snowflake | Cloud warehouse; stages, streams, tasks, cloning, masking |
| dbt Core | Model dependency management, testing, documentation |
| SQL | All transformation logic |
| Python 3 | Data generation, loading, validation utilities |
| pandas / numpy | Vectorised generation of 1.6M rows |
| Faker | Realistic Indian names, cities and addresses |
| Snowflake connector | File upload and query execution from Python |
| Power BI | Reporting layer |
| pytest | Unit tests for the generators and loader validation |
| GitHub Actions | Continuous integration without database credentials |

---

## Repository structure

```
python/
  generators/     domain generators and the shared reference model
  ingestion/      CSV to RAW loader with audit stamping
  validation/     business queries and dashboard preview renderer
  utils/          configuration, DDL generation, SQL runner

snowflake/        01-12: environment, schemas, raw tables, file formats, loading,
                  staging, core, analytics, procedures, streams and tasks,
                  security, data quality
dbt/              31 staging models, 16 dimensions, 13 facts, 10 KPI models,
                  5 reporting views, 1 snapshot, singular tests
powerbi/          dashboard specifications, DAX measures, rendered previews
datasets/         500-row samples of each extract
documentation/    business requirements, architecture, data dictionary, data model,
                  source-to-target mapping, business rules, data quality, user guide
tests/            unit tests
```

---

## Getting started

### Prerequisites

- Python 3.10 or later
- A Snowflake account (any edition; a trial is sufficient)
- Git

### Setup

```bash
git clone https://github.com/riyalytics/education-management-data-warehouse.git
cd education-management-data-warehouse
pip install -r requirements.txt

cp .env.example .env
cp profiles.yml.example profiles.yml
# edit .env with your Snowflake account, user and password
set -a && source .env && set +a
```

Credentials are read from environment variables only. No secret is stored in a tracked file.

### Create the warehouse objects

```bash
python -m python.utils.run_sql \
  snowflake/01_environment_setup/*.sql \
  snowflake/02_database_schemas/*.sql \
  snowflake/04_file_formats_stages/*.sql \
  snowflake/05_data_loading/01_load_audit.sql \
  snowflake/03_raw_tables/01_create_raw_tables.sql \
  snowflake/11_security_rbac/01_roles_grants.sql
```

These scripts are idempotent and can be re-run safely.

### Generate and load data

```bash
python -m python.generators.run_all      # ~1.6M rows, about 2 minutes
python -m python.ingestion.loader        # upload and COPY INTO RAW
```

For a smaller dataset while developing, `run_all --fast` produces roughly 200k rows in 30 seconds.

### Build the models

```bash
dbt run --select staging --profiles-dir .
dbt snapshot --profiles-dir .
dbt build --profiles-dir .
```

The order matters. The staging views must exist before the snapshot runs, and the snapshot must
exist before `DIM_STUDENT` is built.

### Run the analytical queries

```bash
python -m python.validation.business_queries
```

This executes the 16 business queries and writes the results to
`documentation/business_query_results.md`.

Troubleshooting is covered in [implementation_guide.md](documentation/implementation_guide.md).

---

## Results

Executed against a live Snowflake account:

```
Rows generated       1,615,444 across 31 datasets
Rows loaded to RAW   1,615,444, none rejected
dbt build            140 nodes, 140 pass, 0 errors
pytest               9 passed
Business queries     16 of 16 executed
```

Selected output from `documentation/business_query_results.md`:

| Metric | Value |
|---|---|
| Admission conversion rate | 7.0% of applicants enrolled |
| Retention into year two | 57.7% |
| Fee collection rate | 71.4%, with ₹127.7 Cr outstanding |
| Average pass rate | 96.9% of valid exam results |
| Placement rate | 27.9%, average package ₹15.5 LPA |

---

## Data quality

The generator plants a known set of defects in the source data so the quality checks have something
to find. Each check reports how many records it caught.

| Defect | Handling | Records found |
|---|---|---|
| Payments with inverted sign | Flagged and excluded from collection calculations | 25 |
| Exam scores outside 0–100 | Flagged and excluded from pass-rate calculations | 75 |
| Attendance records with no status | Flagged as unknown, not treated as absence | 1,000 |
| Enrolments referencing a missing class | Quarantined before the fact table | 0 reach the marts |

Invalid records are flagged or quarantined. None are silently dropped.

dbt tests run inside the build. Checks that must never fail are configured as errors; checks that
reflect known source-system limitations are configured as warnings. Further detail is in
[data_quality.md](documentation/data_quality.md).

---

## Power BI

Five report pages, each with a written specification and a set of DAX measures:

1. **Institutional** – network size, growth, institution comparison
2. **Student lifecycle** – admissions funnel, enrolment, retention
3. **Academic performance** – pass rates, attendance, CGPA
4. **Finance** – collections, outstanding balances, scholarships
5. **Faculty and operations** – teaching load, placements, campus services

![Student lifecycle dashboard](powerbi/screenshots/dashboard_2_student_lifecycle.png)

These images are rendered from live warehouse data to show the intended layout: report header,
filter rail with slicers and drill-through, card visuals and page navigation. They are not
screenshots of a completed report.

The `.pbix` file is not included. Building it requires Power BI Desktop; the DAX measures in
`powerbi/dax_measures/` and the specifications in `powerbi/dashboards/` cover everything needed to
assemble the report.

---

## Snowflake features

Beyond standard loading and querying:

- internal stages and `COPY INTO` with `ON_ERROR = ABORT_STATEMENT`
- `MERGE` for upserts on reference data
- streams for change capture and tasks for scheduling, created suspended
- stored procedures, including a data quality runner (`AUDIT.RUN_DQ_CHECKS()`)
- SQL UDFs for grade bands and attendance bands
- a four-role RBAC hierarchy; the pipeline runs as `EMADW_ROLE`, not `ACCOUNTADMIN`
- dynamic masking policies for student PII, Time Travel and zero-copy cloning

The warehouse is XSMALL with 60-second auto-suspend, and a resource monitor caps the account at 50
credits per month. No clustering keys are defined; they are not justified at this data volume.

---

## Roadmap

- Add an application events feed so the admissions funnel is derived from events rather than
  reconstructed from status snapshots.
- Build the `.pbix` report from the specifications and DAX measures provided.
- Convert the largest facts to incremental materialisations. `FACT_ATTENDANCE` at 500,000 rows is
  the first candidate.
- Retain grade amendment history rather than overwriting the current grade.

---

## Documentation

| Document | Contents |
|---|---|
| [BRD.md](documentation/BRD.md) | Business requirements, stakeholders, scope, assumptions |
| [architecture.md](documentation/architecture.md) | Layers, sizing, security, recovery |
| [data_model.md](documentation/data_model.md) | Star schema, bus matrix, grain statements |
| [data_dictionary.md](documentation/data_dictionary.md) | Every column of every table |
| [source_to_target_mapping.md](documentation/source_to_target_mapping.md) | Source to model mapping |
| [business_rules.md](documentation/business_rules.md) | Business rules and the model that owns each |
| [data_quality.md](documentation/data_quality.md) | Quality strategy and test inventory |
| [implementation_guide.md](documentation/implementation_guide.md) | Setup and troubleshooting |
| [business_query_results.md](documentation/business_query_results.md) | Output of the 16 business queries |

---

## Limitations

- No `.pbix` file. Specifications and DAX measures are provided; the report must be built in Power BI Desktop.
- Dynamic masking policies require Enterprise Edition. The SQL is included but will not run on a
  Standard edition account.
- The admissions funnel is derived from status snapshots because the source system does not emit
  application events.
- Tasks are created suspended. Enabling them incurs credit usage and should be a deliberate step.
- All data is synthetic.

---

MIT licence. See [LICENSE](LICENSE).
