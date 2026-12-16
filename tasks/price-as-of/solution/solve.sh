#!/bin/bash
# Use the price that was valid on the day of the order: the last one that started
# on or before it. valid_to is no help, because some old prices were never closed.
set -euo pipefail

cat > /app/report.sql <<'SQL'
-- Units and revenue per month, at the price valid on the day of the order.
SELECT
  strftime(o.order_date, '%Y-%m') AS month,
  sum(o.quantity) AS units,
  sum(o.quantity * p.price) AS revenue
FROM order_lines o
ASOF JOIN price_list p
  ON p.sku = o.sku
 AND o.order_date >= p.valid_from
GROUP BY 1
ORDER BY 1;
SQL

bash /app/run_report.sh
