# Dashboard 5 — Faculty and Operations

![mockup](../screenshots/dashboard_5_faculty_operations.png)

**Purpose:** workforce and campus-operations view — teaching load, attendance,
placements and the utilisation of hostel, transport and inventory.

## KPI cards

| KPI | DAX measure |
|---|---|
| Total employees | `Total Employees` |
| Faculty strength | `Faculty Strength` |
| Faculty attendance | `Faculty Attendance %` |
| Student-to-faculty ratio | `Student to Faculty Ratio` |
| Placement rate | `DIVIDE(SUM(FACT_PLACEMENTS[offer_count]), COUNTROWS(FACT_PLACEMENTS))` |
| Inventory utilisation | `Inventory Utilisation %` |

## Visuals

| Visual | Type | Fields |
|---|---|---|
| Department-wise faculty | Bar | `DIM_DEPARTMENT` × headcount |
| Faculty attendance | Line | month × `Faculty Attendance %` |
| Placement outcomes | Bar + table | institution × placement %, median package |
| Hostel occupancy | Gauge | `Hostel Occupancy %` |
| Transport usage | Map / bar | `route_code` × active allocations |
| Inventory status | Table | items below reorder level |

## Notes

Placement rate is offers ÷ applications, not offers ÷ students — a student
can apply to many companies, and the BI layer must respect that grain.
