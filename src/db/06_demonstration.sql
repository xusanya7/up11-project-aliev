-- Каталог с диапазоном доступных вариантов и базовой ценой.
SELECT p.product_name, c.category_name, min(s.current_price) AS base_price,
       count(*) FILTER (WHERE s.available_quantity > 0) AS available_variants,
       sum(s.available_quantity) AS available_units
FROM public.products p
JOIN public.categories c USING (category_id)
JOIN public.stock_items s USING (product_id)
GROUP BY p.product_id, c.category_id
ORDER BY base_price, p.product_name;

-- Сумма заказа по сохранённой цене. Текущая цена не участвует в расчёте.
SELECT o.order_id, sum(i.quantity * i.unit_price) AS historical_total,
       count(*) FILTER (WHERE i.unit_price <> s.current_price) AS different_prices
FROM public.orders o
JOIN public.order_items i USING (order_id)
JOIN public.stock_items s USING (stock_item_id)
WHERE o.order_id = 3
GROUP BY o.order_id;
