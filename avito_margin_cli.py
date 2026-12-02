"""avito_margin_cli.py - CLI-калькулятор чистой маржи выкупа б/у электроники на Авито.

Считает чистую прибыль, ROI и максимальный безопасный потолок входа
для трех режимов работы (showcase / repair / donor) с учетом 7% комиссии
Авито Доставки, межгородского пересыла и бюджета ремонта.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

Mode = Literal["retail", "repair", "donor"]

AVITO_DELIVERY_FEE_RATE = 0.07
DEFAULT_DONOR_RECOVERY_SHARE = 0.35
DEFAULT_DONOR_MAX_BUY_SHARE = 0.25


@dataclass(frozen=True)
class DealInput:
    model: str
    mode: Mode
    market_median_rub: int
    buy_price_rub: int
    shipping_rub: int = 0
    repair_cost_rub: int = 0
    fee_rate: float = AVITO_DELIVERY_FEE_RATE
    donor_recovery_share: float = DEFAULT_DONOR_RECOVERY_SHARE


@dataclass(frozen=True)
class DealResult:
    model: str
    mode: Mode
    gross_revenue_rub: int
    avito_fee_rub: int
    shipping_rub: int
    repair_cost_rub: int
    buy_price_rub: int
    net_profit_rub: int
    roi_pct: float
    max_buy_for_target_profit_rub: int
    verdict: str


def evaluate_deal(deal: DealInput, target_profit_rub: int = 8_000) -> DealResult:
    if deal.market_median_rub <= 0:
        raise ValueError("market_median_rub must be positive")
    if deal.buy_price_rub <= 0:
        raise ValueError("buy_price_rub must be positive")
    if deal.shipping_rub < 0 or deal.repair_cost_rub < 0:
        raise ValueError("shipping_rub and repair_cost_rub must be non-negative")

    if deal.mode == "donor":
        gross_revenue = round(deal.market_median_rub * deal.donor_recovery_share)
        avito_fee = 0
        net_profit = gross_revenue - deal.buy_price_rub - deal.shipping_rub - deal.repair_cost_rub
        max_buy = min(
            round(deal.market_median_rub * DEFAULT_DONOR_MAX_BUY_SHARE),
            gross_revenue - deal.shipping_rub - deal.repair_cost_rub - target_profit_rub,
        )
    else:
        gross_revenue = deal.market_median_rub
        avito_fee = round(gross_revenue * deal.fee_rate)
        net_profit = (
            gross_revenue
            - avito_fee
            - deal.shipping_rub
            - deal.repair_cost_rub
            - deal.buy_price_rub
        )
        max_buy = (
            gross_revenue
            - avito_fee
            - deal.shipping_rub
            - deal.repair_cost_rub
            - target_profit_rub
        )

    total_invested = deal.buy_price_rub + deal.shipping_rub + deal.repair_cost_rub
    roi_pct = round((net_profit / total_invested) * 100.0, 1) if total_invested > 0 else 0.0

    if net_profit >= target_profit_rub and roi_pct >= 18.0:
        verdict = "BUY"
    elif net_profit > 0:
        verdict = "NEGOTIATE"
    else:
        verdict = "SKIP"

    return DealResult(
        model=deal.model,
        mode=deal.mode,
        gross_revenue_rub=gross_revenue,
        avito_fee_rub=avito_fee,
        shipping_rub=deal.shipping_rub,
        repair_cost_rub=deal.repair_cost_rub,
        buy_price_rub=deal.buy_price_rub,
        net_profit_rub=net_profit,
        roi_pct=roi_pct,
        max_buy_for_target_profit_rub=max(0, max_buy),
        verdict=verdict,
    )


def format_report(results: list[DealResult]) -> str:
    header = (
        f"{'Model':<26} | {'Mode':<8} | {'Buy':>8} | {'Fee 7%':>7} | "
        f"{'Net':>9} | {'ROI':>6} | {'MaxBuy':>8} | {'Verdict':<9}"
    )
    sep = "-" * len(header)
    rows = [header, sep]
    for r in results:
        sign = "+" if r.net_profit_rub > 0 else ""
        net_str = f"{sign}{r.net_profit_rub}"
        rows.append(
            f"{r.model:<26} | {r.mode:<8} | {r.buy_price_rub:>8} | {r.avito_fee_rub:>7} | "
            f"{net_str:>9} | {r.roi_pct:>5.1f}% | {r.max_buy_for_target_profit_rub:>8} | {r.verdict:<9}"
        )
    return "\n".join(rows)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Calculate clean resale margin for used electronics on Avito (7% fee, shipping, repair)."
    )
    p.add_argument("--batch", type=Path, help="Path to JSON file with a list of deals")
    p.add_argument("--model", type=str, help="Device model name")
    p.add_argument("--mode", choices=("retail", "repair", "donor"), default="retail")
    p.add_argument("--median", type=int, help="Market resale median in RUB")
    p.add_argument("--buy", type=int, help="Listing buy price in RUB")
    p.add_argument("--shipping", type=int, default=0, help="Intercity shipping in RUB (0 local / 1000 RF)")
    p.add_argument("--repair", type=int, default=0, help="Repair parts and work budget in RUB")
    p.add_argument("--target-profit", type=int, default=8_000, help="Minimum target net profit in RUB")
    p.add_argument("--json", action="store_true", dest="as_json", help="Print JSON output")
    return p


def main() -> int:
    args = build_parser().parse_args()
    deals: list[DealInput] = []

    if args.batch:
        raw = json.loads(args.batch.read_text(encoding="utf-8"))
        for item in raw:
            deals.append(DealInput(**item))
    elif args.model and args.median and args.buy:
        deals.append(
            DealInput(
                model=args.model,
                mode=args.mode,
                market_median_rub=args.median,
                buy_price_rub=args.buy,
                shipping_rub=args.shipping,
                repair_cost_rub=args.repair,
            )
        )
    else:
        raise SystemExit("Provide either --batch <file.json> or --model, --median, and --buy")

    results = [evaluate_deal(d, target_profit_rub=args.target_profit) for d in deals]
    if args.as_json:
        print(json.dumps([asdict(r) for r in results], ensure_ascii=False, indent=2))
    else:
        print(format_report(results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
