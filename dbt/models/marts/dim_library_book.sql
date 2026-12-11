with b as (select * from {{ ref('stg_library_books') }})
select
    md5(book_id)    as book_sk,
    book_id,
    category,
    title,
    author,
    isbn,
    campus_id,
    total_copies,
    published_year
from b
