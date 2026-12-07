from contextlib import contextmanager
from decimal import Decimal
from pathlib import Path
from typing import NamedTuple

import psycopg2
from psycopg2 import pool

from .discount import DISCOUNT_PERCENT


SQL = Path(__file__).with_name('sql')
CATALOG_SQL = (SQL / 'filter_catalog.sql').read_text(encoding='utf-8')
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


class UserProfile(NamedTuple):
    user_id: int
    role_id: int
    last_name: str
    first_name: str
    patronymic: str | None
    role_name: str

    @property
    def full_name(self):
        return ' '.join(part for part in (self.last_name, self.first_name, self.patronymic) if part)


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

    def get_products(self, *, category=None, search='', manufacturer=None, sort=0):
        literal = search.strip().replace('!', '!!').replace('%', '!%').replace('_', '!_')
        params = dict(category=category, manufacturer=manufacturer, pattern=f'%{literal}%',
                      sort=sort, discount=DISCOUNT_PERCENT)
        return [Product(*row) for row in self.execute_query(CATALOG_SQL, params)]

    def get_categories(self):
        return [row[0] for row in self.execute_query("""
            SELECT DISTINCT c.category_name
            FROM public.categories AS c JOIN public.products AS p USING (category_id)
            ORDER BY c.category_name
        """)]

    def get_manufacturers(self):
        return [row[0] for row in self.execute_query("""
            SELECT DISTINCT manufacturer FROM public.products ORDER BY manufacturer
        """)]

    def find_profile(self, login):
        sql = """
            SELECT u.user_id, u.role_id, u.last_name, u.first_name, u.patronymic, r.role_name
            FROM public.users AS u JOIN public.roles AS r USING (role_id)
            WHERE u.login = %s
              AND (inet_server_addr() IS NULL OR inet_server_addr() <<= '127.0.0.0/8'::inet
                   OR inet_server_addr() = '::1'::inet)
        """
        with self.cursor() as cursor:
            cursor.execute(sql, (login,))
            record = cursor.fetchone()
        return UserProfile(*record) if record is not None else None

    def find_user(self, login):
        with self.cursor() as cursor:
            cursor.execute(LOGIN_SQL, (login,))
            return cursor.fetchone()
