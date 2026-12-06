import os
import sys
from contextlib import closing
from datetime import date
from decimal import Decimal

import psycopg2

from src.logic.logic import authorize_login, check_login, check_order, stock_label
from src.logic.discount import add_product, calculate_price, calculate_price_fishing, order_count


def connection():
    with closing(psycopg2.connect(connect_timeout=5)) as db, db.cursor() as cursor:
        cursor.execute("SELECT current_database(), current_setting('server_version'), current_schema()")
        database, version, schema = cursor.fetchone()
        print(f"Подключение через psycopg2 успешно\nPostgreSQL {version}\nБаза: {database}\nСхема: {schema}")


def price():
    with closing(psycopg2.connect(connect_timeout=5)) as db:
        for item, expected in ((1, Decimal("1000.00")), (2, Decimal("750.00"))):
            count = order_count(db, item, date.today())
            actual = calculate_price(item, 1000)
            assert actual == expected
            print(f"Товар {item}: заказов за месяц {count}, цена 1000.00 → {actual:.2f} ₽")


def wrong_password(detailed=False):
    options = dict(user="up11_auth_negative_test", password="deliberately-invalid")
    try:
        with closing(psycopg2.connect(connect_timeout=5, **options)):
            raise AssertionError("Сервер принял заведомо неверный пароль")
    except psycopg2.OperationalError as error:
        detail = str(error).lower()
        assert "password authentication failed" in detail or "аутентификац" in detail
        if detailed:
            print(f"{type(error).__name__}: PostgreSQL отклонил пароль")
    result = calculate_price(1, 1000, **options)
    assert result is None
    print(f"calculate_price вернула {result}. Проверка завершена штатно.")


def types():
    for product_id, price in (("abc", 1000), (1, "abc"), (1, -100), (1, None)):
        print(f"calculate_price({product_id!r}, {price!r})")
        assert calculate_price(product_id, price) is None
    print("4 из 4 некорректных вызовов вернули None.")


def no_row():
    with closing(psycopg2.connect(connect_timeout=5)) as db, db.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM public.products WHERE product_id = %s", (99999,))
        counted = cursor.fetchone()
        cursor.execute("SELECT product_name FROM public.products WHERE product_id = %s", (99999,))
        selected = cursor.fetchone()
    assert counted == (0,) and selected is None
    print(f"ID 99999. SELECT COUNT(*) → {counted!r}")
    print(f"ID 99999. SELECT product_name → {selected!r}")
    assert calculate_price(99999, 1000) is None
    print("Проверка завершена штатно.")


def insert():
    assert os.environ.get("PGDATABASE") == "mir_rybalki_lab_28_30"
    name = "Удилище для проверки INSERT"
    for label, args in (
        ("Пустое название", ("", 1000, 1)),
        ("Отрицательная цена", (name, -100, 1)),
        ("Категория 99999", (name, 1000, 99999)),
    ):
        print(label)
        assert add_product(*args) is None
    print("Корректные данные")
    product_id = add_product(name, 1000, 1)
    with closing(psycopg2.connect(connect_timeout=5)) as db, db.cursor() as cursor:
        cursor.execute(
            """SELECT product_name, current_price, available_quantity
               FROM public.products JOIN public.stock_items USING (product_id)
               WHERE product_id = %s""", (product_id,)
        )
        assert cursor.fetchone() == (name, Decimal("1000.00"), 0)
    print(f"Товар и складская позиция сохранены. ID {product_id}, цена 1000.00, остаток 0.")


def theme(detailed=False):
    print("Мир рыбалки · функция calculate_price_fishing")
    expected = Decimal("750.00")
    actual = calculate_price_fishing(2, 1000)
    assert actual == expected
    print(f"Товар 2, за месяц 0 заказов: 1000.00 → {actual:.2f} ₽")
    if detailed:
        assert calculate_price_fishing(2, -100) is None
        assert calculate_price_fishing(99999, 1000) is None
        print("Отрицательная цена и отсутствующий товар обработаны штатно.")


def algorithms():
    with closing(psycopg2.connect(connect_timeout=5)) as db, db.cursor() as cursor:
        cursor.execute(
            """SELECT u.login, r.role_name
               FROM public.users AS u JOIN public.roles AS r USING (role_id)
               ORDER BY u.user_id LIMIT 1"""
        )
        login, role = cursor.fetchone()
        assert check_login(db, login) == (role,)
        assert authorize_login(db, login, {role}) == (role, None)
        assert authorize_login(db, login, set()) == (None, "Роль не даёт доступа")
        assert authorize_login(db, "nonexistent-up11-test", {role}) == (None, "Логин не найден")
    assert check_order(None, 1, 5) == "Выберите исполнение"
    assert check_order(1, 0, 5) == "Количество должно быть положительным целым числом"
    assert check_order(1, 1, 0) == "Товара нет на складе"
    assert check_order(1, 6, 5) == "Недостаточно товара на складе"
    assert check_order(1, 5, 5) == "Можно добавить в заказ"
    assert [stock_label(n) for n in (0, 3, 4)] == ["Нет в наличии", "Мало на складе", "В наличии"]
    print("Авторизация: допуск роли, отказ по роли и неизвестный логин — проверены.")
    print("Заказ: выбор исполнения, количество, нулевой и недостаточный остаток, успех — проверены.")
    print("Каталог: три состояния остатка проверены.")


if __name__ == "__main__":
    {
        "connection": connection, "price": price, "wrong-password": wrong_password,
        "auth-error": lambda: wrong_password(True), "types": types, "no-row": no_row,
        "insert": insert, "theme": theme, "theme-errors": lambda: theme(True),
        "algorithms": algorithms,
    }[sys.argv[1]]()
