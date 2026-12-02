from avito_margin_cli import DealInput, evaluate_deal


def test_iphone_retail_local() -> None:
    res = evaluate_deal(
        DealInput(
            model="iPhone 16 Pro Max 512GB",
            mode="retail",
            market_median_rub=65_000,
            buy_price_rub=49_500,
            shipping_rub=0,
            repair_cost_rub=0,
        )
    )
    assert res.avito_fee_rub == 4_550
    assert res.net_profit_rub == 10_950
    assert res.roi_pct == 22.1
    assert res.verdict == "BUY"


def test_ps5_pro_intercity() -> None:
    res = evaluate_deal(
        DealInput(
            model="PS5 Pro",
            mode="retail",
            market_median_rub=110_000,
            buy_price_rub=75_000,
            shipping_rub=1_000,
            repair_cost_rub=0,
        )
    )
    assert res.avito_fee_rub == 7_700
    assert res.net_profit_rub == 26_300
    assert res.verdict == "BUY"


def test_steam_deck_repair_mode() -> None:
    res = evaluate_deal(
        DealInput(
            model="Steam Deck OLED",
            mode="repair",
            market_median_rub=53_000,
            buy_price_rub=26_000,
            shipping_rub=0,
            repair_cost_rub=11_000,
        )
    )
    assert res.avito_fee_rub == 3_710
    assert res.net_profit_rub == 12_290
    assert res.verdict == "BUY"


def test_macbook_donor_mode() -> None:
    res = evaluate_deal(
        DealInput(
            model="MacBook Pro 14 M1 Pro",
            mode="donor",
            market_median_rub=81_000,
            buy_price_rub=18_000,
        )
    )
    assert res.gross_revenue_rub == 28_350
    assert res.net_profit_rub == 10_350
    assert res.verdict == "BUY"


def test_overpriced_deal_is_skipped() -> None:
    res = evaluate_deal(
        DealInput(
            model="MacBook Pro 14 M1 Pro",
            mode="donor",
            market_median_rub=81_000,
            buy_price_rub=30_500,
        )
    )
    assert res.net_profit_rub == -2_150
    assert res.verdict == "SKIP"
