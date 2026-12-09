WITH purchased AS (
    SELECT DISTINCT s.product_id
    FROM public.order_items AS i
    JOIN public.stock_items AS s USING (stock_item_id)
    JOIN public.orders AS o USING (order_id)
    WHERE o.status <> 'cancelled'
      AND o.order_date BETWEEN CURRENT_DATE - INTERVAL '1 month' AND CURRENT_DATE
)
SELECT count(*) AS models,
       count(*) FILTER (WHERE purchased.product_id IS NULL) AS discount_over_15,
       count(*) FILTER (WHERE purchased.product_id IS NOT NULL) AS discount_at_most_15
FROM public.products AS p
LEFT JOIN purchased USING (product_id)
WHERE EXISTS (SELECT 1 FROM public.stock_items AS s WHERE s.product_id = p.product_id);
