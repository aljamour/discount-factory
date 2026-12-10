import json
from dataclasses import fields
from datetime import date

import pytest

from app.offers import DEFAULT_OFFERS_PATH, Offer, load_offers, parse_date


def _write_offers(tmp_path, offers):
    path = tmp_path / "offers.json"
    path.write_text(json.dumps(offers), encoding="utf-8")
    return path


def _offer(**overrides):
    offer = {
        "product": "Mælk",
        "store": "Netto",
        "price": 9.95,
        "unit": "l",
        "valid_from": "2026-12-07",
        "valid_to": "2026-12-13",
    }
    offer.update(overrides)
    return offer


# Acceptkriterie 1: Offer har præcis de seks felter
def test_offer_has_exactly_six_fields():
    names = [f.name for f in fields(Offer)]
    assert names == ["product", "store", "price", "unit", "valid_from", "valid_to"]


# Acceptkriterie 2: pris med højst to decimaler, ellers ValueError
@pytest.mark.parametrize("price", [10, 9.9, 9.95, 0.01])
def test_load_offers_accepts_price_with_max_two_decimals(tmp_path, price):
    offers = load_offers(_write_offers(tmp_path, [_offer(price=price)]))
    assert offers[0].price == price


@pytest.mark.parametrize("price", [9.999, 1.001, 0.125])
def test_load_offers_rejects_price_with_more_than_two_decimals(tmp_path, price):
    with pytest.raises(ValueError):
        load_offers(_write_offers(tmp_path, [_offer(price=price)]))


def test_load_offers_returns_list_of_offer_objects():
    offers = load_offers()
    assert isinstance(offers, list)
    assert all(isinstance(o, Offer) for o in offers)


# Acceptkriterie 3: mindst 30 tilbud fra mindst 3 butikker
def test_sample_data_has_at_least_30_offers_from_3_stores():
    offers = load_offers()
    assert len(offers) >= 30
    assert len({o.store for o in offers}) >= 3


# Acceptkriterie 4: alle datoer i JSON er YYYY-MM-DD og kan konverteres til date
def test_all_dates_in_sample_json_are_valid_iso_dates():
    raw = json.loads(DEFAULT_OFFERS_PATH.read_text(encoding="utf-8"))
    for item in raw:
        for key in ("valid_from", "valid_to"):
            assert isinstance(parse_date(item[key]), date)


def test_loaded_offers_have_date_objects():
    for offer in load_offers():
        assert isinstance(offer.valid_from, date)
        assert isinstance(offer.valid_to, date)


@pytest.mark.parametrize("value", ["07-12-2026", "2026/12/07", "20261207", "2026-13-01"])
def test_parse_date_rejects_invalid_format(value):
    with pytest.raises(ValueError):
        parse_date(value)
