import io
import logging
import os
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from decimal import Decimal
from pathlib import Path

import psycopg2

from src.logic import discount, homework29, homework30
from src.logic.logic import apply_discount


class DiscountRuleTests(unittest.TestCase):
    def test_rounding_and_both_branches(self):
        self.assertEqual(apply_discount(Decimal("1000.00"), 0), Decimal("750.00"))
        self.assertEqual(apply_discount(Decimal("1000.00"), 1), Decimal("1000.00"))
        self.assertEqual(apply_discount(Decimal("0.06"), 0), Decimal("0.05"))


@unittest.skipUnless(
    os.environ.get("PGDATABASE") == "mir_rybalki_hw_28_30",
    "Для интеграционных проверок нужна отдельная база mir_rybalki_hw_28_30",
)
class HomeworkPostgresTests(unittest.TestCase):
    def test_quote_prints_name_and_returns_price_and_percent(self):
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(homework29.calculate_price(1, 1000), (Decimal("1000.00"), 0))
            self.assertEqual(homework29.calculate_price(2, 1000), (Decimal("750.00"), 25))
            self.assertIsNone(homework29.calculate_price(99999, 1000))
        self.assertIn("Спиннинг Берег", output.getvalue())
        self.assertIn("Спиннинг Река", output.getvalue())
        self.assertEqual(discount.calculate_price(2, 1000), Decimal("750.00"))

    def test_update_logs_failures_and_rolls_back_overflow(self):
        def prices():
            with closing(psycopg2.connect(connect_timeout=5)) as connection, connection.cursor() as cursor:
                cursor.execute(
                    "SELECT stock_item_id, current_price FROM public.stock_items "
                    "WHERE product_id = %s ORDER BY stock_item_id",
                    (2,),
                )
                return cursor.fetchall()

        before = prices()
        self.addCleanup(self.restore_prices, before)
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "price-errors.log"
            handler = homework30.configure_file_logging(log)
            try:
                self.assertEqual(homework30.update_price(2, 2000), 3)
                after = prices()
                self.assertEqual([p for _, p in after], [Decimal("2000"), Decimal("2500"), Decimal("3000")])
                with redirect_stdout(io.StringIO()):
                    self.assertIsNone(homework30.update_price("2", 1000))
                    self.assertIsNone(homework30.update_price(2, -1))
                    self.assertIsNone(homework30.update_price(99999, 1000))
                    self.assertIsNone(homework30.update_price(2, Decimal("9999999999.99")))
                    self.assertIsNone(discount.calculate_price(99999, 1000))
                    self.assertIsNone(discount.add_product("", 1000, 1))
                self.assertEqual(prices(), after)
                handler.flush()
                contents = log.read_text(encoding="utf-8")
                for entry in ("update_price", "calculate_price", "add_product", "22003"):
                    self.assertIn(entry, contents)
            finally:
                logging.getLogger("src.logic").removeHandler(handler)
                handler.close()

    @staticmethod
    def restore_prices(prices):
        with closing(psycopg2.connect(connect_timeout=5)) as connection:
            with connection, connection.cursor() as cursor:
                cursor.executemany(
                    "UPDATE public.stock_items SET current_price = %s WHERE stock_item_id = %s",
                    [(price, key) for key, price in prices],
                )


if __name__ == "__main__":
    unittest.main()
