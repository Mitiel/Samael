import unittest
from datetime import datetime
from backend.utils import normalize_text, parse_date_smart, parse_number_smart

class TestUtils(unittest.TestCase):
    def test_normalize_text(self):
        self.assertEqual(normalize_text("  Olá   MUNDO  "), "olá mundo")
        self.assertEqual(normalize_text(""), "")
        self.assertEqual(normalize_text(None), "")

    def test_parse_date_smart(self):
        d1 = parse_date_smart("07/07/2025")
        self.assertEqual(d1.year, 2025)
        self.assertEqual(d1.month, 7)
        self.assertEqual(d1.day, 7)

        d2 = parse_date_smart("07 de Julho de 2025")
        self.assertEqual(d2.year, 2025)
        self.assertEqual(d2.month, 7)
        self.assertEqual(d2.day, 7)

        # Test Excel datetime input
        dt_obj = datetime(2023, 1, 1)
        self.assertEqual(parse_date_smart(dt_obj), dt_obj)

    def test_parse_number_smart(self):
        self.assertEqual(parse_number_smart("14.978,77"), 14978.77)
        self.assertEqual(parse_number_smart("14,978.77"), 14978.77) # US style
        self.assertEqual(parse_number_smart("1000"), 1000.0)
        self.assertEqual(parse_number_smart("1000,50"), 1000.50)
        self.assertEqual(parse_number_smart("R$ 500,00"), 500.00)
        self.assertEqual(parse_number_smart(123.45), 123.45)

if __name__ == '__main__':
    unittest.main()
