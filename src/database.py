from contextlib import contextmanager
from decimal import Decimal
from pathlib import Path
from typing import NamedTuple

import psycopg2
from psycopg2 import pool


SQL = Path(__file__).with_name('sql')
CATALOG_SQL = (SQL / 'get_products.sql').read_text(encoding='utf-8')
LOGIN_SQL = 'SELECT user_id, role_id FROM public.users WHERE login = %s'


class Product(NamedTuple):
    product_id: int
    name: str
    category: str
    manufacturer: str
    composition: str
    base_price: Decimal | None
    image_name: str | None
    quantity: int
    recent_orders: int


class DatabaseUnavailable(RuntimeError):
    pass


class Database:
    def __init__(self, **options):
        self.connection_pool = None
        self.error = None
        try:
            self.connection_pool = pool.SimpleConnectionPool(1, 5, connect_timeout=5, **options)
        except psycopg2.Error as error:
            self.error = error
            print(f'Ошибка БД: {error}')

    def get_connection(self):
        if self.connection_pool is None:
            return None
        return self.connection_pool.getconn()

    def release_connection(self, connection):
        self.connection_pool.putconn(connection, close=bool(connection.closed))

    def close_all(self):
        if self.connection_pool is not None:
            self.connection_pool.closeall()
            self.connection_pool = None

    @contextmanager
    def cursor(self):
        connection = self.get_connection()
        if connection is None:
            raise DatabaseUnavailable('Подключение к PostgreSQL недоступно.')
        try:
            with connection, connection.cursor() as cursor:
                yield cursor
        finally:
            self.release_connection(connection)

    def execute_query(self, sql, params=()):
        with self.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchall()

    def execute_update(self, sql, params=()):
        with self.cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.rowcount

    def get_products(self):
        return [Product(*row) for row in self.execute_query(CATALOG_SQL)]

    def find_user(self, login):
        with self.cursor() as cursor:
            cursor.execute(LOGIN_SQL, (login,))
            return cursor.fetchone()
