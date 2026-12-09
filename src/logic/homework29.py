from contextlib import closing
from datetime import date

import psycopg2

from .discount import order_count
from .logic import apply_discount, validated_price


def calculate_price(product_id, base_price, today=None, **connection_options):
    """Return (final_price, discount_percent), or None on a rejected request."""
    try:
        if type(product_id) is not int or product_id <= 0:
            raise ValueError("ID товара должен быть положительным целым числом.")
        price = validated_price(base_price)
        with closing(psycopg2.connect(connect_timeout=5, **connection_options)) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT product_name FROM public.products WHERE product_id = %s",
                    (product_id,),
                )
                product = cursor.fetchone()
            if product is None:
                raise LookupError("Товар не найден.")
            count = order_count(connection, product_id, today or date.today())
        print(f"Товар — {product[0]}")
        return apply_discount(price, count), 25 if count == 0 else 0
    except (ValueError, LookupError) as error:
        print(f"Ошибка: {error}")
    except psycopg2.Error as error:
        print(f"Ошибка БД ({error.pgcode or 'подключение'}).")
    return None
