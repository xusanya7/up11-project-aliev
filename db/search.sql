SELECT p.product_id, p.product_name, c.category_name
FROM public.products AS p
JOIN public.categories AS c USING (category_id)
WHERE c.category_name = 'Поплавки'
  AND p.product_name COLLATE "unicode" ILIKE '%поплавок%'
ORDER BY p.product_id;
