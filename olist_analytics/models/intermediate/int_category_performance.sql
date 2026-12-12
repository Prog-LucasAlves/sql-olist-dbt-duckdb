select
    coalesce(p.category_name_pt, 'sem_categoria') as category_name_pt,
    count(distinct i.order_id) as total_orders,
    count(*) as total_items,
    count(distinct i.seller_id) as active_sellers,
    sum(i.price) as products_revenue,
    sum(i.freight_value) as freight_revenue,
    avg(i.price) as avg_price,
    (sum(i.freight_value) / nullif(sum(i.total_item_value), 0)) * 100 as freight_share_pct,
    avg(o.delivery_time_days) as avg_delivery_days,
    avg(case when o.is_delayed then 1.0 else 0.0 end) * 100 as delay_rate_pct,
    avg(o.avg_review_score) as avg_review_score
from {{ ref('fct_order_items') }} i
left join {{ ref('dim_products') }} p
    on i.product_id = p.product_id
inner join {{ ref('fct_orders') }} o
    on i.order_id = o.order_id
where i.order_status = 'delivered'
group by 1