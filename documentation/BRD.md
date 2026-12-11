# Business Requirements Document — EMADW

## 1. Business context

Education institutions hold operational data across disconnected systems: a
student information system, a fee ledger, an LMS, a library system, an HR
payroll tool and several spreadsheets. Each system answers its own question
well and no system answers a cross-cutting one at all.

EMADW centralises that data into a single Snowflake warehouse and turns it
into a consistent analytical model that leadership, academic heads, finance
and operations can all query.

## 2. Business objectives

| # | Objective | Measure of success |
|---|---|---|
| O1 | Single source of truth for enrolment | One row per enrolment, referenced from every mart |
| O2 | Evidence-based admissions decisions | Conversion rate available by institution, programme and source |
| O3 | Earlier academic intervention | Students below 75% attendance identified per term |
| O4 | Fee leakage reduction | Outstanding balance visible per student and per term |
| O5 | Faculty workload transparency | Student-to-faculty ratio per institution |
| O6 | Placement outcome reporting | Placement rate and package distribution by programme |
| O7 | Trustworthy data | Automated DQ scorecard with zero silent drops |

## 3. Stakeholders

| Stakeholder | Primary questions |
|---|---|
| Vice Chancellor / Principal | Enrolment growth, retention, institutional comparison |
| Admissions Head | Funnel conversion, campaign effectiveness, source mix |
| Dean / HOD | Pass rates, CGPA by programme, at-risk students |
| Finance Controller | Collection rate, outstanding balances, scholarship utilisation |
| HR / Operations | Faculty load, attendance, hostel and transport occupancy |
| Placement Officer | Offer rate, median package, recruiter mix |
| Accreditation body | Historical, auditable academic and financial records |

## 4. Scope

In scope: fourteen business modules, with full implementation of institution,
student, admissions, academic, attendance, examination, finance, HR, LMS,
library, inventory, operations and placement data.

Out of scope: real-time streaming, write-back to source systems, ML
prediction, row-level multi-tenant security, and any production ERP
integration.

## 5. Assumptions

- Source systems emit periodic CSV extracts, not events.
- One student belongs to exactly one institution and one programme at a time.
- Fee charges are positive; payments, scholarships and refunds are negative
  in the signed ledger and normalised into positive measures in the marts.
- A student is "active at census" if enrolled on or before the term census
  date and not dropped before it.
- All data is synthetic. No real institution, student or client data is used.

## 6. Non-functional requirements

| Category | Requirement |
|---|---|
| Cost | Full rebuild under 5 credits on XSMALL/MEDIUM |
| Freshness | Nightly batch; source freshness SLA 24h |
| Reproducibility | Fixed seed, deterministic generation |
| Security | No credentials in the repo; RBAC with least privilege; PII masking |
| Auditability | Every raw row traceable to batch, file and load time |
| Documentation | Every model and every business rule documented |
