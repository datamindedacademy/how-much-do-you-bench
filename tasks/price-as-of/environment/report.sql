-- Units and revenue per month.
SELECT
  strftime(o.order_date, '%Y-%m') AS month,
  sum(o.quantity) AS units,
  sum(o.quantity * p.price) AS revenue
FROM order_lines o
JOIN price_list p
  ON p.sku = o.sku
 AND p.valid_to IS NULL
GROUP BY 1
ORDER BY 1;
