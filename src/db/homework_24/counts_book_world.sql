SELECT 'categories' AS relation, count(*) AS rows FROM book_world.categories
UNION ALL
SELECT 'variants' AS relation, count(*) AS rows FROM book_world.variants
UNION ALL
SELECT 'roles' AS relation, count(*) AS rows FROM book_world.roles
UNION ALL
SELECT 'products' AS relation, count(*) AS rows FROM book_world.products
UNION ALL
SELECT 'stock_items' AS relation, count(*) AS rows FROM book_world.stock_items
UNION ALL
SELECT 'users' AS relation, count(*) AS rows FROM book_world.users
UNION ALL
SELECT 'orders' AS relation, count(*) AS rows FROM book_world.orders
UNION ALL
SELECT 'order_items' AS relation, count(*) AS rows FROM book_world.order_items
ORDER BY relation;
