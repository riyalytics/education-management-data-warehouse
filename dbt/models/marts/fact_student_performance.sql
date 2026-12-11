-- Fact: one row per student per term. Grain = (student_id, term_id).
-- Derived from enrolment, exam results and attendance so the performance
-- question can be answered without fanning out three facts together.
with enrol as (
    select student_id, student_sk, term_id,
           count(*) as courses,
           sum(credits) as credits_registered,
           sum(earned_credits) as credits_earned
    from {{ ref('fact_enrolment') }}
    group by 1, 2, 3
),

exams as (
    select student_id, term_id,
           avg(score_pct) as avg_score_pct,
           avg(grade_points) as avg_grade_points,
           sum(pass_count) as exams_passed,
           sum(exam_count) as exams_taken
    from {{ ref('fact_exam_results') }}
    where is_valid_score = 1
    group by 1, 2
),

att as (
    select student_id, term_id,
           avg(present_count) as attendance_rate,
           sum(session_count) as sessions
    from {{ ref('fact_attendance') }}
    group by 1, 2
),

terms as (select term_id, academic_year from {{ ref('stg_terms') }})

select
    e.student_id,
    e.student_sk,
    e.term_id,
    t.academic_year,
    e.courses,
    e.credits_registered,
    coalesce(e.credits_earned, 0)                       as credits_earned,
    round(x.avg_score_pct, 2)                           as avg_score_pct,
    round(x.avg_grade_points, 2)                        as gpa,
    coalesce(x.exams_passed, 0)                         as exams_passed,
    coalesce(x.exams_taken, 0)                          as exams_taken,
    round(a.attendance_rate * 100, 2)                   as attendance_pct,
    coalesce(a.sessions, 0)                             as sessions_attended_total,
    case
        when x.avg_score_pct is null then 'NO_EXAM'
        when x.avg_score_pct >= 60 then 'PASS'
        else 'AT_RISK'
    end                                                 as performance_band
from enrol e
left join exams x on e.student_id = x.student_id and e.term_id = x.term_id
left join att   a on e.student_id = a.student_id and e.term_id = a.term_id
left join terms t on e.term_id = t.term_id
