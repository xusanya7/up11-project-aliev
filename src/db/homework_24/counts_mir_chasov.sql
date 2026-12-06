SELECT 'categories' AS relation, count(*) AS rows FROM mir_chasov.categories
UNION ALL
SELECT 'variants' AS relation, count(*) AS rows FROM mir_chasov.variants
UNION ALL
SELECT 'roles' AS relation, count(*) AS rows FROM mir_chasov.roles
UNION ALL
SELECT 'products' AS relation, count(*) AS rows FROM mir_chasov.products
UNION ALL
SELECT 'stock_items' AS relation, count(*) AS rows FROM mir_chasov.stock_items
UNION ALL
SELECT 'users' AS relation, count(*) AS rows FROM mir_chasov.users
UNION ALL
SELECT 'orders' AS relation, count(*) AS rows FROM mir_chasov.orders
UNION ALL
SELECT 'order_items' AS relation, count(*) AS rows FROM mir_chasov.order_items
ORDER BY relation;
