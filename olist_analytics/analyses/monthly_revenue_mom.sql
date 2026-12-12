with monthly as (
    select
        date_trunc('month', order_date) as revenue_month,
        count(distinct order_id) as total_orders,
        sum(total_order_value) as total_revenue,
        round(avg(total_order_value), 2) as avg_ticket
    from {{ ref('fct_orders') }}
    where order_status = 'delivered'
    group by 1
)

select
    revenue_month,
    total_orders,
    total_revenue,
    avg_ticket,
    lag(total_revenue) over (order by revenue_month) as prev_month_revenue,
    round(
        (total_revenue - lag(total_revenue) over (order by revenue_month))
        / nullif(lag(total_revenue) over (order by revenue_month), 0) * 100,
        2
    ) as mom_growth_pct
from monthly
order by revenue_month