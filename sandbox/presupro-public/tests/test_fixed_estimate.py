from decimal import Decimal
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from presupro_public.calculation import FixedLine, calculate_fixed_estimate


class FixedEstimateTests(unittest.TestCase):
    def check_labor(self, price, net, iva, gross, complete, missing):
        lines = [FixedLine(Decimal(1), Decimal(100)), FixedLine(Decimal(1), price)]
        self.assertEqual(calculate_fixed_estimate([lines]), {
            "known_totals": {"currency": "EUR", "net": Decimal(net),
                             "iva": Decimal(iva), "gross": Decimal(gross)},
            "complete": complete,
            "unpriced_items": missing,
        })

    def test_missing_labor_price(self):
        self.check_labor(None, "100", "21", "121", False, [
            {"zone_index": 0, "item_index": 1, "reason": "missing_price"},
        ])

    def test_priced_labor(self):
        self.check_labor(Decimal(50), "150", "31.50", "181.50", True, [])

    def test_zero_labor_price(self):
        self.check_labor(Decimal(0), "100", "21", "121", True, [])
