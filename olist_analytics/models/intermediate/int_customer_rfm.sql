with base as (
    select
        c.customer_unique_id,
        c.state,
        c.city,
        o.order_id,
        o.order_date,
        o.total_order_value,
        o.avg_review_score
    from {{ ref('fct_orders') }} o
    inner join {{ ref('dim_customers') }} c
        on o.customer_id = c.customer_id
    where o.order_status = 'delivered'
),

max_ref as (
    select max(order_date) as ref_date from base
),

agg as (
    select
        b.customer_unique_id,
        any_value(b.state) as state,
        any_value(b.city) as city,
        count(distinct b.order_id) as frequency,
        sum(b.total_order_value) as monetary,
        avg(b.total_order_value) as avg_ticket,
        avg(b.avg_review_score) as avg_review_score,
        min(b.order_date) as first_order_date,
        max(b.order_date) as last_order_date,
        date_diff('day', max(b.order_date), (select ref_date from max_ref)) as recency_days
    from base b
    group by 1
),

scored as (
    select
        *,
        ntile(4) over (order by recency_days desc) as r_score,
        case
            when frequency >= 3 then 4
            when frequency = 2 then 3
            else 1
        end as f_score,
        ntile(4) over (order by monetary asc) as m_score
    from agg
)

select
    *,
    case
        when frequency >= 2 and m_score >= 3 then 'Campeões / Recorrentes'
        when r_score >= 3 and m_score >= 3 then 'Alto Valor Recente'
        when r_score >= 3 and m_score <= 2 then 'Novos / Potenciais'
        when r_score <= 2 and m_score >= 3 then 'Em Risco (Alto Valor)'
        else 'Hibernando'
    end as rfm_segment
from scored