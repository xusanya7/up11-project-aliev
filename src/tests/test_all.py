from contextlib import closing

import psycopg2

from src.logic.discount import PRODUCTS_SQL, calculate_price


if __name__ == "__main__":
    with closing(psycopg2.connect(connect_timeout=5)) as connection:
        with connection.cursor() as cursor:
            cursor.execute(PRODUCTS_SQL)
            products = cursor.fetchall()
    print("ID | Название | Цена | Цена по правилу 25%")
    for product_id, name, price in products:
        result = calculate_price(product_id, price)
        if result is None:
            raise SystemExit(1)
        print(f"{product_id:02} | {name} | {price:.2f} | {result:.2f}")
    print(f"Проверено моделей: {len(products)}")
