#!/bin/bash
# One test per rule in the descriptions.
set -euo pipefail
cd /app/shop

python - <<'PY'
from pathlib import Path

path = Path("models/schema.yml")
text = path.read_text()
for line, tests in {
    "No two customers share one.": "[unique, not_null]",
    "Always filled in.": "[unique, not_null]",
    "Always one that is in stg_customers.": """
          - not_null
          - relationships:
              to: ref('stg_customers')
              field: customer_id""",
    "returned or cancelled.": """
          - not_null
          - accepted_values:
              values: [placed, shipped, delivered, returned, cancelled]""",
}.items():
    assert text.count(line) == 1
    text = text.replace(line, f"{line}\n        data_tests: {tests}")
path.write_text(text)
PY

mkdir -p tests
cat > tests/amount_not_negative.sql <<'SQL'
select * from {{ ref('stg_orders') }} where amount < 0
SQL

cat > tests/no_day_without_orders.sql <<'SQL'
select ordered_on, next_day
from (
    select ordered_on, lead(ordered_on) over (order by ordered_on) as next_day
    from (select distinct ordered_on from {{ ref('stg_orders') }})
)
where next_day > ordered_on + 1
SQL

dbt build
