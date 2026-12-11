-- Conformed date dimension. Generated spine; no dependency on source data.
-- Role-played across every fact (enrolled_date, exam_date, transaction_date...).
with bounds as (
    select '{{ var("date_spine_start") }}'::date as start_date,
           '{{ var("date_spine_end") }}'::date   as end_date
),

spine_raw as (
    select dateadd('day', seq4(), b.start_date) as date_day, b.end_date
    from bounds b, table(generator(rowcount => 4000))
),

spine as (
    select date_day from spine_raw where date_day <= end_date
)

select
    to_number(to_char(date_day, 'YYYYMMDD'))        as date_sk,
    date_day,
    year(date_day)                                  as year,
    quarter(date_day)                               as quarter,
    month(date_day)                                 as month,
    monthname(date_day)                             as month_name,
    weekofyear(date_day)                            as week_of_year,
    dayofweek(date_day)                             as day_of_week,
    dayname(date_day)                               as day_name,
    (dayofweek(date_day) in (0, 6))                 as is_weekend,
    concat(year(date_day), '-Q', quarter(date_day)) as year_quarter,
    concat(year(date_day), '-', lpad(month(date_day), 2, '0')) as year_month
from spine
