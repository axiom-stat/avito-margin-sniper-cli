"""avito_margin_cli.py - CLI-инструмент расчета чистой маржи выкупа б/у электроники

Считает чистую прибыль, ROI и безопасный потолок цены входа (MaxBuy) для трех
режимов работы (retail / repair / donor) с учетом комиссий Авито (5% / 7% / 9%)
и маркетплейсов (Ozon, Wildberries, Яндекс Маркет), налогов (НПД / УСН),
доставки и бюджета ремонта
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import asdict, dataclass, fields
from pathlib import Path
from typing import Literal

Mode = Literal["retail", "repair", "donor"]
Platform = Literal[
    "avito_electronics_7",
    "avito_pc_parts_9",
    "avito_5",
    "ozon_fbo",
    "wb_fbs",
    "yandex_market",
    "custom",
]
TaxPreset = Literal["none", "npd_4", "npd_6", "usn_6", "usn_15_profit"]
TaxBase = Literal["none", "revenue", "profit"]
Verdict = Literal["BUY", "NEGOTIATE", "SKIP"]

DEFAULT_PLATFORM: Platform = "avito_electronics_7"
DEFAULT_TAX_PRESET: TaxPreset = "none"
DEFAULT_TARGET_PROFIT_RUB = 8_000
DEFAULT_MIN_ROI_PCT = 18.0
DEFAULT_DONOR_RECOVERY_SHARE = 0.35
DEFAULT_DONOR_MAX_BUY_SHARE = 0.25

PLATFORM_FEE_RATES: dict[Platform, float | None] = {
    "avito_electronics_7": 0.07,
    "avito_pc_parts_9": 0.09,
    "avito_5": 0.05,
    "ozon_fbo": 0.15,
    "wb_fbs": 0.15,
    "yandex_market": 0.14,
    "custom": None,
}

TAX_PRESETS: dict[TaxPreset, tuple[float, TaxBase]] = {
    "none": (0.0, "none"),
    "npd_4": (0.04, "revenue"),
    "npd_6": (0.06, "revenue"),
    "usn_6": (0.06, "revenue"),
    "usn_15_profit": (0.15, "profit"),
}


@dataclass(frozen=True)
class DealInput:
    model: str
    mode: Mode
    market_median_rub: int
    buy_price_rub: int
    shipping_rub: int = 0
    repair_cost_rub: int = 0
    platform: Platform = DEFAULT_PLATFORM
    fee_rate: float | None = None
    tax_preset: TaxPreset = DEFAULT_TAX_PRESET
    tax_rate: float | None = None
    donor_recovery_share: float = DEFAULT_DONOR_RECOVERY_SHARE
    donor_max_buy_share: float = DEFAULT_DONOR_MAX_BUY_SHARE


@dataclass(frozen=True)
class DealResult:
    model: str
    mode: Mode
    platform: Platform
    gross_revenue_rub: int
    fee_rate: float
    platform_fee_rub: int
    tax_preset: TaxPreset
    tax_base: TaxBase
    tax_rate: float
    tax_rub: int
    shipping_rub: int
    repair_cost_rub: int
    buy_price_rub: int
    total_invested_rub: int
    net_profit_rub: int
    roi_pct: float
    max_buy_for_target_profit_rub: int
    target_profit_rub: int
    min_roi_pct: float
    verdict: Verdict


ALLOWED_DEAL_FIELDS: frozenset[str] = frozenset(f.name for f in fields(DealInput))
REQUIRED_DEAL_FIELDS: tuple[str, ...] = ("model", "mode", "market_median_rub", "buy_price_rub")


def _fmt_pct(rate: float) -> str:
    pct = round(rate * 100.0, 2)
    text = f"{pct:.2f}".rstrip("0").rstrip(".")
    return f"{text}%"


def evaluate_deal(
    deal: DealInput,
    target_profit_rub: int = DEFAULT_TARGET_PROFIT_RUB,
    min_roi_pct: float = DEFAULT_MIN_ROI_PCT,
) -> DealResult:
    if not isinstance(deal.model, str) or not deal.model.strip():
        raise ValueError("model must be a non-empty string")
    if deal.mode not in ("retail", "repair", "donor"):
        raise ValueError("mode must be one of: retail, repair, donor")
    if deal.platform not in PLATFORM_FEE_RATES:
        raise ValueError(f"unknown platform: {deal.platform}")
    if deal.tax_preset not in TAX_PRESETS:
        raise ValueError(f"unknown tax_preset: {deal.tax_preset}")
    if isinstance(deal.market_median_rub, bool) or not isinstance(deal.market_median_rub, int) or deal.market_median_rub <= 0:
        raise ValueError("market_median_rub must be positive")
    if isinstance(deal.buy_price_rub, bool) or not isinstance(deal.buy_price_rub, int) or deal.buy_price_rub <= 0:
        raise ValueError("buy_price_rub must be positive")
    if (
        isinstance(deal.shipping_rub, bool)
        or not isinstance(deal.shipping_rub, int)
        or isinstance(deal.repair_cost_rub, bool)
        or not isinstance(deal.repair_cost_rub, int)
        or deal.shipping_rub < 0
        or deal.repair_cost_rub < 0
    ):
        raise ValueError("shipping_rub and repair_cost_rub must be non-negative")
    if isinstance(target_profit_rub, bool) or not isinstance(target_profit_rub, int) or target_profit_rub < 0:
        raise ValueError("target_profit_rub must be non-negative")
    if (
        isinstance(min_roi_pct, bool)
        or not isinstance(min_roi_pct, (int, float))
        or not math.isfinite(min_roi_pct)
        or min_roi_pct < 0.0
    ):
        raise ValueError("min_roi_pct must be non-negative")
    if (
        isinstance(deal.donor_recovery_share, bool)
        or not isinstance(deal.donor_recovery_share, (int, float))
        or not math.isfinite(deal.donor_recovery_share)
        or not (0.0 < deal.donor_recovery_share <= 1.0)
    ):
        raise ValueError("donor_recovery_share must be in (0.0, 1.0]")
    if (
        isinstance(deal.donor_max_buy_share, bool)
        or not isinstance(deal.donor_max_buy_share, (int, float))
        or not math.isfinite(deal.donor_max_buy_share)
        or not (0.0 < deal.donor_max_buy_share <= 1.0)
    ):
        raise ValueError("donor_max_buy_share must be in (0.0, 1.0]")

    if deal.fee_rate is not None:
        if (
            isinstance(deal.fee_rate, bool)
            or not isinstance(deal.fee_rate, (int, float))
            or not math.isfinite(deal.fee_rate)
            or not (0.0 <= deal.fee_rate <= 0.5)
        ):
            raise ValueError("fee_rate must be in [0.0, 0.5]")
        resolved_fee_rate = float(deal.fee_rate)
    else:
        preset_fee = PLATFORM_FEE_RATES[deal.platform]
        if preset_fee is None:
            raise ValueError("custom platform requires explicit fee_rate")
        resolved_fee_rate = preset_fee

    if deal.tax_rate is not None:
        if (
            isinstance(deal.tax_rate, bool)
            or not isinstance(deal.tax_rate, (int, float))
            or not math.isfinite(deal.tax_rate)
            or not (0.0 <= deal.tax_rate <= 0.5)
        ):
            raise ValueError("tax_rate must be in [0.0, 0.5]")
        resolved_tax_rate = float(deal.tax_rate)
        if resolved_tax_rate == 0.0:
            tax_base: TaxBase = "none"
        elif deal.tax_preset == "usn_15_profit":
            tax_base = "profit"
        else:
            tax_base = "revenue"
    else:
        resolved_tax_rate, tax_base = TAX_PRESETS[deal.tax_preset]

    if deal.mode == "donor":
        gross_revenue = round(deal.market_median_rub * deal.donor_recovery_share)
        applied_fee_rate = 0.0
        platform_fee = 0
    else:
        gross_revenue = deal.market_median_rub
        applied_fee_rate = resolved_fee_rate
        platform_fee = round(gross_revenue * applied_fee_rate)

    pre_tax_profit = (
        gross_revenue
        - platform_fee
        - deal.shipping_rub
        - deal.repair_cost_rub
        - deal.buy_price_rub
    )

    if tax_base == "none" or resolved_tax_rate == 0.0:
        tax_rub = 0
        net_profit = pre_tax_profit
    elif tax_base == "revenue":
        tax_rub = round(gross_revenue * resolved_tax_rate)
        net_profit = pre_tax_profit - tax_rub
    else:
        tax_rub = round(pre_tax_profit * resolved_tax_rate) if pre_tax_profit > 0 else 0
        net_profit = pre_tax_profit - tax_rub

    if tax_base == "profit" and resolved_tax_rate > 0.0:
        required_pre_tax = math.ceil(target_profit_rub / (1.0 - resolved_tax_rate))
        max_buy_raw = (
            gross_revenue
            - platform_fee
            - deal.shipping_rub
            - deal.repair_cost_rub
            - required_pre_tax
        )
    elif tax_base == "revenue":
        max_buy_raw = (
            gross_revenue
            - platform_fee
            - tax_rub
            - deal.shipping_rub
            - deal.repair_cost_rub
            - target_profit_rub
        )
    else:
        max_buy_raw = (
            gross_revenue
            - platform_fee
            - deal.shipping_rub
            - deal.repair_cost_rub
            - target_profit_rub
        )

    if deal.mode == "donor":
        max_buy_raw = min(
            round(deal.market_median_rub * deal.donor_max_buy_share),
            max_buy_raw,
        )

    max_buy = max(0, max_buy_raw)
    total_invested = deal.buy_price_rub + deal.shipping_rub + deal.repair_cost_rub
    roi_pct = round((net_profit / total_invested) * 100.0, 1) if total_invested > 0 else 0.0

    if net_profit >= target_profit_rub and roi_pct >= min_roi_pct:
        verdict: Verdict = "BUY"
    elif net_profit > 0:
        verdict = "NEGOTIATE"
    else:
        verdict = "SKIP"

    return DealResult(
        model=deal.model.strip(),
        mode=deal.mode,
        platform=deal.platform,
        gross_revenue_rub=gross_revenue,
        fee_rate=applied_fee_rate,
        platform_fee_rub=platform_fee,
        tax_preset=deal.tax_preset,
        tax_base=tax_base,
        tax_rate=resolved_tax_rate,
        tax_rub=tax_rub,
        shipping_rub=deal.shipping_rub,
        repair_cost_rub=deal.repair_cost_rub,
        buy_price_rub=deal.buy_price_rub,
        total_invested_rub=total_invested,
        net_profit_rub=net_profit,
        roi_pct=roi_pct,
        max_buy_for_target_profit_rub=max_buy,
        target_profit_rub=target_profit_rub,
        min_roi_pct=min_roi_pct,
        verdict=verdict,
    )


def format_report(results: list[DealResult]) -> str:
    if not results:
        return "No deals to evaluate"

    non_donor_rates = {r.fee_rate for r in results if r.mode != "donor"}
    unique_fee_rates = non_donor_rates if non_donor_rates else {0.0}
    single_fee = len(unique_fee_rates) == 1
    if single_fee:
        fee_header = f"Fee {_fmt_pct(next(iter(unique_fee_rates)))}"
        fee_cells = [str(r.platform_fee_rub) for r in results]
    else:
        fee_header = "Fee"
        fee_cells = [f"{r.platform_fee_rub} ({_fmt_pct(r.fee_rate)})" for r in results]

    unique_taxes = {(r.tax_base, r.tax_rate) for r in results}
    single_tax = len(unique_taxes) == 1
    if single_tax:
        t_base, t_rate = next(iter(unique_taxes))
        suffix = "P" if t_base == "profit" and t_rate > 0.0 else ""
        tax_header = f"Tax {_fmt_pct(t_rate)}{suffix}"
        tax_cells = [str(r.tax_rub) for r in results]
    else:
        tax_header = "Tax"
        tax_cells = [
            f"{r.tax_rub} ({_fmt_pct(r.tax_rate)}{'P' if r.tax_base == 'profit' and r.tax_rate > 0.0 else ''})"
            for r in results
        ]

    buy_cells = [str(r.buy_price_rub) for r in results]
    net_cells = [f"+{r.net_profit_rub}" if r.net_profit_rub > 0 else str(r.net_profit_rub) for r in results]
    roi_cells = [f"{r.roi_pct:.1f}%" for r in results]
    max_buy_cells = [str(r.max_buy_for_target_profit_rub) for r in results]

    model_w = max(24, max(len(r.model) for r in results))
    mode_w = max(6, max(len(r.mode) for r in results))
    buy_w = max(8, len("Buy"), max(len(c) for c in buy_cells))
    fee_w = max(7, len(fee_header), max(len(c) for c in fee_cells))
    tax_w = max(6, len(tax_header), max(len(c) for c in tax_cells))
    net_w = max(9, len("Net"), max(len(c) for c in net_cells))
    roi_w = max(6, len("ROI"), max(len(c) for c in roi_cells))
    max_buy_w = max(8, len("MaxBuy"), max(len(c) for c in max_buy_cells))
    verdict_w = max(7, max(len(r.verdict) for r in results))

    header_full = (
        f"{'Model':<{model_w}} | {'Mode':<{mode_w}} | {'Buy':>{buy_w}} | "
        f"{fee_header:>{fee_w}} | {tax_header:>{tax_w}} | {'Net':>{net_w}} | "
        f"{'ROI':>{roi_w}} | {'MaxBuy':>{max_buy_w}} | {'Verdict':<{verdict_w}}"
    )
    sep = "-" * len(header_full)
    rows = [header_full.rstrip(), sep]

    for r, buy_s, fee_s, tax_s, net_s, roi_s, max_buy_s in zip(
        results, buy_cells, fee_cells, tax_cells, net_cells, roi_cells, max_buy_cells
    ):
        line = (
            f"{r.model:<{model_w}} | {r.mode:<{mode_w}} | {buy_s:>{buy_w}} | "
            f"{fee_s:>{fee_w}} | {tax_s:>{tax_w}} | {net_s:>{net_w}} | "
            f"{roi_s:>{roi_w}} | {max_buy_s:>{max_buy_w}} | {r.verdict}"
        )
        rows.append(line)

    return "\n".join(rows)


def _load_batch_deals(path: Path, args: argparse.Namespace) -> list[DealInput]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("batch JSON must be a list of deal objects")

    deals: list[DealInput] = []
    for idx, item in enumerate(raw, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"deal #{idx} must be a JSON object")
        unknown = set(item) - ALLOWED_DEAL_FIELDS
        if unknown:
            raise ValueError(f"deal #{idx} has unknown fields: {', '.join(sorted(unknown))}")
        missing = [k for k in REQUIRED_DEAL_FIELDS if k not in item]
        if missing:
            raise ValueError(f"deal #{idx} missing required fields: {', '.join(missing)}")

        merged = dict(item)
        merged.setdefault("platform", args.platform)
        merged.setdefault("fee_rate", args.fee_rate)
        merged.setdefault("tax_preset", args.tax_preset)
        merged.setdefault("tax_rate", args.tax_rate)
        deals.append(DealInput(**merged))

    return deals


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description=(
            "Unit economics CLI for used electronics resale on Avito (5% / 7% / 9%) "
            "and Russian marketplaces with NPD/USN tax presets"
        )
    )
    p.add_argument("--batch", type=Path, default=None, help="Path to JSON file with a list of deals")
    p.add_argument("--model", type=str, default=None, help="Device model name")
    p.add_argument("--mode", choices=("retail", "repair", "donor"), default="retail", help="Deal scenario")
    p.add_argument(
        "--platform",
        choices=tuple(PLATFORM_FEE_RATES),
        default=DEFAULT_PLATFORM,
        help="Marketplace fee preset",
    )
    p.add_argument("--fee-rate", type=float, default=None, help="Custom fee rate 0.0..0.5 (overrides platform)")
    p.add_argument(
        "--tax-preset",
        choices=tuple(TAX_PRESETS),
        default=DEFAULT_TAX_PRESET,
        help="Tax regime preset",
    )
    p.add_argument("--tax-rate", type=float, default=None, help="Custom tax rate 0.0..0.5 (overrides preset)")
    p.add_argument("--median", type=int, default=None, help="Market resale median in RUB")
    p.add_argument("--buy", type=int, default=None, help="Buy price in RUB")
    p.add_argument("--shipping", type=int, default=0, help="Shipping / logistics cost in RUB")
    p.add_argument("--repair", type=int, default=0, help="Repair parts and labor budget in RUB")
    p.add_argument(
        "--target-profit",
        type=int,
        default=DEFAULT_TARGET_PROFIT_RUB,
        help="Target net profit for BUY verdict and MaxBuy in RUB",
    )
    p.add_argument(
        "--min-roi",
        type=float,
        default=DEFAULT_MIN_ROI_PCT,
        help="Minimum ROI percentage for BUY verdict",
    )
    p.add_argument("--json", action="store_true", dest="as_json", help="Print JSON array output")
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.batch is not None:
            deals = _load_batch_deals(args.batch, args)
        elif any(v is not None for v in (args.model, args.median, args.buy)):
            missing = [
                flag
                for flag, val in (("--model", args.model), ("--median", args.median), ("--buy", args.buy))
                if val is None
            ]
            if missing:
                parser.error(f"Missing required argument(s) for single deal: {', '.join(missing)}")
            deals = [
                DealInput(
                    model=args.model,
                    mode=args.mode,
                    market_median_rub=args.median,
                    buy_price_rub=args.buy,
                    shipping_rub=args.shipping,
                    repair_cost_rub=args.repair,
                    platform=args.platform,
                    fee_rate=args.fee_rate,
                    tax_preset=args.tax_preset,
                    tax_rate=args.tax_rate,
                )
            ]
        else:
            parser.error("Provide either --batch <file.json> or --model, --median, and --buy")

        results = [
            evaluate_deal(
                d,
                target_profit_rub=args.target_profit,
                min_roi_pct=args.min_roi,
            )
            for d in deals
        ]
    except (OSError, json.JSONDecodeError, ValueError, TypeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.as_json:
        print(json.dumps([asdict(r) for r in results], ensure_ascii=False, indent=2))
    else:
        print(format_report(results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
