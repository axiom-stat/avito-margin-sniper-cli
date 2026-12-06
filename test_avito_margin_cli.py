"""Pure stdlib unittest suite for avito_margin_cli v2 (pytest-compatible)"""

from __future__ import annotations

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from avito_margin_cli import DealInput, evaluate_deal, format_report, main

REPO_ROOT = Path(__file__).resolve().parent
CLI_PATH = REPO_ROOT / "avito_margin_cli.py"
EXAMPLES_PATH = REPO_ROOT / "examples" / "deals_2026.json"

EXPECTED_RESULT_KEYS = {
    "model",
    "mode",
    "platform",
    "gross_revenue_rub",
    "fee_rate",
    "platform_fee_rub",
    "tax_preset",
    "tax_base",
    "tax_rate",
    "tax_rub",
    "shipping_rub",
    "repair_cost_rub",
    "buy_price_rub",
    "total_invested_rub",
    "net_profit_rub",
    "roi_pct",
    "max_buy_for_target_profit_rub",
    "target_profit_rub",
    "min_roi_pct",
    "verdict",
}


class TestAvitoMarginCli(unittest.TestCase):
    def test_iphone_16_pro_max_retail_local(self) -> None:
        res = evaluate_deal(
            DealInput(
                model="iPhone 16 Pro Max 512GB",
                mode="retail",
                market_median_rub=120_000,
                buy_price_rub=93_000,
            )
        )
        self.assertEqual(res.platform, "avito_electronics_7")
        self.assertEqual(res.fee_rate, 0.07)
        self.assertEqual(res.platform_fee_rub, 8_400)
        self.assertEqual(res.tax_rub, 0)
        self.assertEqual(res.total_invested_rub, 93_000)
        self.assertEqual(res.net_profit_rub, 18_600)
        self.assertEqual(res.roi_pct, 20.0)
        self.assertEqual(res.max_buy_for_target_profit_rub, 103_600)
        self.assertEqual(res.verdict, "BUY")

    def test_rtx_4070_pc_parts_9_percent(self) -> None:
        res = evaluate_deal(
            DealInput(
                model="RTX 4070 12GB",
                mode="retail",
                platform="avito_pc_parts_9",
                market_median_rub=55_000,
                buy_price_rub=39_500,
                shipping_rub=1_000,
            )
        )
        self.assertEqual(res.fee_rate, 0.09)
        self.assertEqual(res.platform_fee_rub, 4_950)
        self.assertEqual(res.total_invested_rub, 40_500)
        self.assertEqual(res.net_profit_rub, 9_550)
        self.assertEqual(res.roi_pct, 23.6)
        self.assertEqual(res.max_buy_for_target_profit_rub, 41_050)
        self.assertEqual(res.verdict, "BUY")

    def test_ps5_pro_intercity_realistic_2026(self) -> None:
        res = evaluate_deal(
            DealInput(
                model="PS5 Pro 2TB",
                mode="retail",
                market_median_rub=82_000,
                buy_price_rub=61_500,
                shipping_rub=1_000,
            )
        )
        self.assertEqual(res.platform_fee_rub, 5_740)
        self.assertEqual(res.net_profit_rub, 13_760)
        self.assertEqual(res.roi_pct, 22.0)
        self.assertEqual(res.max_buy_for_target_profit_rub, 67_260)
        self.assertEqual(res.verdict, "BUY")

    def test_steam_deck_repair_mode(self) -> None:
        res = evaluate_deal(
            DealInput(
                model="Steam Deck OLED (screen)",
                mode="repair",
                market_median_rub=53_000,
                buy_price_rub=26_000,
                repair_cost_rub=11_000,
            )
        )
        self.assertEqual(res.platform_fee_rub, 3_710)
        self.assertEqual(res.total_invested_rub, 37_000)
        self.assertEqual(res.net_profit_rub, 12_290)
        self.assertEqual(res.roi_pct, 33.2)
        self.assertEqual(res.max_buy_for_target_profit_rub, 30_290)
        self.assertEqual(res.verdict, "BUY")

    def test_macbook_donor_mode_and_overpriced_skip(self) -> None:
        good = evaluate_deal(
            DealInput(
                model="MacBook Pro 14 M1 Pro",
                mode="donor",
                market_median_rub=81_000,
                buy_price_rub=18_000,
            )
        )
        self.assertEqual(good.gross_revenue_rub, 28_350)
        self.assertEqual(good.fee_rate, 0.0)
        self.assertEqual(good.platform_fee_rub, 0)
        self.assertEqual(good.net_profit_rub, 10_350)
        self.assertEqual(good.roi_pct, 57.5)
        self.assertEqual(good.max_buy_for_target_profit_rub, 20_250)
        self.assertEqual(good.verdict, "BUY")

        bad = evaluate_deal(
            DealInput(
                model="MacBook Pro 14 M1 Pro",
                mode="donor",
                market_median_rub=81_000,
                buy_price_rub=30_500,
            )
        )
        self.assertEqual(bad.net_profit_rub, -2_150)
        self.assertEqual(bad.verdict, "SKIP")

    def test_marketplace_presets_ozon_wb_ym(self) -> None:
        cases = (
            ("avito_5", 0.05, 5_000),
            ("ozon_fbo", 0.15, 15_000),
            ("wb_fbs", 0.15, 15_000),
            ("yandex_market", 0.14, 14_000),
        )
        for platform, expected_rate, expected_fee in cases:
            with self.subTest(platform=platform):
                res = evaluate_deal(
                    DealInput(
                        model="Test Device",
                        mode="retail",
                        platform=platform,  # type: ignore[arg-type]
                        market_median_rub=100_000,
                        buy_price_rub=60_000,
                    )
                )
                self.assertEqual(res.fee_rate, expected_rate)
                self.assertEqual(res.platform_fee_rub, expected_fee)

    def test_custom_platform_requires_fee_rate(self) -> None:
        with self.assertRaisesRegex(ValueError, "custom platform requires explicit fee_rate"):
            evaluate_deal(
                DealInput(
                    model="Test Device",
                    mode="retail",
                    platform="custom",
                    market_median_rub=50_000,
                    buy_price_rub=30_000,
                )
            )

        res = evaluate_deal(
            DealInput(
                model="Test Device",
                mode="retail",
                platform="custom",
                fee_rate=0.12,
                market_median_rub=50_000,
                buy_price_rub=30_000,
            )
        )
        self.assertEqual(res.fee_rate, 0.12)
        self.assertEqual(res.platform_fee_rub, 6_000)
        self.assertEqual(res.net_profit_rub, 14_000)

    def test_fee_rate_override_and_bounds(self) -> None:
        res = evaluate_deal(
            DealInput(
                model="GPU",
                mode="retail",
                platform="avito_electronics_7",
                fee_rate=0.09,
                market_median_rub=50_000,
                buy_price_rub=35_000,
            )
        )
        self.assertEqual(res.fee_rate, 0.09)
        self.assertEqual(res.platform_fee_rub, 4_500)

        for bad_rate in (-0.01, 0.51, float("nan"), float("inf")):
            with self.subTest(bad_rate=bad_rate):
                with self.assertRaisesRegex(ValueError, "fee_rate"):
                    evaluate_deal(
                        DealInput(
                            model="GPU",
                            mode="retail",
                            fee_rate=bad_rate,
                            market_median_rub=50_000,
                            buy_price_rub=35_000,
                        )
                    )

    def test_tax_presets_revenue_npd4_npd6_usn6(self) -> None:
        base = evaluate_deal(
            DealInput(
                model="iPhone 16 Pro Max 512GB",
                mode="retail",
                market_median_rub=120_000,
                buy_price_rub=93_000,
            )
        )
        for preset, expected_rate, expected_tax in (
            ("npd_4", 0.04, 4_800),
            ("npd_6", 0.06, 7_200),
            ("usn_6", 0.06, 7_200),
        ):
            with self.subTest(preset=preset):
                res = evaluate_deal(
                    DealInput(
                        model="iPhone 16 Pro Max 512GB",
                        mode="retail",
                        market_median_rub=120_000,
                        buy_price_rub=93_000,
                        tax_preset=preset,  # type: ignore[arg-type]
                    )
                )
                self.assertEqual(res.tax_base, "revenue")
                self.assertEqual(res.tax_rate, expected_rate)
                self.assertEqual(res.tax_rub, expected_tax)
                self.assertEqual(res.net_profit_rub, base.net_profit_rub - expected_tax)
                self.assertEqual(
                    res.max_buy_for_target_profit_rub,
                    base.max_buy_for_target_profit_rub - expected_tax,
                )

    def test_tax_usn_15_profit_positive_and_loss(self) -> None:
        positive = evaluate_deal(
            DealInput(
                model="iPhone 16 Pro Max 512GB",
                mode="retail",
                market_median_rub=120_000,
                buy_price_rub=93_000,
                tax_preset="usn_15_profit",
            ),
            target_profit_rub=8_000,
        )
        self.assertEqual(positive.tax_base, "profit")
        self.assertEqual(positive.tax_rub, 2_790)
        self.assertEqual(positive.net_profit_rub, 15_810)
        self.assertEqual(positive.max_buy_for_target_profit_rub, 102_188)

        # Algebraic invariant across multiple targets and profit tax rates
        for target in (0, 1, 7_999, 8_000, 8_500, 12_345, 25_000):
            for rate in (0.05, 0.07, 0.10, 0.15, 0.20):
                res = evaluate_deal(
                    DealInput(
                        model="Invariant Check",
                        mode="retail",
                        market_median_rub=120_000,
                        buy_price_rub=90_000,
                        tax_preset="usn_15_profit",
                        tax_rate=rate,
                    ),
                    target_profit_rub=target,
                )
                at_ceiling = evaluate_deal(
                    DealInput(
                        model="Invariant Check",
                        mode="retail",
                        market_median_rub=120_000,
                        buy_price_rub=res.max_buy_for_target_profit_rub,
                        tax_preset="usn_15_profit",
                        tax_rate=rate,
                    ),
                    target_profit_rub=target,
                )
                self.assertGreaterEqual(at_ceiling.net_profit_rub, target)

        loss = evaluate_deal(
            DealInput(
                model="Overpriced Item",
                mode="retail",
                market_median_rub=50_000,
                buy_price_rub=49_000,
                tax_preset="usn_15_profit",
            )
        )
        self.assertEqual(loss.tax_rub, 0)
        self.assertLess(loss.net_profit_rub, 0)
        self.assertEqual(loss.verdict, "SKIP")

    def test_custom_tax_rate_override(self) -> None:
        profit_based = evaluate_deal(
            DealInput(
                model="Item",
                mode="retail",
                market_median_rub=100_000,
                buy_price_rub=73_000,
                tax_preset="usn_15_profit",
                tax_rate=0.07,
            )
        )
        # pre_tax = 100000 - 7000 - 73000 = 20000 -> 7% = 1400
        self.assertEqual(profit_based.tax_base, "profit")
        self.assertEqual(profit_based.tax_rub, 1_400)
        self.assertEqual(profit_based.net_profit_rub, 18_600)

        revenue_based = evaluate_deal(
            DealInput(
                model="Item",
                mode="retail",
                market_median_rub=100_000,
                buy_price_rub=73_000,
                tax_preset="none",
                tax_rate=0.07,
            )
        )
        self.assertEqual(revenue_based.tax_base, "revenue")
        self.assertEqual(revenue_based.tax_rub, 7_000)
        self.assertEqual(revenue_based.net_profit_rub, 13_000)

        zero_tax = evaluate_deal(
            DealInput(
                model="Item",
                mode="retail",
                market_median_rub=100_000,
                buy_price_rub=73_000,
                tax_preset="npd_6",
                tax_rate=0.0,
            )
        )
        self.assertEqual(zero_tax.tax_base, "none")
        self.assertEqual(zero_tax.tax_rub, 0)

        for bad_tax in (-0.01, 0.51):
            with self.assertRaisesRegex(ValueError, "tax_rate"):
                evaluate_deal(
                    DealInput(
                        model="Item",
                        mode="retail",
                        market_median_rub=100_000,
                        buy_price_rub=73_000,
                        tax_rate=bad_tax,
                    )
                )

    def test_min_roi_threshold_switches_buy_to_negotiate(self) -> None:
        deal = DealInput(
            model="iPhone 16 Pro Max 512GB",
            mode="retail",
            market_median_rub=120_000,
            buy_price_rub=93_000,
        )
        buy_res = evaluate_deal(deal, min_roi_pct=18.0)
        neg_res = evaluate_deal(deal, min_roi_pct=25.0)
        self.assertEqual(buy_res.verdict, "BUY")
        self.assertEqual(neg_res.verdict, "NEGOTIATE")
        self.assertEqual(neg_res.min_roi_pct, 25.0)

    def test_cli_zero_median_and_zero_buy_raise_clean_error(self) -> None:
        stderr_median = io.StringIO()
        with contextlib.redirect_stderr(stderr_median):
            code_median = main(["--model", "X", "--median", "0", "--buy", "1000"])
        self.assertEqual(code_median, 2)
        self.assertIn("market_median_rub must be positive", stderr_median.getvalue())
        self.assertNotIn("Provide either", stderr_median.getvalue())

        stderr_buy = io.StringIO()
        with contextlib.redirect_stderr(stderr_buy):
            code_buy = main(["--model", "X", "--median", "50000", "--buy", "0"])
        self.assertEqual(code_buy, 2)
        self.assertIn("buy_price_rub must be positive", stderr_buy.getvalue())
        self.assertNotIn("Provide either", stderr_buy.getvalue())

    def test_format_report_dynamic_fee_and_tax_headers(self) -> None:
        self.assertEqual(format_report([]), "No deals to evaluate")

        uniform = evaluate_deal(
            DealInput(
                model="RTX 4070 12GB",
                mode="retail",
                fee_rate=0.09,
                tax_preset="npd_6",
                market_median_rub=55_000,
                buy_price_rub=35_000,
            )
        )
        report_uniform = format_report([uniform])
        self.assertIn("Fee 9%", report_uniform)
        self.assertNotIn("Fee 7%", report_uniform)
        self.assertIn("Tax 6%", report_uniform)

        profit_tax = evaluate_deal(
            DealInput(
                model="iPhone 16 Pro Max 512GB",
                mode="retail",
                tax_preset="usn_15_profit",
                market_median_rub=120_000,
                buy_price_rub=93_000,
            )
        )
        report_profit = format_report([profit_tax])
        self.assertIn("Fee 7%", report_profit)
        self.assertIn("Tax 15%P", report_profit)

        mixed_a = evaluate_deal(
            DealInput(
                model="iPhone 16 Pro Max 512GB",
                mode="retail",
                platform="avito_electronics_7",
                market_median_rub=120_000,
                buy_price_rub=93_000,
            )
        )
        mixed_b = evaluate_deal(
            DealInput(
                model="RTX 4070 12GB",
                mode="retail",
                platform="avito_pc_parts_9",
                market_median_rub=55_000,
                buy_price_rub=39_500,
                shipping_rub=1_000,
            )
        )
        report_mixed = format_report([mixed_a, mixed_b])
        header = report_mixed.splitlines()[0]
        self.assertNotIn("Fee 7%", header)
        self.assertNotIn("Fee 9%", header)
        header_cols = [col.strip() for col in header.split("|")]
        self.assertEqual(header_cols[3], "Fee")
        self.assertEqual(header_cols[4], "Tax 0%")
        self.assertIn("8400 (7%)", report_mixed)
        self.assertIn("4950 (9%)", report_mixed)

    def test_cli_batch_examples_2026_json_and_text(self) -> None:
        stdout_json = io.StringIO()
        with contextlib.redirect_stdout(stdout_json):
            code = main(["--batch", str(EXAMPLES_PATH), "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(stdout_json.getvalue())
        self.assertEqual(len(payload), 6)
        for row in payload:
            self.assertEqual(set(row.keys()), EXPECTED_RESULT_KEYS)

        stdout_text = io.StringIO()
        with contextlib.redirect_stdout(stdout_text):
            code_text = main(["--batch", str(EXAMPLES_PATH)])
        self.assertEqual(code_text, 0)
        text = stdout_text.getvalue()
        for expected_model in (
            "iPhone 16 Pro Max 512GB",
            "RTX 4070 12GB",
            "PS5 Pro 2TB",
            "Steam Deck OLED (screen)",
            "MacBook Pro 14 M1 Pro",
            "MacBook Air 13 M2 8GB",
        ):
            self.assertIn(expected_model, text)
        self.assertIn("NEGOTIATE", text)

    def test_cli_batch_inherits_cli_tax_override(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = main(["--batch", str(EXAMPLES_PATH), "--tax-preset", "npd_4", "--json"])
        self.assertEqual(code, 0)
        rows = json.loads(stdout.getvalue())
        self.assertEqual(len(rows), 6)
        for row in rows:
            self.assertEqual(row["tax_preset"], "npd_4")
            self.assertEqual(row["tax_rate"], 0.04)
            self.assertGreater(row["tax_rub"], 0)
        rtx = next(r for r in rows if r["model"] == "RTX 4070 12GB")
        self.assertEqual(rtx["platform"], "avito_pc_parts_9")
        self.assertEqual(rtx["fee_rate"], 0.09)

    def test_cli_batch_rejects_unknown_keys_and_non_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad_keys = Path(tmp) / "bad_keys.json"
            bad_keys.write_text(
                json.dumps(
                    [
                        {
                            "model": "RTX 4070",
                            "mode": "retail",
                            "market_median_rub": 55_000,
                            "buy_price_rub": 39_500,
                            "fee": 0.09,
                        }
                    ]
                ),
                encoding="utf-8",
            )
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                code = main(["--batch", str(bad_keys)])
            self.assertEqual(code, 2)
            self.assertIn("unknown fields: fee", err.getvalue())

            not_list = Path(tmp) / "not_list.json"
            not_list.write_text(json.dumps({"model": "RTX"}), encoding="utf-8")
            err2 = io.StringIO()
            with contextlib.redirect_stderr(err2):
                code2 = main(["--batch", str(not_list)])
            self.assertEqual(code2, 2)
            self.assertIn("must be a list", err2.getvalue())

    def test_cli_subprocess_e2e_checks(self) -> None:
        zero_proc = subprocess.run(
            [sys.executable, str(CLI_PATH), "--model", "Test", "--median", "0", "--buy", "1000"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(zero_proc.returncode, 2)
        self.assertIn("market_median_rub must be positive", zero_proc.stderr)

        fee_proc = subprocess.run(
            [
                sys.executable,
                str(CLI_PATH),
                "--model",
                "RTX 4070",
                "--median",
                "55000",
                "--buy",
                "39500",
                "--fee-rate",
                "0.09",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(fee_proc.returncode, 0)
        self.assertIn("Fee 9%", fee_proc.stdout)
        self.assertNotIn("Fee 7%", fee_proc.stdout)


if __name__ == "__main__":
    unittest.main()
