with items as (
    select * from {{ ref('stg_order_items') }}
),

orders as (
    select
        order_id,
        customer_id,
        order_status,
        ordered_at,
        cast(ordered_at as date) as order_date
    from {{ ref('stg_orders') }}
)

select
    i.order_id || '-' || cast(i.order_item_id as varchar) as order_item_sk,
    i.order_id,
    i.order_item_id,
    o.customer_id,
    i.product_id,
    i.seller_id,
    o.order_status,
    o.ordered_at,
    o.order_date,
    i.shipping_limit_at,
    i.price,
    i.freight_value,
    (i.price + i.freight_value) as total_item_value
from items i
inner join orders o
    on i.order_id = o.order_id