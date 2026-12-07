"""Exercise the catalog recovery and the signed-in training mode."""
import unittest

from PySide6.QtWidgets import QApplication, QFrame, QLabel, QPushButton

from src.database import Database
from src.login_window import LoginWindow
from src.main_window import MainWindow, configure_application


class CatalogRecoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        configure_application(cls.app)

    def setUp(self):
        self.db = Database()
        self.addCleanup(self.db.close_all)

    def test_refresh_preserves_loaded_results_when_pool_closes(self):
        window = MainWindow(self.db)
        self.addCleanup(window.close)
        original_products = window.products
        self.assertEqual(len(original_products), 31)
        self.db.close_all()

        window.search_input.setText('ОЗЕРО')

        self.assertIs(window.products, original_products)
        self.assertFalse(window.catalog_status.isHidden())
        self.assertIn('предыдущие результаты', window.catalog_status.text())

        reconnected = Database()
        self.addCleanup(reconnected.close_all)
        window.db = reconnected
        window.load_products()

        self.assertTrue(window.catalog_status.isHidden())
        self.assertGreater(len(window.products), 0)
        self.assertLess(len(window.products), 31)

    def test_signed_in_review_mode_uses_real_stock_and_prices(self):
        login = LoginWindow(self.db, stock_lesson=True)
        self.addCleanup(login.cancel)
        login.login_input.setText('test_user_04')
        login.check_login()
        catalog = login.main_window
        self.addCleanup(catalog.close)
        self.assertEqual(catalog.role_id, 3)
        self.assertTrue(catalog.stock_lesson)
        cards = catalog.findChildren(QFrame, 'card')
        sold_out, = [card for card in cards if card.property('lessonOutOfStock')]
        self.assertFalse(sold_out.findChild(QPushButton, 'productOrder').isEnabled())
        self.assertTrue(any('#2E8B57' in card.findChild(QLabel, 'price').styleSheet()
                            for card in cards if card is not sold_out))
