import unittest
from dn_perp_auditor import LegFill, audit_paired_fills


class TestDeltaNeutralPerpAuditor(unittest.TestCase):
    def test_completed_paired_round(self):
        fills = [
            LegFill(1000.0, "hyperliquid", "BUY",  580.00, 1.0, fee_usd=0.0116),
            LegFill(1000.3, "lighter_rh",  "SELL", 580.05, 1.0, fee_usd=0.0000),
            LegFill(1060.0, "hyperliquid", "SELL", 580.30, 1.0, fee_usd=0.0116),
            LegFill(1060.2, "lighter_rh",  "BUY",  580.40, 1.0, fee_usd=0.0000),
        ]
        res = audit_paired_fills(fills)
        self.assertEqual(res["completed_rounds"], 1)
        self.assertAlmostEqual(res["completed_volume_usd"], 2320.75, places=2)
        self.assertEqual(res["open_legs"], {})
        self.assertAlmostEqual(res["max_naked_exposure_usd"], 580.3, places=2)
        self.assertIsNotNone(res["all_in_cpm"])

    def test_hedged_open_position_is_not_flat(self):
        fills = [
            LegFill(1000.0, "risex",      "BUY",  580.00, 1.0, fee_usd=0.0),
            LegFill(1000.4, "lighter_rh", "SELL", 580.05, 1.0, fee_usd=0.0),
        ]
        res = audit_paired_fills(fills)
        self.assertEqual(res["completed_rounds"], 0)
        self.assertIsNone(res["all_in_cpm"])
        self.assertEqual(res["open_legs"], {"lighter_rh": -1.0, "risex": 1.0})

    def test_out_of_order_timestamps_sorted(self):
        fills = [
            LegFill(1060.0, "txflow", "SELL", 100.0, 2.0, fee_usd=0.0),
            LegFill(1000.0, "txflow", "BUY",  100.0, 2.0, fee_usd=0.0),
            LegFill(1060.1, "arcus",  "BUY",  100.0, 2.0, fee_usd=0.0),
            LegFill(1000.1, "arcus",  "SELL", 100.0, 2.0, fee_usd=0.0),
        ]
        res = audit_paired_fills(fills)
        self.assertEqual(res["completed_rounds"], 1)
        self.assertAlmostEqual(res["all_in_cpm"], 0.0, places=2)


if __name__ == "__main__":
    unittest.main()
