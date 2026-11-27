{{ config(materialized='table', catalog_name='orders_s3_tables') }}

-- A tabela de entrada é normalizada pelo job Glue e registrada no S3 Tables.
select
    cast(order_id as varchar) as order_id,
    cast(order_total as decimal(12, 2)) as order_total,
    upper(order_status) as order_status,
    cast(order_created_at as timestamp) as order_created_at,
    cast(updated_at as timestamp) as updated_at,
    is_deleted
from {{ source('landing', 'orders') }}
where is_deleted = false
