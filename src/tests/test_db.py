import argparse
import sys

from src.database import Database


def main():
    parser = argparse.ArgumentParser(description='Проверка пула и каталога')
    parser.add_argument('--products', action='store_true')
    parser.add_argument('--negative', action='store_true', help='проверка отказа для учебной роли')
    args = parser.parse_args()
    db = Database()
    if args.negative:
        assert db.connection_pool is None and db.get_connection() is None
        assert db.error is not None and 'password authentication failed' in str(db.error).lower()
        print('PostgreSQL отклонил неверный пароль учебной роли. get_connection() вернул None.')
        return 0
    conn = db.get_connection()
    if conn is None:
        return 1
    try:
        with conn, conn.cursor() as cursor:
            cursor.execute('SELECT current_database(), count(*) FROM public.products')
            db_name, count = cursor.fetchone()
            print(f'База: {db_name}. Реальных моделей в products: {count}.')
    finally:
        db.release_connection(conn)
    try:
        if args.products:
            rows = db.get_products()
            assert len(rows) == count
            for p in rows[:6]:
                print(f'{p.product_id:>2} | {p.name:<20} | {p.category:<10} | {p.base_price:>8} ₽ | {p.quantity:>3} шт.')
        else:
            print('Соединение успешно возвращено в пул.')
    finally:
        db.close_all()
    assert db.get_connection() is None
    print('Пул закрыт.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
