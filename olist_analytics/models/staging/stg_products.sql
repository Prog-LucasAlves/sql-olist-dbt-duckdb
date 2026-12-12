with products as (
    select * from {{ source('olist_raw', 'olist_products_dataset') }}
),

translations as (
    select * from {{ source('olist_raw', 'product_category_name_translation') }}
),

joined as (
    select
        p.product_id,
        coalesce(p.product_category_name, 'sem_categoria') as category_name_pt,
        coalesce(t.product_category_name_english, 'uncategorized') as category_name_en,
        cast(p.product_weight_g as integer) as weight_g,
        cast(p.product_length_cm as integer) as length_cm,
        cast(p.product_height_cm as integer) as height_cm,
        cast(p.product_width_cm as integer) as width_cm
    from products p
    left join translations t
        on p.product_category_name = t.product_category_name
)

select * from joined