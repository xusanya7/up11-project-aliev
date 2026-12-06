import logging
from datetime import date

import psycopg2

from .add_product import add_product
from .logic import apply_discount, validated_price


logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())


ORDERS_SQL = """
SELECT p.product_id, COUNT(DISTINCT o.order_id) AS order_count
FROM public.products AS p
LEFT JOIN public.stock_items AS s USING (product_id)
LEFT JOIN public.order_items AS i USING (stock_item_id)
LEFT JOIN public.orders AS o
    ON o.order_id = i.order_id
   AND o.status <> 'cancelled'
   AND o.order_date BETWEEN %s::date - INTERVAL '1 month' AND %s::date
WHERE p.product_id = %s
GROUP BY p.product_id;
"""

PRODUCTS_SQL = """
SELECT p.product_id, p.product_name, MIN(s.current_price) AS price
FROM public.products AS p JOIN public.stock_items AS s USING (product_id)
GROUP BY p.product_id ORDER BY p.product_id;
"""


def order_count(connection, product_id, today):
    with connection.cursor() as cursor:
        cursor.execute(ORDERS_SQL, (today, today, product_id))
        record = cursor.fetchone()
        if record is None:
            raise LookupError("Нет результата. Товар не найден.")
        return record[1]


def calculate_price(product_id, base_price, today=None, **connection_options):
    connection = None
    try:
        if type(product_id) is not int or product_id <= 0:
            raise ValueError("ID товара должен быть положительным целым числом.")
        amount = validated_price(base_price)
        connection = psycopg2.connect(connect_timeout=5, **connection_options)
        count = order_count(connection, product_id, today or date.today())
        return apply_discount(amount, count)
    except (ValueError, LookupError) as error:
        logger.warning("calculate_price: %s", error)
        print(f"Ошибка: {error}")
    except psycopg2.Error as error:
        code = error.pgcode
        logger.error("calculate_price: %s [%s]", type(error).__name__, code or "подключение")
        print(f"Ошибка БД ({code})." if code else "Ошибка БД. Проверьте параметры подключения.")
    finally:
        if connection is not None:
            connection.close()
    return None


def calculate_price_fishing(item_id, base_price, today=None):
    return calculate_price(item_id, base_price, today=today)


if __name__ == "__main__":
    print("Товар 1, базовая цена 1000:", calculate_price(1, 1000))
