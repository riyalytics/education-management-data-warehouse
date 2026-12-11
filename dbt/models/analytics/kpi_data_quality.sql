-- KPI: live data-quality scorecard, computed from the facts themselves.
select 'negative_fee_amounts'   as check_name, sum(negative_amount_flag) as failures,
       'fact_fee_transactions'  as source_model from {{ ref('fact_fee_transactions') }}
union all
select 'overpayments',          sum(overpayment_flag), 'fact_fee_transactions'
       from {{ ref('fact_fee_transactions') }}
union all
select 'invalid_exam_scores',   sum(1 - is_valid_score), 'fact_exam_results'
       from {{ ref('fact_exam_results') }}
union all
select 'attendance_unknown_status', sum(unknown_status_count), 'fact_attendance'
       from {{ ref('fact_attendance') }}
union all
select 'orphan_student_in_facts', sum(iff(student_sk is null, 1, 0)), 'fact_enrolment'
       from {{ ref('fact_enrolment') }}
