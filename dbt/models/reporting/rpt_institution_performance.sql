-- Power BI source: Dashboard 1 — Institutional Management.
select
    i.institution_name,
    i.institution_type,
    i.state,
    count(distinct c.campus_id)                 as campuses,
    count(distinct s.student_id)                as students,
    count(distinct f.faculty_id)                as faculty
from {{ ref('dim_institution') }} i
left join {{ ref('dim_campus') }} c      on i.institution_id = c.institution_id
left join {{ ref('int_student_current') }} s on i.institution_id = s.institution_id
left join {{ ref('dim_faculty') }} f     on i.institution_id = f.institution_id
group by 1, 2, 3
