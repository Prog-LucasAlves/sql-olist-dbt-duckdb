with payments as (
    select * from {{ ref('stg_payments') }}
),

aggregated as (
    select
        order_id,
        sum(payment_value) as total_payment_value,
        max(payment_installments) as max_installments,
        count(*) as payment_methods_count,
        -- Meio de pagamento com maior valor no pedido
        arg_max(payment_type, payment_value) as primary_payment_type
    from payments
    group by order_id
)

select * from aggregated