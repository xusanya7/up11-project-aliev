WITH monthly_orders AS (
    SELECT s.product_id, count(DISTINCT o.order_id) AS recent_orders
    FROM public.stock_items AS s
    JOIN public.order_items AS i USING (stock_item_id)
    JOIN public.orders AS o USING (order_id)
    WHERE o.status <> 'cancelled'
      AND o.order_date BETWEEN CURRENT_DATE - INTERVAL '1 month' AND CURRENT_DATE
    GROUP BY s.product_id
)
SELECT p.product_id, p.product_name, min(s.current_price) AS base_price,
       coalesce(sum(s.available_quantity), 0) AS total_quantity,
       coalesce(m.recent_orders, 0) AS recent_orders
FROM public.products AS p
LEFT JOIN public.stock_items AS s USING (product_id)
LEFT JOIN monthly_orders AS m ON m.product_id = p.product_id
WHERE p.product_id IN (1, 2, 31)
GROUP BY p.product_id, m.recent_orders
ORDER BY p.product_id;
