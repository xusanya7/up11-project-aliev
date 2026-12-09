WITH added AS (
    INSERT INTO public.orders (user_id, order_date, status)
    SELECT min(user_id), CURRENT_DATE, 'imported' FROM public.orders
    RETURNING order_id
)
INSERT INTO public.order_items (order_id, stock_item_id, quantity, unit_price)
SELECT added.order_id, s.stock_item_id, 1, s.current_price
FROM added CROSS JOIN public.stock_items AS s
WHERE s.stock_item_id = 1;
