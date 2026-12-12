with seller_orders as (
    select
        i.seller_id,
        s.state as seller_state,
        s.city as seller_city,
        i.order_id,
        i.price,
        i.freight_value,
        i.total_item_value,
        o.delivery_time_days,
        o.is_delayed,
        o.avg_review_score
    from {{ ref('fct_order_items') }} i
    inner join {{ ref('dim_sellers') }} s
        on i.seller_id = s.seller_id
    inner join {{ ref('fct_orders') }} o
        on i.order_id = o.order_id
    where i.order_status = 'delivered'
)

select
    seller_id,
    any_value(seller_state) as seller_state,
    any_value(seller_city) as seller_city,
    count(distinct order_id) as total_orders,
    count(*) as total_items,
    sum(price) as products_revenue,
    sum(freight_value) as freight_revenue,
    sum(total_item_value) as gross_revenue,
    avg(price) as avg_item_price,
    avg(delivery_time_days) as avg_delivery_days,
    avg(case when is_delayed then 1.0 else 0.0 end) * 100 as delay_rate_pct,
    avg(avg_review_score) as avg_review_score
from seller_orders
group by 1