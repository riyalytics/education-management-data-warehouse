-- Fact: one row per book issue. Grain = library_transaction_id.
with t as (select * from {{ ref('stg_library_transactions') }}),
stu as (select student_id, student_sk from {{ ref('int_student_current') }}),
book as (select book_id, book_sk from {{ ref('dim_library_book') }}),
dates as (select date_sk, date_day from {{ ref('dim_date') }})

select
    t.library_transaction_id,
    stu.student_sk,
    book.book_sk,
    t.student_id,
    d_issue.date_sk                 as issue_date_sk,
    d_return.date_sk                as return_date_sk,
    t.is_returned,
    coalesce(t.overdue_days, 0)     as overdue_days,
    coalesce(t.fine_amount, 0)      as fine_amount,
    1                               as issue_count,
    iff(t.is_overdue, 1, 0)         as overdue_count
from t
left join stu    on t.student_id = stu.student_id
left join book   on t.book_id = book.book_id
left join dates d_issue on t.issue_date = d_issue.date_day
left join dates d_return on t.return_date = d_return.date_day
