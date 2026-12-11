-- Power BI source: Dashboard 4 — Finance and Fee Management.
select
    institution_name,
    academic_year,
    total_due,
    total_collected,
    total_outstanding,
    total_scholarship,
    collection_rate_pct,
    transactions
from {{ ref('kpi_finance_summary') }}
