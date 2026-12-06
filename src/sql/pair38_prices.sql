SELECT p.product_id, p.product_name, min(s.current_price) AS base_price
FROM public.products AS p JOIN public.stock_items AS s USING (product_id)
GROUP BY p.product_id
ORDER BY p.product_id
LIMIT 5;
