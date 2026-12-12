with orders_enriched as (
    select * from {{ ref('int_orders_enriched') }}
)

select
    order_id,
    customer_id,
    order_status,
    ordered_at,
    cast(ordered_at as date) as order_date,
    approved_at,
    shipped_at,
    delivered_at,
    estimated_delivery_at,
    total_items,
    total_products_value,
    total_freight_value,
    total_order_value,
    total_payment_value,
    primary_payment_type,
    max_installments,
    delivery_time_days,
    estimated_time_days,
    delivery_delay_days,
    is_delayed,
    avg_review_score
from orders_enriched