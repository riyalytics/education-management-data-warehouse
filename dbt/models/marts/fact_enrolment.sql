-- Fact: one row per course registration. Grain = enrolment_id.
-- Student attributes are resolved as of the enrolment date (SCD2 aware).
with e as (select * from {{ ref('stg_course_registrations') }}),

student_asof as (
    select e.enrolment_id, d.student_sk
    from e
    join {{ ref('dim_student') }} d
      on e.student_id = d.student_id
     and to_timestamp(e.enrolled_date) >= d.valid_from
     and (d.valid_to is null or to_timestamp(e.enrolled_date) < d.valid_to)
    qualify row_number() over (partition by e.enrolment_id order by d.valid_from desc) = 1
),

student_current as (
    select student_id, student_sk from {{ ref('int_student_current') }}
),

course as (select course_id, course_sk from {{ ref('dim_course') }}),
cls as (select class_id, class_sk from {{ ref('dim_class') }}),
dates as (select date_sk, date_day from {{ ref('dim_date') }})

select
    e.enrolment_id,
    coalesce(sa.student_sk, sc.student_sk)  as student_sk,
    e.student_id,
    c.course_sk,
    cl.class_sk,
    e.term_id,
    d.date_sk                               as enrolled_date_sk,
    e.academic_year,
    e.enrolment_status,
    e.credits,
    1                                       as enrolment_count,
    iff(e.is_active_enrolment, 1, 0)        as active_enrolment_count,
    iff(e.enrolment_status = 'DROPPED', 1, 0) as dropout_count,
    iff(e.enrolment_status = 'COMPLETED', e.credits, 0) as earned_credits
from e
left join student_asof sa  on e.enrolment_id = sa.enrolment_id
left join student_current sc on e.student_id = sc.student_id
left join course c         on e.course_id = c.course_id
left join cls cl           on e.class_id = cl.class_id
left join dates d          on e.enrolled_date = d.date_day
