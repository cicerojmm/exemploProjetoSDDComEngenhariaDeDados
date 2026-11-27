{{ config(materialized='table', catalog_name='orders_s3_tables') }}

-- Hipótese SPEC-001: contar apenas pedidos PAID, usando order_created_at
-- como referência trimestral e order_total como valor bruto da venda.
select
    date_trunc('quarter', order_created_at) as sales_quarter,
    count(*) as paid_order_count,
    sum(order_total) as gross_sales_amount
from {{ ref('fct_orders') }}
where order_status = 'PAID'
group by 1
