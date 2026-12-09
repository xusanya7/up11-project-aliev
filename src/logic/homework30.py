import argparse
import logging
from contextlib import closing
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import psycopg2

from .logic import validated_price


logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())


def update_price(product_id, new_price, **connection_options):
    """Set the model's minimum price, keeping the proportion between variant prices."""
    try:
        if type(product_id) is not int or product_id <= 0:
            raise ValueError("ID товара должен быть положительным целым числом.")
        target = validated_price(new_price)
        with closing(psycopg2.connect(connect_timeout=5, **connection_options)) as connection:
            with connection, connection.cursor() as cursor:
                cursor.execute(
                    """SELECT stock_item_id, current_price
                       FROM public.stock_items WHERE product_id = %s
                       ORDER BY stock_item_id FOR UPDATE""",
                    (product_id,),
                )
                offers = cursor.fetchall()
                if not offers:
                    raise LookupError("Товар или его исполнения не найдены.")
                minimum = min(price for _, price in offers)
                updates = [
                    ((price * target / minimum).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), key)
                    for key, price in offers
                ]
                cursor.executemany(
                    "UPDATE public.stock_items SET current_price = %s WHERE stock_item_id = %s",
                    updates,
                )
        return len(updates)
    except (ValueError, LookupError) as error:
        logger.warning("update_price: %s", error)
        print(f"Ошибка: {error}")
    except psycopg2.Error as error:
        status = error.pgcode or "подключение"
        logger.error("update_price: %s [%s]", type(error).__name__, status)
        print(f"Ошибка БД ({status}).")
    return None


def configure_file_logging(path):
    handler = logging.FileHandler(path, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    application_logger = logging.getLogger("src.logic")
    application_logger.setLevel(logging.WARNING)
    application_logger.addHandler(handler)
    return handler


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Изменить базовую цену модели")
    parser.add_argument("product_id", type=int)
    parser.add_argument("new_price", type=Decimal)
    parser.add_argument("--log-file", type=Path, default=Path("price-errors.log"))
    args = parser.parse_args()
    configure_file_logging(args.log_file)
    changed = update_price(args.product_id, args.new_price)
    if changed is None:
        raise SystemExit(1)
    print(f"Изменено складских позиций: {changed}")
