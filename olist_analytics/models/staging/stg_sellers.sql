with source as (
    select * from {{ source('olist_raw', 'olist_sellers_dataset') }}
),

renamed as (
    select
        seller_id,
        cast(seller_zip_code_prefix as varchar) as zip_code_prefix,
        seller_city as city,
        seller_state as state
    from source
)

select * from renamed