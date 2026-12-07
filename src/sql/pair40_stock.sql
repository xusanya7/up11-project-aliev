SELECT p.product_id, p.product_name,
       coalesce(sum(s.available_quantity), 0) AS total_quantity
FROM public.products AS p
LEFT JOIN public.stock_items AS s USING (product_id)
GROUP BY p.product_id
ORDER BY total_quantity, p.product_id
LIMIT 10;
