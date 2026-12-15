from datetime import date

from app.offers import Offer, filter_by_store


def _offer(product, store):
    return Offer(
        product=product,
        store=store,
        price=9.95,
        unit="stk",
        valid_from=date(2026, 12, 7),
        valid_to=date(2026, 12, 13),
    )


OFFERS = [
    _offer("Mælk", "Netto"),
    _offer("Brød", "Føtex"),
    _offer("Smør", "NETTO"),
    _offer("Ost", "Rema 1000"),
    _offer("Æg", "netto"),
]


# Acceptkriterie 1: kun tilbud fra butikken, uanset store/små bogstaver
def test_returns_only_offers_from_store_case_insensitive():
    result = filter_by_store(OFFERS, "Netto")
    assert [o.product for o in result] == ["Mælk", "Smør", "Æg"]
    assert all(o.store.lower() == "netto" for o in result)


def test_store_name_casing_does_not_matter():
    assert filter_by_store(OFFERS, "nEtTo") == filter_by_store(OFFERS, "netto")
    assert [o.product for o in filter_by_store(OFFERS, "føtex")] == ["Brød"]
    assert [o.product for o in filter_by_store(OFFERS, "FØTEX")] == ["Brød"]


def test_does_not_match_partial_store_name():
    assert filter_by_store(OFFERS, "Rema") == []


# Acceptkriterie 2: tom liste når intet matcher
def test_returns_empty_list_when_no_match():
    assert filter_by_store(OFFERS, "Lidl") == []


def test_returns_empty_list_for_empty_input():
    assert filter_by_store([], "Netto") == []


# Acceptkriterie 3: oprindelig rækkefølge bevares
def test_preserves_original_order():
    offers = [
        _offer("C", "Netto"),
        _offer("X", "Føtex"),
        _offer("A", "netto"),
        _offer("B", "NETTO"),
    ]
    result = filter_by_store(offers, "Netto")
    assert result == [offers[0], offers[2], offers[3]]


def test_does_not_modify_input_list():
    offers = list(OFFERS)
    filter_by_store(offers, "Netto")
    assert offers == OFFERS
