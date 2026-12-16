from datetime import date

from app.offers import Offer, calculate_total_price


def _offer(product, price, store="Netto"):
    return Offer(
        product=product,
        store=store,
        price=price,
        unit="stk",
        valid_from=date(2026, 12, 14),
        valid_to=date(2026, 12, 20),
    )


OFFERS = [
    _offer("Mælk", 9.95),
    _offer("Brød", 15.00),
    _offer("Smør", 18.50),
    _offer("Æg", 24.95),
]


# Acceptkriterie 1: tom indkøbsliste giver 0.0
def test_empty_shopping_list_returns_zero():
    assert calculate_total_price([], OFFERS) == 0.0


def test_empty_shopping_list_and_no_offers_returns_zero():
    assert calculate_total_price([], []) == 0.0


# Acceptkriterie 2: korrekt pris når hvert produkt findes én gang
def test_sums_prices_when_each_product_found_once():
    assert calculate_total_price(["Mælk", "Brød", "Smør"], OFFERS) == 43.45


def test_single_product():
    assert calculate_total_price(["Æg"], OFFERS) == 24.95


# Acceptkriterie 3: produkter uden tilbud ignoreres
def test_ignores_products_not_in_offers():
    assert calculate_total_price(["Mælk", "Kaffe", "Æg"], OFFERS) == 34.90


def test_returns_zero_when_no_products_found():
    assert calculate_total_price(["Kaffe", "Te"], OFFERS) == 0.0


# Acceptkriterie 4: afrunding til to decimaler
def test_result_is_rounded_to_two_decimals():
    # 0.1 + 0.2 giver 0.30000000000000004 med float-aritmetik
    offers = [_offer("A", 0.1), _offer("B", 0.2)]
    assert calculate_total_price(["A", "B"], offers) == 0.3


def test_many_items_rounded_to_two_decimals():
    offers = [_offer("Mælk", 9.95)]
    result = calculate_total_price(["Mælk"] * 3, offers)
    assert result == 29.85
    assert result == round(result, 2)


def test_returns_float():
    assert isinstance(calculate_total_price(["Mælk"], OFFERS), float)
    assert isinstance(calculate_total_price([], OFFERS), float)


# Afklaret på issuet: helt navn, uanset store/små bogstaver
def test_matching_is_case_insensitive():
    assert calculate_total_price(["mælk", "BRØD"], OFFERS) == 24.95


def test_does_not_match_partial_product_name():
    assert calculate_total_price(["Mæl", "Smørbar"], OFFERS) == 0.0


# Afklaret på issuet: laveste pris ved flere tilbud
def test_uses_lowest_price_when_multiple_offers():
    offers = [
        _offer("Mælk", 11.95, store="Føtex"),
        _offer("mælk", 8.50, store="Netto"),
        _offer("MÆLK", 10.00, store="Rema 1000"),
    ]
    assert calculate_total_price(["Mælk"], offers) == 8.50


# Afklaret på issuet: hver forekomst i indkøbslisten tælles med
def test_counts_each_occurrence_in_shopping_list():
    assert calculate_total_price(["Mælk", "Mælk", "mælk"], OFFERS) == 29.85
