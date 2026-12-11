# Dashboard 2 — Student Lifecycle

![mockup](../screenshots/dashboard_2_student_lifecycle.png)

**Purpose:** show where applicants are lost between enquiry and enrolment,
and how many of the students who arrive actually stay.

## KPI cards

| KPI | DAX measure |
|---|---|
| Total applications | `Total Applications` |
| Approved admissions | `Approved Admissions` |
| Admission conversion rate | `Admission Conversion Rate %` |
| Total enrolments | `Total Enrolments` |
| Retention rate | `Retention Rate %` |
| Dropout rate | `Dropout Rate %` |

## Visuals

| Visual | Type | Fields |
|---|---|---|
| Admission funnel | Funnel | `FACT_ADMISSIONS[application_status]` ordered by stage |
| Enrolment trend | Column + line | `DIM_ACADEMIC_YEAR` × enrolments and conversion % |
| Lifecycle distribution | Stacked bar | `DIM_STUDENT[student_status]` by institution |
| Institution comparison | Matrix | institution × applications, admitted, conversion % |

## Notes

The funnel is reconstructed from status snapshots, not from application
events — the source system does not emit stage transitions. This is a known
limitation, documented in the BRD.
