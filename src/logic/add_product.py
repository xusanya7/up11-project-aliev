import logging
from contextlib import closing

import psycopg2
from psycopg2 import errors

from .logic import validated_price


logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())


def add_product(name, price, category_id):
    try:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Название товара обязательно.")
        if type(category_id) is not int or category_id <= 0:
            raise ValueError("ID категории должен быть положительным целым числом.")
        amount = validated_price(price)
        with closing(psycopg2.connect(connect_timeout=5)) as connection:
            try:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """INSERT INTO public.products
                           (product_name, manufacturer, description, composition, category_id)
                           VALUES (%s, 'Учебный импорт', 'Проверка вставки', 'Учебный образец', %s)
                           RETURNING product_id""",
                        (name.strip(), category_id),
                    )
                    product_id = cursor.fetchone()[0]
                    cursor.execute(
                        """INSERT INTO public.stock_items
                           (product_id, variant_id, available_quantity, current_price)
                           VALUES (%s, (SELECT min(variant_id) FROM public.variants), 0, %s)""",
                        (product_id, amount),
                    )
                connection.commit()
            except psycopg2.Error:
                connection.rollback()
                raise
        return product_id
    except ValueError as error:
        logger.warning("add_product: %s", error)
        print(f"Ошибка: {error}")
    except errors.ForeignKeyViolation:
        logger.warning("add_product: категория не найдена [23503]")
        print("Ошибка БД (23503). Указанная категория отсутствует.")
    except psycopg2.Error as error:
        logger.error("add_product: %s [%s]", type(error).__name__, error.pgcode or "подключение")
        print(f"Ошибка БД ({error.pgcode or 'подключение'}). Товар не добавлен.")
    return None
