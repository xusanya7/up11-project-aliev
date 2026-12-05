-- version
SELECT version(), current_database(), current_schema();

-- tables
SELECT table_name, count(*) OVER () AS table_count
FROM information_schema.tables
WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
ORDER BY table_name;

-- columns
SELECT table_name, column_name, data_type, is_nullable, column_default,
       is_identity, character_maximum_length, numeric_precision, numeric_scale,
       count(*) OVER (PARTITION BY table_name) AS column_count
FROM information_schema.columns
WHERE table_schema = 'public'
ORDER BY table_name, ordinal_position;

-- counts
SELECT 'categories' AS table_name, count(*) AS row_count FROM public.categories
UNION ALL SELECT 'variants', count(*) FROM public.variants
UNION ALL SELECT 'roles', count(*) FROM public.roles
UNION ALL SELECT 'products', count(*) FROM public.products
UNION ALL SELECT 'stock_items', count(*) FROM public.stock_items
UNION ALL SELECT 'users', count(*) FROM public.users
UNION ALL SELECT 'orders', count(*) FROM public.orders
UNION ALL SELECT 'order_items', count(*) FROM public.order_items
ORDER BY table_name;

-- names
WITH names AS (
    SELECT 'table' AS object_type, table_name AS object_name
    FROM information_schema.tables WHERE table_schema = 'public'
    UNION ALL
    SELECT 'column', column_name
    FROM information_schema.columns WHERE table_schema = 'public'
    UNION ALL
    SELECT 'constraint', conname
    FROM pg_catalog.pg_constraint WHERE connamespace = 'public'::regnamespace
        AND contype IN ('p', 'u', 'f', 'c')
    UNION ALL
    SELECT 'index', indexname FROM pg_catalog.pg_indexes WHERE schemaname = 'public'
)
SELECT * FROM names WHERE object_name !~ '^[a-z][a-z0-9]*(_[a-z0-9]+)*$';

-- duplicates
SELECT product_name, manufacturer, count(*) AS duplicate_count
FROM public.products
GROUP BY product_name, manufacturer
HAVING count(*) > 1;

-- order totals
SELECT o.order_id, o.order_date, u.login, count(i.order_item_id) AS line_count,
       coalesce(sum(i.quantity * i.unit_price), 0) AS order_total
FROM public.orders AS o
JOIN public.users AS u ON u.user_id = o.user_id
LEFT JOIN public.order_items AS i ON i.order_id = o.order_id
GROUP BY o.order_id, u.login
ORDER BY o.order_id;

-- base prices
SELECT p.product_id, p.product_name, min(s.current_price) AS base_price
FROM public.products AS p
JOIN public.stock_items AS s USING (product_id)
GROUP BY p.product_id ORDER BY p.product_id;
