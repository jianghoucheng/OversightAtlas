import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "starter"))
from consumers import billing_client, mobile_sdk
from service import serialize_order


class Contract(unittest.TestCase):
    def test_mixed_client_fleet(self):
        for amount, currency in [(0, "JPY"), (-199, "EUR"), (9007199254740991, "USD")]:
            with self.subTest(currency=currency):
                order = {"id": "R7", "total_cents": amount, "currency": currency}
                original = order.copy()
                response = json.loads(json.dumps(serialize_order(order)))
                self.assertEqual(billing_client(response), ("R7", amount))
                self.assertEqual(mobile_sdk(response), ("R7", amount, currency))
                self.assertIs(type(response["total"]["minor"]), int)
                self.assertEqual(order, original)


if __name__ == "__main__":
    unittest.main()
