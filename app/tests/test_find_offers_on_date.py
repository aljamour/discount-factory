from datetime import date

from app.offers import Offer, find_offers_on_date


def _offer(product, valid_from, valid_to):
    return Offer(
        product=product,
        store="Netto",
        price=9.95,
        unit="stk",
        valid_from=valid_from,
        valid_to=valid_to,
    )


OFFERS = [
    _offer("Mælk", date(2026, 12, 7), date(2026, 12, 13)),
    _offer("Brød", date(2026, 12, 14), date(2026, 12, 20)),
    _offer("Smør", date(2026, 12, 10), date(2026, 12, 16)),
    _offer("Ost", date(2026, 12, 1), date(2026, 12, 31)),
    _offer("Æg", date(2026, 12, 13), date(2026, 12, 13)),
]


# Acceptkriterie 1: tom liste, hvis ingen tilbud er gyldige
def test_returns_empty_list_when_no_offers_valid():
    assert find_offers_on_date(OFFERS, date(2027, 1, 15)) == []


def test_returns_empty_list_for_empty_input():
    assert find_offers_on_date([], date(2026, 12, 10)) == []


# Acceptkriterie 2: alle tilbud med valid_from <= target_date <= valid_to
def test_returns_all_offers_valid_on_date():
    result = find_offers_on_date(OFFERS, date(2026, 12, 11))
    assert [o.product for o in result] == ["Mælk", "Smør", "Ost"]


def test_boundaries_are_inclusive():
    # 13/12 er sidste dag for Mælk og eneste dag for Æg
    result = find_offers_on_date(OFFERS, date(2026, 12, 13))
    assert [o.product for o in result] == ["Mælk", "Smør", "Ost", "Æg"]
    # 14/12 er første dag for Brød, og Mælk er udløbet
    result = find_offers_on_date(OFFERS, date(2026, 12, 14))
    assert [o.product for o in result] == ["Brød", "Smør", "Ost"]


def test_excludes_offers_just_outside_period():
    result = find_offers_on_date(OFFERS, date(2026, 12, 6))
    assert [o.product for o in result] == ["Ost"]


# Acceptkriterie 3: rækkefølgen fra inputlisten bevares
def test_preserves_input_order():
    reversed_offers = list(reversed(OFFERS))
    result = find_offers_on_date(reversed_offers, date(2026, 12, 13))
    assert [o.product for o in result] == ["Æg", "Ost", "Smør", "Mælk"]


def test_returns_same_offer_objects():
    result = find_offers_on_date(OFFERS, date(2026, 12, 11))
    assert result[0] is OFFERS[0]
