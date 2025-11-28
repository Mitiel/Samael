import unittest
from backend.matcher import check_match

class TestMatcherSmart(unittest.TestCase):
    def test_smart_date(self):
        page_text = "Pago em 07 de Julho de 2025."
        # Criteria from excel: "07/07/2025"
        criteria = {
            "Data": ("07/07/2025", True, False) # Not exact (Smart)
        }
        self.assertTrue(check_match(page_text, criteria))

    def test_smart_number(self):
        page_text = "Valor total R$ 1.500,00."
        # Criteria from excel: 1500 (int) or "1500.00"
        criteria = {
            "Valor": (1500, True, False)
        }
        self.assertTrue(check_match(page_text, criteria))

        criteria2 = {
            "Valor": ("1500,00", True, False)
        }
        self.assertTrue(check_match(page_text, criteria2))

    def test_exact_strict(self):
        page_text = "07 de Julho de 2025"
        # Exact mismatch
        criteria = {
            "Data": ("07/07/2025", True, True) # Exact
        }
        self.assertFalse(check_match(page_text, criteria))

if __name__ == '__main__':
    unittest.main()
