import ast
from pathlib import Path
import tokenize
import unittest

from PySide6.QtGui import QFontInfo, QPixmap
from PySide6.QtWidgets import QApplication, QLabel, QPushButton

from src.database import Database
from src.discount import calculate_price
from src.login_window import LoginWindow
from src.main_window import RESOURCES, MainWindow, configure_application, create_card


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        configure_application(cls.app)

    def setUp(self):
        self.db = Database()
        self.addCleanup(self.db.close_all)

    def test_sold_out_lesson_and_order_button(self):
        product, = [p for p in self.db.get_products() if p.quantity == 0]
        self.assertEqual(product.name, 'Поплавок Берег')
        card = create_card(product, stock_lesson=True, highlight_price=True, order=lambda item: None)
        self.assertTrue(card.property('lessonOutOfStock'))
        self.assertFalse(card.findChild(QPushButton, 'productOrder').isEnabled())
        self.assertNotIn('#2E8B57', card.findChild(QLabel, 'price').styleSheet())
        self.assertIn('Нет в наличии', {label.text() for label in card.findChildren(QLabel)})
        self.assertTrue(create_card(product).property('lowStock'))
        available = self.db.get_products()[1]
        card = create_card(available, stock_lesson=True, highlight_price=True, order=lambda item: None)
        self.assertIn('#2E8B57', card.findChild(QLabel, 'price').styleSheet())
        self.assertTrue(card.findChild(QPushButton, 'productOrder').isEnabled())

    def test_variant_style(self):
        form = LoginWindow(self.db)
        window = MainWindow(self.db)
        self.addCleanup(form.cancel)
        self.addCleanup(window.close)
        self.assertEqual(QFontInfo(self.app.font()).family(), 'Calibri')
        self.assertFalse(self.app.windowIcon().isNull())
        self.assertFalse(form.windowIcon().isNull())
        self.assertIn('#FFFFFF', self.app.styleSheet())
        self.assertIn('#D2F6E7', self.app.styleSheet())
        self.assertIn('#70B2AF', self.app.styleSheet())
        original = QPixmap(str(RESOURCES / 'logo.png'))
        displayed = window.findChild(QLabel, 'catalog_logo').pixmap()
        self.assertAlmostEqual(original.width() / original.height(), displayed.width() / displayed.height(), delta=.12)

    def test_combined_live_filters_and_sorting(self):
        window = MainWindow(self.db)
        self.addCleanup(window.close)
        self.assertEqual(len(window.products), 31)
        window.categories.setCurrentIndex(window.categories.findData('Поплавки'))
        window.search_input.setText('ПОПЛАВОК')
        window.sort.setCurrentIndex(2)
        self.assertEqual(len(window.products), 7)
        def display_price(product):
            return calculate_price(product.base_price, 0) if product.recent_orders else calculate_price(product.base_price)
        prices = [display_price(p) for p in window.products]
        self.assertEqual(prices, sorted(prices, reverse=True))
        window.sort.setCurrentIndex(1)
        self.assertEqual([display_price(p) for p in window.products], sorted(prices))
        manufacturer = window.products[0].manufacturer
        window.manufacturers.setCurrentIndex(window.manufacturers.findData(manufacturer))
        window.sort.setCurrentIndex(3)
        self.assertEqual({p.manufacturer for p in window.products}, {manufacturer})
        self.assertEqual([p.name for p in window.products], sorted(p.name for p in window.products))
        window.search_input.setText('%_')
        self.assertEqual(window.products, [])
        window.categories.setCurrentIndex(0)
        window.manufacturers.setCurrentIndex(0)
        window.search_input.clear()
        self.assertEqual(len(window.products), 31)

    def test_source_has_one_statement_per_line(self):
        for path in Path('src').rglob('*.py'):
            with self.subTest(path=path):
                with path.open('rb') as handle:
                    self.assertFalse(any(t.type == tokenize.OP and t.string == ';'
                                         for t in tokenize.tokenize(handle.readline)))
                ast.parse(path.read_text(encoding='utf-8-sig'))


if __name__ == '__main__':
    unittest.main()
