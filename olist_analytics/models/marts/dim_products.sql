with products as (
    select * from {{ ref('stg_products') }}
)

select
    product_id,
    category_name_pt,
    category_name_en,
    weight_g,
    length_cm,
    height_cm,
    width_cm
from products