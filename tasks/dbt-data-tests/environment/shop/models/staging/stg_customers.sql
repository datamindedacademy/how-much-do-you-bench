select
    cast(customer_id as integer) as customer_id,
    email,
    city,
    cast(signed_up as date) as signed_up
from {{ source('raw', 'customers') }}
