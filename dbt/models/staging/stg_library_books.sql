-- Staging: library_books
-- Typed, deduplicated, one row per business key. No business logic beyond
-- obvious derivations; everything else belongs in the core layer.
with source as (

    select * from {{ source('raw', 'library_books') }}

),

deduplicated as (

    select *
    from source
    qualify row_number() over (
        partition by book_id
        order by _loaded_at desc
    ) = 1

)

select
    book_id,
    category,
    title,
    author,
    isbn,
    campus_id,
    total_copies,
    published_year,
    _load_batch_id,
    _loaded_at
from deduplicated
