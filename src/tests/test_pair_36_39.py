import unittest
from decimal import Decimal
from unittest.mock import patch

from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QLabel, QMessageBox

from src.database import Database, UserProfile
from src.discount import calculate_discount, discount_color
from src.login_window import LoginWindow
from src.main_window import MainWindow, create_card


class RoleAndPriceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.db = Database()
        self.addCleanup(self.db.close_all)
        self.assertIsNotNone(self.db.connection_pool)

    def test_role_matrix(self):
        cases = [(None, (False, False, False)), ('test_user_04', (True, False, False)),
                 ('test_user_02', (False, True, False)), ('test_user_01', (False, True, True))]
        for login, expected in cases:
            with self.subTest(login=login):
                form = LoginWindow(self.db)
                form.show()
                if login:
                    form.login_input.setText(login)
                    form.check_login()
                else:
                    form.close()
                window = form.main_window
                self.assertIsNotNone(window)
                buttons = (window.order_button, window.manager_button, window.admin_button)
                self.assertEqual(tuple(button.isVisible() for button in buttons), expected)
                self.assertEqual(tuple(button.isEnabled() for button in buttons), expected)
                window.close()

    def test_full_name_and_logout(self):
        self.assertEqual(UserProfile(1, 1, 'Тестовый', 'Сотрудник', None, 'Администратор').full_name, 'Тестовый Сотрудник')
        self.assertEqual(UserProfile(2, 2, 'Тестовый', 'Сотрудник', 'Учебный', 'Менеджер').full_name, 'Тестовый Сотрудник Учебный')
        form = LoginWindow(self.db)
        form.login_input.setText('test_user_03')
        form.check_login()
        window = form.main_window
        self.assertIn('Учебный', window.profile_label.text())
        self.assertIn('Менеджер', window.profile_label.text())
        with patch.object(QMessageBox, 'question', return_value=QMessageBox.StandardButton.No):
            window.logout()
            self.assertTrue(window.isVisible())
        with patch.object(QMessageBox, 'question', return_value=QMessageBox.StandardButton.Yes):
            window.logout()
            self.assertFalse(window.isVisible())
            self.assertTrue(window.login_window.isVisible())
            window.login_window.cancel()
        self.assertIsNotNone(self.db.get_connection())

    def test_discount_thresholds_and_prices(self):
        values = [(0, 0, None),(100,85,None),(100,84,'#2E8B57'),(100,70,'#2E8B57'),(100,69,'#9A3412')]
        for old,new,color in values:
            self.assertEqual(discount_color(calculate_discount(old,new)),color)
        products = self.db.get_products()
        no_discount, discounted = products[:2]
        self.assertGreater(no_discount.recent_orders, 0)
        self.assertEqual(discounted.recent_orders, 0)
        a = create_card(no_discount)
        b = create_card(discounted)
        self.assertTrue(a.findChild(QLabel, 'oldPrice').isHidden())
        old = b.findChild(QLabel, 'oldPrice')
        self.assertFalse(old.isHidden())
        self.assertTrue(old.text().startswith('<s>'))
        self.assertIn('#C62828',old.styleSheet())
        self.assertIn('color: black',b.findChild(QLabel,'price').styleSheet())
        green = create_card(discounted, highlight_price=True)
        self.assertIn('#2E8B57', green.findChild(QLabel,'price').styleSheet())
        orange = create_card(discounted, highlight_price=True, training_price=discounted.base_price * Decimal('0.65'))
        self.assertIn('#9A3412',orange.findChild(QLabel,'price').styleSheet())

    def test_hover_animation(self):
        card = create_card(self.db.get_products()[0])
        card.animate_border('#145F5A')
        QTest.qWait(260)
        self.assertEqual(card.border_color.name(),'#145f5a')
        card.animate_border('#70B2AF')
        QTest.qWait(260)
        self.assertEqual(card.border_color.name(),'#70b2af')


if __name__ == '__main__':
    unittest.main()
