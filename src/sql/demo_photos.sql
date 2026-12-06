BEGIN;
UPDATE public.products SET image_name = 'DEMO_MISSING.png' WHERE product_id = 1;
UPDATE public.products SET image_name = NULL WHERE product_id = 2;
COMMIT;
