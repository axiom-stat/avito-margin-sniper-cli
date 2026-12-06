# avito-margin-sniper-cli

[![CI](https://github.com/axiom-stat/avito-margin-sniper-cli/actions/workflows/ci.yml/badge.svg)](https://github.com/axiom-stat/avito-margin-sniper-cli/actions/workflows/ci.yml)
[![Pages](https://github.com/axiom-stat/avito-margin-sniper-cli/actions/workflows/pages.yml/badge.svg)](https://axiom-stat.github.io/avito-margin-sniper-cli/)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-111315)
![License MIT](https://img.shields.io/badge/license-MIT-0E6642)

Утилита командной строки и мобильный веб-инструмент на чистом Python 3.10+ (стандартная библиотека, 0 внешних зависимостей) для оценки юнит-экономики выкупа б/у электроники. Считает чистую прибыль, ROI и безопасный потолок цены входа (`MaxBuy`) для трех режимов (`retail`, `repair`, `donor`) с учетом комиссий Авито (5% / 7% / 9%) и маркетплейсов (Ozon, Wildberries, Яндекс Маркет), налогов (НПД 4% / 6%, УСН 6% и УСН 15% с прибыли), логистики и ремонта

Веб-инструмент для телефона (работает прямо в браузере без установки Python + встроенный декодер Apple A-кодов): **[Открыть инструмент на GitHub Pages](https://axiom-stat.github.io/avito-margin-sniper-cli/)**

## Установка и быстрый старт

Запуск без установки напрямую из корня репозитория:

```bash
# Пакетный расчет по примерам вторичного рынка 2026 года
python3 avito_margin_cli.py --batch examples/deals_2026.json

# Пакетный расчет с налогом НПД 6% и выводом в JSON
python3 avito_margin_cli.py --batch examples/deals_2026.json --tax-preset npd_6 --json

# Одиночная сделка: видеокарта RTX 4070 (9% комиссия комплектующих ПК + пересыл)
python3 avito_margin_cli.py --model "RTX 4070 12GB" --platform avito_pc_parts_9 --median 55000 --buy 39500 --shipping 1000

# Проверка маржи под УСН 15% (Доходы минус расходы) и порогом ROI 20%
python3 avito_margin_cli.py --model "iPhone 16 Pro Max 512GB" --median 120000 --buy 93000 --tax-preset usn_15_profit --min-roi 20

# Режим ремонта (замена экрана Steam Deck OLED)
python3 avito_margin_cli.py --model "Steam Deck OLED" --mode repair --median 53000 --buy 26000 --repair 11000

# Режим донора (разбор битого MacBook Pro 14 M1 Pro, 35% ликвидных узлов)
python3 avito_margin_cli.py --model "MacBook Pro 14 M1 Pro" --mode donor --median 81000 --buy 18000
```

Установка консольной команды `avito-margin` локально:

```bash
pip install -e .
avito-margin --batch examples/deals_2026.json
```

## Пример вывода

```text
Model                    | Mode   |      Buy |       Fee | Tax 0% |       Net |    ROI |   MaxBuy | Verdict
-------------------------------------------------------------------------------------------------------------
iPhone 16 Pro Max 512GB  | retail |    93000 | 8400 (7%) |      0 |    +18600 |  20.0% |   103600 | BUY
RTX 4070 12GB            | retail |    39500 | 4950 (9%) |      0 |     +9550 |  23.6% |    41050 | BUY
PS5 Pro 2TB              | retail |    61500 | 5740 (7%) |      0 |    +13760 |  22.0% |    67260 | BUY
Steam Deck OLED (screen) | repair |    26000 | 3710 (7%) |      0 |    +12290 |  33.2% |    30290 | BUY
MacBook Pro 14 M1 Pro    | donor  |    18000 |    0 (0%) |      0 |    +10350 |  57.5% |    20250 | BUY
MacBook Air 13 M2 8GB    | retail |    52000 | 4410 (7%) |      0 |     +6590 |  12.7% |    50590 | NEGOTIATE
```

## Пресеты площадок и налогов

| Флаг `--platform` | Ставка по умолчанию | Назначение |
| :--- | :--- | :--- |
| `avito_electronics_7` | `7%` | Авито Доставка: смартфоны, ноутбуки, консоли |
| `avito_pc_parts_9` | `9%` | Авито Доставка: комплектующие ПК и видеокарты |
| `avito_5` | `5%` | Авито Доставка: базовый / льготный тариф |
| `ozon_fbo` | `15%` | Ozon FBO (базовый ориентир, уточняется через `--fee-rate`) |
| `wb_fbs` | `15%` | Wildberries FBS (базовый ориентир, уточняется через `--fee-rate`) |
| `yandex_market` | `14%` | Яндекс Маркет (базовый ориентир, уточняется через `--fee-rate`) |
| `custom` | задается `--fee-rate` | Любая ставка в диапазоне `0.0..0.5` |

| Флаг `--tax-preset` | Ставка | База налога |
| :--- | :--- | :--- |
| `none` | `0%` | Без налога |
| `npd_4` | `4%` | Валовая выручка (продажа физлицам) |
| `npd_6` | `6%` | Валовая выручка (продажа ИП / юрлицам) |
| `usn_6` | `6%` | Валовая выручка (УСН Доходы) |
| `usn_15_profit` | `15%` | Прибыль до налога (УСН Доходы минус расходы, `0` при убытке) |

Любую ставку можно уточнить вручную через `--fee-rate` и `--tax-rate`, а пороги вердикта `BUY` задать через `--target-profit` (по умолчанию `8000`) и `--min-roi` (по умолчанию `18.0`)

## Тесты

```bash
python3 -m unittest discover -v
```

## English Summary

Zero-dependency Python 3.10+ CLI and static GitHub Pages mobile tool for evaluating net profit, ROI, and safe buy ceilings (`MaxBuy`) on used electronics across Avito (5% / 7% / 9%) and Russian marketplaces, with NPD/USN tax presets and an offline Apple Model Number (A-code) lookup table

## О проекте

Репозиторий решает задачу быстрой оценки юнит-экономики сделки в консоли и с телефона. Проект развивается командой [AviSniper](https://avisniper.ru/), а примеры расчетов и живая лента сделок публикуются в канале [@avisniper_live](https://t.me/avisniper_live) и боте [@AviSniperRuBot](https://t.me/AviSniperRuBot?start=github_cli)

## License

MIT
