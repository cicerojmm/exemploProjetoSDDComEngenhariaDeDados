{{ config(materialized='table', catalog_name='orders_s3_tables') }}

select
    order_id,
    order_total,
    order_status,
    order_created_at,
    updated_at
from {{ ref('stg_orders') }}
