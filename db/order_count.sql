SELECT p.product_id, COUNT(DISTINCT o.order_id) AS order_count
FROM public.products AS p
LEFT JOIN public.stock_items AS s USING (product_id)
LEFT JOIN public.order_items AS i USING (stock_item_id)
LEFT JOIN public.orders AS o
  ON o.order_id = i.order_id AND o.status <> 'cancelled'
 AND o.order_date BETWEEN CURRENT_DATE - INTERVAL '1 month' AND CURRENT_DATE
WHERE p.product_id = 1
GROUP BY p.product_id;
