select
    c.state,
    count(distinct f.order_id) as delivered_orders,
    round(avg(f.delivery_time_days), 1) as avg_delivery_days,
    round(avg(case when f.is_delayed then 1.0 else 0.0 end) * 100, 2) as delay_rate_pct,
    round(avg(f.avg_review_score), 2) as avg_review_score
from {{ ref('fct_orders') }} f
inner join {{ ref('dim_customers') }} c
    on f.customer_id = c.customer_id
where f.order_status = 'delivered'
group by c.state
order by delay_rate_pct desc