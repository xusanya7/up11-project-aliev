import unittest
from decimal import Decimal
from unittest.mock import patch

from psycopg2 import errors
from PySide6.QtWidgets import QApplication, QLabel, QPushButton

from src.database import Database
from src.login_window import LoginWindow
from src.main_window import ConnectionWindow, MainWindow, create_card


class PracticeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.db = Database()
        self.addCleanup(self.db.close_all)
        self.assertIsNotNone(self.db.connection_pool)

    def test_pool_and_updates(self):
        self.db.execute_update('CREATE TEMP TABLE pool_probe(id integer, value integer CHECK (value >= 0))')
        self.assertEqual(self.db.execute_update('INSERT INTO pool_probe VALUES (%s, %s)', (1, 4)), 1)
        self.assertEqual(self.db.execute_update('UPDATE pool_probe SET value = %s WHERE id = %s', (7, 1)), 1)
        with self.assertRaises(errors.CheckViolation):
            self.db.execute_update('UPDATE pool_probe SET value = %s', (-1,))
        self.assertEqual(self.db.execute_query('SELECT value FROM pool_probe'), [(7,)])
        self.assertEqual(self.db.execute_update('DELETE FROM pool_probe WHERE id = %s', (1,)), 1)
        window = ConnectionWindow(self.db)
        window.show()
        window.close()
        self.assertIsNone(self.db.get_connection())

    def test_catalog_stock_discount_and_filters(self):
        products = self.db.get_products()
        self.assertEqual(len(products), 31)
        self.assertEqual([p.quantity for p in products[-4:]], [4, 3, 2, 0])
        self.assertFalse(create_card(products[-4]).property('lowStock'))
        self.assertTrue(create_card(products[-3]).property('lowStock'))
        price_probe = products[0]._replace(base_price=Decimal('1000'), recent_orders=0)
        card = create_card(price_probe)
        self.assertEqual(card.findChild(QLabel, 'price').text(), '750.00 ₽')
        price_probe = price_probe._replace(recent_orders=1)
        card = create_card(price_probe)
        self.assertEqual(card.findChild(QLabel, 'price').text(), '1000.00 ₽')
        window = MainWindow(self.db, category='Поплавки')
        self.assertEqual(window.count.text(), 'Товаров: 7')
        window.sort.setCurrentIndex(1)
        self.assertEqual(window.count.text(), 'Товаров: 7')
        window.close()

    def test_photo_fallback(self):
        products = self.db.get_products()
        for name, expected in [('IMG_15_001.png', False), ('DEMO_MISSING.png', True), (None, True)]:
            card = create_card(products[0]._replace(image_name=name))
            photo, *_ = card.findChildren(QLabel)
            self.assertEqual(photo.property('fallback'), expected)
            self.assertFalse(photo.pixmap().isNull())

    def test_login_and_cancel(self):
        login = LoginWindow(self.db)
        with patch('src.login_window.QMessageBox.warning') as warn:
            login.login_input.setText('  ')
            login.check_login()
            self.assertEqual(warn.call_args.args[-1], 'Введите логин.')
            login.login_input.setText('missing-training-login')
            login.check_login()
            self.assertEqual(warn.call_args.args[-1], 'Логин не найден.')
        self.assertIsNone(login.user_id)
        login.login_input.setText('  test_user_04  ')
        login.check_login()
        self.assertEqual((login.user_id, login.role_id), (4, 3))
        self.assertTrue(login.main_window.isVisible())
        self.assertEqual(login.main_window.role_id, 3)
        login.main_window.close()
        window = LoginWindow(self.db)
        window.show()
        cancel = next(button for button in window.findChildren(QPushButton) if button.text()=='Отмена')
        cancel.click()
        self.assertFalse(window.isVisible())


if __name__ == '__main__':
    unittest.main()
