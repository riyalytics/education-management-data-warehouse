# Dashboard 4 — Finance and Fee Management

![mockup](../screenshots/dashboard_4_finance.png)

**Purpose:** track collection against demand, surface the debtors list and
show how much financial aid is being used.

## KPI cards

| KPI | DAX measure |
|---|---|
| Total fee collection | `Total Fee Collected` |
| Outstanding fees | `Total Outstanding` |
| Collection percentage | `Collection Percentage %` |
| Total refunds | `Total Refunds` |
| Scholarship amount | `Scholarship Amount` |
| Digital share | `Digital Payment Share %` |

## Visuals

| Visual | Type | Fields |
|---|---|---|
| Monthly collections | Column + running total line | `DIM_DATE[year_month]` |
| Fee category analysis | Stacked bar | `DIM_FEE_TYPE[fee_type]` |
| Payment mode analysis | Donut | `DIM_PAYMENT_METHOD[payment_mode]` |
| Institution-wise revenue | Bar | `DIM_INSTITUTION` × collected |
| Debtors | Table | student, due, paid, outstanding (> 0 filter) |

## Notes

Sign convention: charges are positive, payments and scholarships negative in
the ledger and normalised into positive measures here. A payment recorded
with a positive amount is a defect and is excluded from collection maths but
counted on the data-quality page.
