<div align="center">

<p>
  <a href="#веб-инструмент-без-установки-python"><strong>Русский</strong></a> &middot;
  <a href="#english-summary">English</a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg" />
  <img alt="avito-margin-sniper-cli: расчет юнит-экономики и декодер A-кодов Apple" src="./assets/hero-dark.svg" width="880" />
</picture>

<br />

<h3>Утилита на чистом Python 3.10+ (0 зависимостей) и мобильный веб-инструмент для точного расчета чистой прибыли, ROI и безопасного потолка выкупа б/у электроники + оффлайн-декодер 140 A-кодов Apple</h3>

<p>
  <a href="https://github.com/axiom-stat/avito-margin-sniper-cli/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/axiom-stat/avito-margin-sniper-cli/ci.yml?style=for-the-badge&label=CI&logo=githubactions&logoColor=white" alt="CI Status" /></a>
  <a href="https://axiom-stat.github.io/avito-margin-sniper-cli/"><img src="https://img.shields.io/github/actions/workflow/status/axiom-stat/avito-margin-sniper-cli/pages.yml?style=for-the-badge&label=Pages&logo=githubpages&logoColor=white" alt="Pages Status" /></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/Tests-18%20Passing-16A34A?style=for-the-badge" alt="18 Tests" />
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-1F2937?style=for-the-badge" alt="MIT License" /></a>
</p>

<p>
  <a href="https://axiom-stat.github.io/avito-margin-sniper-cli/"><img src="https://img.shields.io/badge/Открыть%20веб--инструмент-GitHub%20Pages-059669?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Открыть веб-инструмент" /></a>
  <a href="https://t.me/avisniper_live"><img src="https://img.shields.io/badge/Канал%20сделок-@avisniper__live-26A5E4?style=for-the-badge&logo=telegram&logoColor=white" alt="Канал @avisniper_live" /></a>
  <a href="https://t.me/AviSniperRuBot?start=github_cli"><img src="https://img.shields.io/badge/Telegram--бот-@AviSniperRuBot-0EA5E9?style=for-the-badge&logo=telegram&logoColor=white" alt="Бот @AviSniperRuBot" /></a>
</p>

<p>
  <a href="#веб-инструмент-без-установки-python">Веб-инструмент</a> &middot;
  <a href="#что-умеет-v20">Возможности</a> &middot;
  <a href="#быстрый-старт-в-консоли">Быстрый старт CLI</a> &middot;
  <a href="#пресеты-площадок-и-налогов">Площадки и налоги</a> &middot;
  <a href="#о-проекте">О проекте</a>
</p>

</div>

---

## Веб-инструмент без установки Python

<div align="center">
  <a href="https://axiom-stat.github.io/avito-margin-sniper-cli/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./assets/workbench-preview-dark.png" />
      <source media="(prefers-color-scheme: light)" srcset="./assets/workbench-preview.png" />
      <img src="./assets/workbench-preview-dark.png" alt="Веб-инструмент avito-margin-sniper v2.0 для расчета чистой маржи и потолка выкупа" width="880" />
    </picture>
  </a>
  <br />
  <sub>Нажмите на скриншот, чтобы открыть мобильную версию на <a href="https://axiom-stat.github.io/avito-margin-sniper-cli/">axiom-stat.github.io/avito-margin-sniper-cli</a> (100% паритет расчетов с Python CLI + встроенный справочник 140 A-кодов Apple)</sub>
</div>

> [!TIP]
> Инструмент открывается прямо с телефона на сделке: мгновенно считает чистую маржу после комиссии площадки, налогов, доставки и ремонта, показывает максимальную безопасную цену выкупа (`MaxBuy`) и расшифровывает коды Apple (`A2442`, `A2849`, `A2992`, `A3102`, `A3114`, `A3296` и еще `134` модели) без интернета

## Что умеет v2.0

| Модуль | Что закрывает на практике |
| :--- | :--- |
| **Три режима выкупа** | `retail` (витрина / быстрая перепродажа), `repair` (выкуп под замену экрана, АКБ или платы) и `donor` (разбор битой техники на ликвидные узлы) |
| **7 пресетов площадок** | Авито Доставка (`5%`, `7%`, `9%` под комплектующие ПК), Ozon FBO (`15%`), Wildberries FBS (`15%`), Яндекс Маркет (`14%`) и произвольная ставка `--fee-rate` |
| **5 налоговых режимов** | Без налога, НПД `4%` / `6%`, УСН `6%` с выручки и УСН `15%` с прибыли (`Доходы минус расходы`) с точным алгебраическим расчетом `MaxBuy` |
| **Декодер 140 A-кодов Apple** | Встроенная оффлайн-база во вкладке `А-коды Apple`: `58` моделей iPhone 12-16, `20` MacBook M1-M4, `37` iPad и `25` Apple Watch с переносом модели в расчет в 1 клик |

## Быстрый старт в консоли

Запуск без установки напрямую из корня репозитория (только стандартная библиотека Python 3.10+):

```bash
# Пакетный расчет по примерам вторичного рынка 2026 года
python3 avito_margin_cli.py --batch examples/deals_2026.json

# Видеокарта RTX 4070 (9% комиссия комплектующих ПК + пересыл 1000 RUB)
python3 avito_margin_cli.py --model "RTX 4070 12GB" --platform avito_pc_parts_9 --median 55000 --buy 39500 --shipping 1000

# Проверка маржи под УСН 15% (Доходы минус расходы) и порогом ROI 20%
python3 avito_margin_cli.py --model "iPhone 16 Pro Max 512GB" --median 120000 --buy 93000 --tax-preset usn_15_profit --min-roi 20

# Режим ремонта (замена экрана Steam Deck OLED) и режим донора (MacBook Pro 14 M1 Pro)
python3 avito_margin_cli.py --model "Steam Deck OLED" --mode repair --median 53000 --buy 26000 --repair 11000
python3 avito_margin_cli.py --model "MacBook Pro 14 M1 Pro" --mode donor --median 81000 --buy 18000
```

Установка консольной команды `avito-margin`:

```bash
pip install -e .
avito-margin --batch examples/deals_2026.json --tax-preset npd_6 --json
```

<details>
<summary><strong>Пример табличного вывода CLI (нажмите, чтобы развернуть)</strong></summary>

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

</details>

## Пресеты площадок и налогов

<details>
<summary><strong>Таблица всех флагов <code>--platform</code>, <code>--tax-preset</code> и параметров порогов</strong></summary>

| Флаг `--platform` | Ставка по умолчанию | Назначение |
| :--- | :--- | :--- |
| `avito_electronics_7` | `7%` | Авито Доставка: смартфоны, ноутбуки, консоли |
| `avito_pc_parts_9` | `9%` | Авито Доставка: комплектующие ПК и видеокарты |
| `avito_5` | `5%` | Авито Доставка: базовый / льготный тариф |
| `ozon_fbo` | `15%` | Ozon FBO (ориентир, уточняется через `--fee-rate`) |
| `wb_fbs` | `15%` | Wildberries FBS (ориентир, уточняется через `--fee-rate`) |
| `yandex_market` | `14%` | Яндекс Маркет (ориентир, уточняется через `--fee-rate`) |
| `custom` | через `--fee-rate` | Произвольная ставка в диапазоне `0.0..0.5` |

| Флаг `--tax-preset` | Ставка | База налога |
| :--- | :--- | :--- |
| `none` | `0%` | Без налога |
| `npd_4` | `4%` | Валовая выручка (продажа физлицам) |
| `npd_6` | `6%` | Валовая выручка (продажа ИП / юрлицам) |
| `usn_6` | `6%` | Валовая выручка (УСН Доходы) |
| `usn_15_profit` | `15%` | Прибыль до налога (УСН Доходы минус расходы, `0` при убытке) |

Любую ставку можно уточнить вручную через `--fee-rate` и `--tax-rate`, а пороги вердикта `BUY` задать через `--target-profit` (по умолчанию `8000`) и `--min-roi` (по умолчанию `18.0`)

</details>

## Проверка и тесты

```bash
python3 -m unittest discover -v
```

## English Summary

Zero-dependency Python 3.10+ CLI and static GitHub Pages mobile workbench for evaluating net profit, ROI, and safe buy ceilings (`MaxBuy`) on used electronics across Avito (5% / 7% / 9%), Ozon, Wildberries, and Yandex Market, with NPD/USN tax presets and an offline 140-entry Apple Model Number (`A-code`) decoder.

## О проекте

Репозиторий решает задачу быстрой оценки юнит-экономики сделки в консоли и с телефона без внешних зависимостей. Проект развивается командой [AviSniper](https://avisniper.ru/), а примеры расчетов и живая лента сделок публикуются в канале [@avisniper_live](https://t.me/avisniper_live) и боте [@AviSniperRuBot](https://t.me/AviSniperRuBot?start=github_cli)

---

<div align="center">

MIT License &middot; <a href="https://github.com/axiom-stat">axiom-stat</a>

</div>
