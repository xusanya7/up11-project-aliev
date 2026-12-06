SELECT n.nspname AS schema_name,
       count(*) FILTER (WHERE c.contype = 'p') AS pk,
       count(*) FILTER (WHERE c.contype = 'f') AS fk,
       count(*) FILTER (WHERE c.contype = 'c' AND c.convalidated) AS validated_checks
FROM pg_catalog.pg_constraint AS c
JOIN pg_catalog.pg_namespace AS n ON n.oid = c.connamespace
WHERE n.nspname IN ('mir_chasov', 'book_world', 'techno_world')
GROUP BY n.nspname ORDER BY n.nspname;

SELECT table_schema, count(*) AS tables
FROM information_schema.tables
WHERE table_schema IN ('mir_chasov', 'book_world', 'techno_world')
  AND table_type = 'BASE TABLE'
GROUP BY table_schema ORDER BY table_schema;

DO $verify$
BEGIN
    IF (SELECT count(*) FROM mir_chasov.categories) <> 1 THEN
        RAISE EXCEPTION 'Неожиданное число строк в mir_chasov.categories';
    END IF;
    IF (SELECT count(*) FROM mir_chasov.variants) <> 2 THEN
        RAISE EXCEPTION 'Неожиданное число строк в mir_chasov.variants';
    END IF;
    IF (SELECT count(*) FROM mir_chasov.roles) <> 1 THEN
        RAISE EXCEPTION 'Неожиданное число строк в mir_chasov.roles';
    END IF;
    IF (SELECT count(*) FROM mir_chasov.products) <> 3 THEN
        RAISE EXCEPTION 'Неожиданное число строк в mir_chasov.products';
    END IF;
    IF (SELECT count(*) FROM mir_chasov.stock_items) <> 4 THEN
        RAISE EXCEPTION 'Неожиданное число строк в mir_chasov.stock_items';
    END IF;
    IF (SELECT count(*) FROM mir_chasov.users) <> 1 THEN
        RAISE EXCEPTION 'Неожиданное число строк в mir_chasov.users';
    END IF;
    IF (SELECT count(*) FROM mir_chasov.orders) <> 1 THEN
        RAISE EXCEPTION 'Неожиданное число строк в mir_chasov.orders';
    END IF;
    IF (SELECT count(*) FROM mir_chasov.order_items) <> 2 THEN
        RAISE EXCEPTION 'Неожиданное число строк в mir_chasov.order_items';
    END IF;
    BEGIN
        UPDATE mir_chasov.stock_items SET available_quantity = -1 WHERE stock_item_id = 1;
        RAISE EXCEPTION 'CHECK не сработал';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'mir_chasov: CHECK принудительно проверен (23514)';
    END;
    BEGIN
        UPDATE mir_chasov.order_items SET stock_item_id = 99999 WHERE order_item_id = 1;
        RAISE EXCEPTION 'FK не сработал';
    EXCEPTION WHEN foreign_key_violation THEN
        RAISE NOTICE 'mir_chasov: FK принудительно проверен (23503)';
    END;
    IF (SELECT count(*) FROM book_world.categories) <> 1 THEN
        RAISE EXCEPTION 'Неожиданное число строк в book_world.categories';
    END IF;
    IF (SELECT count(*) FROM book_world.variants) <> 2 THEN
        RAISE EXCEPTION 'Неожиданное число строк в book_world.variants';
    END IF;
    IF (SELECT count(*) FROM book_world.roles) <> 1 THEN
        RAISE EXCEPTION 'Неожиданное число строк в book_world.roles';
    END IF;
    IF (SELECT count(*) FROM book_world.products) <> 3 THEN
        RAISE EXCEPTION 'Неожиданное число строк в book_world.products';
    END IF;
    IF (SELECT count(*) FROM book_world.stock_items) <> 4 THEN
        RAISE EXCEPTION 'Неожиданное число строк в book_world.stock_items';
    END IF;
    IF (SELECT count(*) FROM book_world.users) <> 1 THEN
        RAISE EXCEPTION 'Неожиданное число строк в book_world.users';
    END IF;
    IF (SELECT count(*) FROM book_world.orders) <> 1 THEN
        RAISE EXCEPTION 'Неожиданное число строк в book_world.orders';
    END IF;
    IF (SELECT count(*) FROM book_world.order_items) <> 2 THEN
        RAISE EXCEPTION 'Неожиданное число строк в book_world.order_items';
    END IF;
    BEGIN
        UPDATE book_world.stock_items SET available_quantity = -1 WHERE stock_item_id = 1;
        RAISE EXCEPTION 'CHECK не сработал';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'book_world: CHECK принудительно проверен (23514)';
    END;
    BEGIN
        UPDATE book_world.order_items SET stock_item_id = 99999 WHERE order_item_id = 1;
        RAISE EXCEPTION 'FK не сработал';
    EXCEPTION WHEN foreign_key_violation THEN
        RAISE NOTICE 'book_world: FK принудительно проверен (23503)';
    END;
    IF (SELECT count(*) FROM techno_world.categories) <> 1 THEN
        RAISE EXCEPTION 'Неожиданное число строк в techno_world.categories';
    END IF;
    IF (SELECT count(*) FROM techno_world.variants) <> 2 THEN
        RAISE EXCEPTION 'Неожиданное число строк в techno_world.variants';
    END IF;
    IF (SELECT count(*) FROM techno_world.roles) <> 1 THEN
        RAISE EXCEPTION 'Неожиданное число строк в techno_world.roles';
    END IF;
    IF (SELECT count(*) FROM techno_world.products) <> 3 THEN
        RAISE EXCEPTION 'Неожиданное число строк в techno_world.products';
    END IF;
    IF (SELECT count(*) FROM techno_world.stock_items) <> 4 THEN
        RAISE EXCEPTION 'Неожиданное число строк в techno_world.stock_items';
    END IF;
    IF (SELECT count(*) FROM techno_world.users) <> 1 THEN
        RAISE EXCEPTION 'Неожиданное число строк в techno_world.users';
    END IF;
    IF (SELECT count(*) FROM techno_world.orders) <> 1 THEN
        RAISE EXCEPTION 'Неожиданное число строк в techno_world.orders';
    END IF;
    IF (SELECT count(*) FROM techno_world.order_items) <> 2 THEN
        RAISE EXCEPTION 'Неожиданное число строк в techno_world.order_items';
    END IF;
    BEGIN
        UPDATE techno_world.stock_items SET available_quantity = -1 WHERE stock_item_id = 1;
        RAISE EXCEPTION 'CHECK не сработал';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'techno_world: CHECK принудительно проверен (23514)';
    END;
    BEGIN
        UPDATE techno_world.order_items SET stock_item_id = 99999 WHERE order_item_id = 1;
        RAISE EXCEPTION 'FK не сработал';
    EXCEPTION WHEN foreign_key_violation THEN
        RAISE NOTICE 'techno_world: FK принудительно проверен (23503)';
    END;
END;
$verify$;
