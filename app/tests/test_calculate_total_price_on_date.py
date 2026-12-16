from datetime import date
from unittest import mock

from app import offers as offers_module
from app.offers import Offer, calculate_total_price_on_date

TARGET = date(2026, 12, 16)


def _offer(product, price, valid_from, valid_to, store="Netto"):
    return Offer(
        product=product,
        store=store,
        price=price,
        unit="stk",
        valid_from=valid_from,
        valid_to=valid_to,
    )


WEEK_FROM = date(2026, 12, 14)
WEEK_TO = date(2026, 12, 20)

OFFERS = [
    _offer("Mælk", 9.95, WEEK_FROM, WEEK_TO),
    _offer("Brød", 15.00, WEEK_FROM, WEEK_TO),
    _offer("Smør", 18.50, WEEK_FROM, WEEK_TO),
    # Udløbet før target_date
    _offer("Æg", 24.95, date(2026, 12, 7), date(2026, 12, 13)),
    # Starter efter target_date
    _offer("Kaffe", 39.00, date(2026, 12, 21), date(2026, 12, 27)),
]


# Acceptkriterie 1: korrekt samlet pris når alle produkter har gyldige tilbud
def test_sums_prices_when_all_products_valid_on_date():
    result = calculate_total_price_on_date(["Mælk", "Brød", "Smør"], OFFERS, TARGET)
    assert result == 43.45


def test_inclusive_boundaries_count_as_valid():
    offers = [
        _offer("A", 1.10, TARGET, date(2026, 12, 31)),
        _offer("B", 2.20, date(2026, 12, 1), TARGET),
    ]
    assert calculate_total_price_on_date(["A", "B"], offers, TARGET) == 3.3


def test_returns_float_rounded_to_two_decimals():
    offers = [_offer("A", 0.1, WEEK_FROM, WEEK_TO), _offer("B", 0.2, WEEK_FROM, WEEK_TO)]
    result = calculate_total_price_on_date(["A", "B"], offers, TARGET)
    assert isinstance(result, float)
    assert result == 0.3


# Acceptkriterie 2: produkter uden gyldigt tilbud på datoen ignoreres
def test_ignores_products_with_offers_not_valid_on_date():
    result = calculate_total_price_on_date(["Mælk", "Æg", "Kaffe"], OFFERS, TARGET)
    assert result == 9.95


def test_ignores_products_without_any_offer():
    result = calculate_total_price_on_date(["Mælk", "Te"], OFFERS, TARGET)
    assert result == 9.95


def test_returns_zero_when_no_offers_valid_on_date():
    result = calculate_total_price_on_date(["Mælk", "Brød"], OFFERS, date(2027, 1, 1))
    assert result == 0.0


def test_empty_shopping_list_returns_zero():
    assert calculate_total_price_on_date([], OFFERS, TARGET) == 0.0


# Acceptkriterie 3: genbruger find_offers_on_date og calculate_total_price
def test_uses_find_offers_on_date_then_calculate_total_price():
    with mock.patch.object(
        offers_module, "find_offers_on_date", wraps=offers_module.find_offers_on_date
    ) as find_spy, mock.patch.object(
        offers_module, "calculate_total_price", wraps=offers_module.calculate_total_price
    ) as calc_spy:
        result = calculate_total_price_on_date(["Mælk"], OFFERS, TARGET)

    find_spy.assert_called_once_with(OFFERS, TARGET)
    calc_spy.assert_called_once()
    called_list, called_offers = calc_spy.call_args.args
    assert called_list == ["Mælk"]
    assert called_offers == offers_module.find_offers_on_date(OFFERS, TARGET)
    assert result == 9.95


def test_matching_is_case_insensitive():
    result = calculate_total_price_on_date(["mælk", "BRØD"], OFFERS, TARGET)
    assert result == 24.95


def test_uses_lowest_price_among_offers_valid_on_date():
    offers = [
        _offer("Mælk", 11.95, WEEK_FROM, WEEK_TO, store="Føtex"),
        _offer("mælk", 8.50, WEEK_FROM, WEEK_TO, store="Netto"),
        # Billigere, men ikke gyldigt på datoen, så det må ikke bruges
        _offer("MÆLK", 5.00, date(2026, 12, 1), date(2026, 12, 10), store="Rema 1000"),
    ]
    assert calculate_total_price_on_date(["Mælk"], offers, TARGET) == 8.50


def test_counts_each_occurrence_in_shopping_list():
    result = calculate_total_price_on_date(["Mælk", "mælk", "MÆLK"], OFFERS, TARGET)
    assert result == 29.85
