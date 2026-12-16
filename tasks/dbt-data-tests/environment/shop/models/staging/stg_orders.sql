select
    cast(order_id as integer) as order_id,
    cast(customer_id as integer) as customer_id,
    cast(ordered_on as date) as ordered_on,
    status,
    cast(amount as decimal(12, 2)) as amount
from {{ source('raw', 'orders') }}
