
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

   

def test_transfer_creation():
    from unittest.mock import patch
    from transfer_service import create_transfer
    from contextlib import contextmanager

    fake_transfer = {
        "amount": Decimal("100.00"),
        "fee": Decimal("3.00"),
        "total": Decimal("103.00"),
        "status": "PENDING"
    }

    class FakeCursor:
        def __init__(self):
            self.call_count = 0

        def execute(self, query, params=None):
            if "INSERT INTO transfers" in query:
                self.call_count = 2

        def fetchone(self):
            if self.call_count == 0:
                self.call_count += 1
                return {"id": 1}
            if self.call_count == 1:
                self.call_count += 1
                return {"id": 1}
            return fake_transfer

    @contextmanager
    def fake_db_cursor():
        yield FakeCursor()

    with patch("transfer_service.db_cursor", fake_db_cursor):
        transfer = create_transfer(1, 1, "100.00")

    assert transfer["amount"] == Decimal("100.00")
    assert transfer["fee"] == Decimal("3.00")
    assert transfer["total"] == Decimal("103.00")
    assert transfer["status"] == "PENDING"



if __name__ == "__main__":
    unittest.main()
