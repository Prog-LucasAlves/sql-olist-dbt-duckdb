with orders as (
    select * from {{ ref('stg_orders') }}
),

order_items_agg as (
    select
        order_id,
        count(*) as total_items,
        sum(price) as total_products_value,
        sum(freight_value) as total_freight_value,
        sum(price + freight_value) as total_order_value
    from {{ ref('stg_order_items') }}
    group by order_id
),

payments as (
    select * from {{ ref('int_order_payments_agg') }}
),

reviews_agg as (
    select
        order_id,
        avg(review_score) as avg_review_score,
        count(*) as reviews_count
    from {{ ref('stg_reviews') }}
    group by order_id
),

enriched as (
    select
        o.order_id,
        o.customer_id,
        o.order_status,
        o.ordered_at,
        o.approved_at,
        o.shipped_at,
        o.delivered_at,
        o.estimated_delivery_at,

        -- Métricas financeiras
        coalesce(i.total_items, 0) as total_items,
        coalesce(i.total_products_value, 0) as total_products_value,
        coalesce(i.total_freight_value, 0) as total_freight_value,
        coalesce(i.total_order_value, 0) as total_order_value,
        coalesce(p.total_payment_value, 0) as total_payment_value,
        p.primary_payment_type,
        p.max_installments,

        -- Métricas de logística (SLA)
        date_diff('day', o.ordered_at, o.delivered_at) as delivery_time_days,
        date_diff('day', o.ordered_at, o.estimated_delivery_at) as estimated_time_days,
        date_diff('day', o.estimated_delivery_at, o.delivered_at) as delivery_delay_days,
        case
            when o.delivered_at is null then null
            when o.delivered_at > o.estimated_delivery_at then true
            else false
        end as is_delayed,

        -- Satisfação
        r.avg_review_score
    from orders o
    left join order_items_agg i on o.order_id = i.order_id
    left join payments p on o.order_id = p.order_id
    left join reviews_agg r on o.order_id = r.order_id
)

select * from enriched