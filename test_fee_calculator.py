
import unittest
from decimal import Decimal

from fee import calculate_fee
from transfer_service import create_transfer


class TestCalculateFee(unittest.TestCase):

    def test_minimum_transfer(self):
        self.assertEqual(calculate_fee("10.00"), Decimal("2.00"))

    def test_50_dollar_transfer(self):
        self.assertEqual(calculate_fee("50.00"), Decimal("2.00"))

    def test_66_67_transfer(self):
        self.assertEqual(calculate_fee("66.67"), Decimal("2.00"))

    def test_100_dollar_transfer(self):
        self.assertEqual(calculate_fee("100.00"), Decimal("3.00"))

    def test_maximum_transfer(self):
        self.assertEqual(calculate_fee("1000.00"), Decimal("30.00"))

    def test_amount_below_minimum(self):
        with self.assertRaises(ValueError):
            calculate_fee("9.99")

    def test_amount_above_maximum(self):
        with self.assertRaises(ValueError):
            calculate_fee("1000.01")

    def test_invalid_amount(self):
        with self.assertRaises(ValueError):
            calculate_fee("invalid")

    def test_null_amount(self):
        with self.assertRaises(ValueError):
            calculate_fee(None)

    def test_transfer_creation(self):
        transfer = create_transfer("100.00")

        self.assertEqual(transfer["amount"], Decimal("100.00"))
        self.assertEqual(transfer["fee"], Decimal("3.00"))
        self.assertEqual(transfer["total"], Decimal("103.00"))
        self.assertEqual(transfer["status"], "PENDING")


if __name__ == "__main__":
    unittest.main()
