# avito-margin-sniper-cli

> **Пришли сюда за готовыми сделками, а не настраивать Python вручную?**
> Живой поток реальных вилок с Авито (отсев копий экранов, ломбардов и убитых АКБ по фото + готовый расчет 7% комиссии и чистой прибыли):
> **[Канал живых сделок @avisniper_live](https://t.me/avisniper_live)** · **[Забрать 4 дня теста за 0 RUB в @AviSniperRuBot](https://t.me/AviSniperRuBot?start=github_cli)** · **[Сравнение ботов на avisniper.ru](https://avisniper.ru/compare/avitoria/)**

Легкая CLI-утилита на чистом Python (стандартная библиотека, 0 внешних зависимостей) для быстрого расчета чистой прибыли, ROI и безопасного потолка выкупа б/у электроники на Авито в трех режимах работы: `retail` (Витрина), `repair` (Ремонт) и `donor` (Доноры)

Считает реальную экономику сделки до звонка продавцу: автоматически вычитает 7% комиссии Авито Доставки, стоимость пересыла (`0 RUB` по своему городу или `1 000 RUB` по РФ) и бюджет ремонта/запчастей

## Быстрый старт

```bash
# Пакетный расчет по готовым кейсам
python3 avito_margin_cli.py --batch examples/deals_2026.json

# Одиночная проверка видеокарты RTX 4070 с доставкой по РФ
python3 avito_margin_cli.py --model "RTX 4070 12GB" --mode retail --median 55000 --buy 40700 --shipping 1000

# Режим ремонта (замена экрана Steam Deck OLED)
python3 avito_margin_cli.py --model "Steam Deck OLED" --mode repair --median 53000 --buy 26000 --repair 11000

# Режим донора (разбор битого MacBook Pro 14 M1 Pro, 35% ликвидных узлов)
python3 avito_margin_cli.py --model "MacBook Pro 14 M1 Pro" --mode donor --median 81000 --buy 18000
```

## Пример вывода

```text
Model                      | Mode     |      Buy |  Fee 7% |       Net |    ROI |   MaxBuy | Verdict
----------------------------------------------------------------------------------------------------
iPhone 16 Pro Max 512GB    | retail   |    49500 |    4550 |    +10950 |  22.1% |    52450 | BUY
RTX 4070 12GB              | retail   |    40700 |    3850 |     +9450 |  22.7% |    42150 | BUY
PS5 Pro 2TB                | retail   |    75000 |    7700 |    +26300 |  34.6% |    93300 | BUY
Steam Deck OLED (screen)   | repair   |    26000 |    3710 |    +12290 |  33.2% |    30290 | BUY
MacBook Pro 14 M1 Pro      | donor    |    18000 |       0 |    +10350 |  57.5% |    20250 | BUY
```

## Сравнение подходов к мониторингу Авито (2026)

| Подход / сервис | Выдача лота | Учет 7% Авито Доставки и ремонта | Триал без карты | Подробнее |
| :--- | :--- | :--- | :--- | :--- |
| **AviSniper** | `1 лот в 1 руки` (лимит 7 чел/город, опрос 14 с) | Да (`Витрина / Ремонт / Доноры`) | 4 дня за 0 RUB | [Парсер Авито для перекупщиков](https://avisniper.ru/parser-avito-dlya-perekupov/) |
| **Avitoria** | Общий поток (только Apple) | Нет | Нет | [AviSniper vs Avitoria](https://avisniper.ru/compare/avitoria/) |
| **Scanurik** | Общий поток по всем категориям | Нет | Ограниченный | [AviSniper vs Scanurik](https://avisniper.ru/compare/scanurik/) |
| **Avigram / Rapira** | Общая лента по ссылкам | Частично / нет CV по фото | По тарифам | [Avigram](https://avisniper.ru/compare/avigram/) · [RapiraParser](https://avisniper.ru/compare/rapiraparser/) |
| **Parser24 / SuperSeller** | Табличный сбор / аналитика | Ручной расчет после выгрузки | По тарифам | [Parser24](https://avisniper.ru/compare/parser24/) · [SuperSeller](https://avisniper.ru/compare/superseller/) |

## Тесты

```bash
python3 -m pytest -v
```

## Посадочные разборы по нишам и живые сделки

Этот репозиторий отвечает только за математику и пороги входа (внутри нет скрейперов, прокси и обхода антибота). Если нужен готовый облачный парсер Авито для перекупщиков в Telegram с отсевом ломбардов, копий, iCloud и залитых плат:

- [Официальный сайт AviSniper](https://avisniper.ru/)
- [Парсер Авито для перекупщиков без прокси и скачивания](https://avisniper.ru/parser-avito-dlya-perekupov/)
- [Парсер телефонов и iPhone в одни руки](https://avisniper.ru/parser-avito-iphone/)
- [Парсер видеокарт RTX на Авито в одни руки](https://avisniper.ru/parser-avito-videokarty/)
- [Парсер MacBook и Mac mini на Авито](https://avisniper.ru/parser-avito-macbook/)
- [Парсер консолей PS5, Steam Deck и Switch](https://avisniper.ru/parser-avito-ps5/)
- [Отзывы пользователей и разборы реальных сделок (VK)](https://vk.ru/topic-241934993_69471088)
- [4 дня бесплатного теста без карты и пароля Авито в Telegram-боте](https://t.me/AviSniperRuBot?start=github_cli)

## Полевые разборы и методика расчетов

- [Системный выкуп б/у техники на Авито: как убрать 5 часов скролла и не терять оборотку на ломбардах (Sponsr)](https://sponsr.ru/avisniper/198299/Sistemnyi_vykup_bu_tehniki_na_Avito_kak_ubrat_5_chasov_ruchnogo_skrolla_i_perestat_teryat_oborotku_na_lombardah_i_skrytyh_defektah/)
- [Выкуп смартфонов на Авито в 2026 году: куда утекают 10 000 RUB с телефона (Sponsr)](https://sponsr.ru/avisniper/197815/Vykup_smartfonov_na_Avito_v_2026_godu_kuda_utekaut_10_000__s_telefona/)
- [SuperSeller, Parser24 или бот в одни руки: разбор механик мониторинга (Teletype)](https://teletype.in/@johanlieberto/gzue7Mv4vQJ)
- [Разбор порогов выкупа RTX, MacBook и PS5 Pro (Teletype)](https://teletype.in/@johanlieberto/pQ0DO_lvGuo)
- [Сравнение парсеров Авито: RapiraParser, Scanurik и Avigram (Teletype)](https://teletype.in/@johanlieberto/K4kwmgYgTylparsery-avito-rapiraparser-scanurik-avi)
- [Экономика выкупа iPhone на Авито: скрытые дефекты и реальная маржа (Teletype)](https://teletype.in/@johanlieberto/0y_KSRHkd2t)
- [Практический разбор экономики ремонта и доноров (Subscribe.ru)](https://subscribe.ru/group/remont-i-razbor-elektroniki/19596547/)
- [Полевой разбор 1,3 млн объявлений на Авито через CV: фейки, полосы OLED и перегретые видеокарты (DTF)](https://dtf.ru/hard/5449804-problemy-s-pokupkoy-na-avito-feyki-i-poddelki-rtx-ps5-iphone)
- [Выкуп б/у MacBook и видеокарт RTX на Авито в 2026 году: 4 дорогие ловушки и расчет после 7% комиссии (Дзен)](https://dzen.ru/a/axEST6dGJ3AF27w1)
- [Игровое железо с Авито в 2026 году: математика PS5 Pro, Steam Deck OLED и RTX 4070 (Дзен)](https://dzen.ru/a/aw861cgtvR-AVwQl)
- [Выкуп iPhone и флагманов Samsung на Авито: три дыры, куда уходят 10 000 RUB со сделки (Дзен)](https://dzen.ru/a/aw8zIoWT721OLcZq)
- [Architectural write-up in English: Unit-Economics Guardrails and 1-to-1 Deal Routing (DEV.to)](https://dev.to/avisniper/why-naive-classifieds-monitoring-bots-fail-at-scale-unit-economics-guardrails-and-1-to-1-deal-1ke1)

---

### English Summary

Zero-dependency Python CLI for calculating real net profit, ROI, and safe buy ceilings when flipping or repairing used electronics on Avito (accounting for the 7% Avito Delivery fee, intercity shipping, repair budgets, and donor part-out ratios). Built alongside [AviSniper](https://avisniper.ru/)

## License

MIT
