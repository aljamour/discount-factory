"""Datamodel for tilbud og indlæsning af tilbud fra JSON."""

import json
import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path

DEFAULT_OFFERS_PATH = Path(__file__).parent / "data" / "sample_offers.json"

_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


@dataclass
class Offer:
    product: str
    store: str
    price: float
    unit: str
    valid_from: date
    valid_to: date


def parse_date(value: str) -> date:
    """Konverterer en streng i formatet YYYY-MM-DD til datetime.date."""
    if not isinstance(value, str) or not _DATE_PATTERN.match(value):
        raise ValueError(f"Dato skal være i formatet YYYY-MM-DD: {value!r}")
    return date.fromisoformat(value)


def _validate_price(price) -> float:
    if isinstance(price, bool) or not isinstance(price, (int, Decimal)):
        raise ValueError(f"Pris skal være et tal: {price!r}")
    if Decimal(price).as_tuple().exponent < -2:
        raise ValueError(f"Pris må højst have to decimaler: {price}")
    return float(price)


def filter_by_store(offers: list[Offer], store_name: str) -> list[Offer]:
    """Returnerer de tilbud, hvis butik matcher store_name uanset store/små bogstaver.

    Rækkefølgen fra inputlisten bevares. Ingen match giver en tom liste.
    """
    wanted = store_name.casefold()
    return [offer for offer in offers if offer.store.casefold() == wanted]


def find_offers_on_date(offers: list[Offer], target_date: date) -> list[Offer]:
    """Returnerer de tilbud, der er gyldige på target_date.

    Et tilbud er gyldigt, når valid_from <= target_date <= valid_to (inklusiv).
    Rækkefølgen fra inputlisten bevares. Ingen gyldige tilbud giver en tom liste.
    """
    return [o for o in offers if o.valid_from <= target_date <= o.valid_to]


def calculate_total_price(shopping_list: list[str], offers: list[Offer]) -> float:
    """Beregner den samlede pris for en indkøbsliste ud fra tilbuddene.

    Produktnavne matches helt, men uanset store/små bogstaver. Har et produkt
    flere tilbud, bruges den laveste pris. Står et produkt flere gange i
    indkøbslisten, tælles det med hver gang. Produkter uden tilbud ignoreres.
    Resultatet afrundes til to decimaler.
    """
    lowest: dict[str, Decimal] = {}
    for offer in offers:
        key = offer.product.casefold()
        price = Decimal(str(offer.price))
        if key not in lowest or price < lowest[key]:
            lowest[key] = price

    total = sum(
        (lowest[name.casefold()] for name in shopping_list if name.casefold() in lowest),
        Decimal("0"),
    )
    return round(float(total), 2)


def calculate_total_price_on_date(
    shopping_list: list[str], offers: list[Offer], target_date: date
) -> float:
    """Beregner den samlede pris kun med tilbud, der er gyldige på target_date.

    Filtrerer først tilbuddene med find_offers_on_date og beregner derefter
    prisen med calculate_total_price, så de samme regler gælder: navne matches
    uanset store/små bogstaver, laveste pris bruges, og produkter uden et
    gyldigt tilbud på datoen ignoreres. Resultatet afrundes til to decimaler.
    """
    valid_offers = find_offers_on_date(offers, target_date)
    return calculate_total_price(shopping_list, valid_offers)


def load_offers(path=DEFAULT_OFFERS_PATH) -> list[Offer]:
    """Indlæser tilbud fra en JSON-fil og returnerer en liste af Offer-objekter.

    Kaster ValueError, hvis en pris har mere end to decimaler.
    """
    with open(path, encoding="utf-8") as f:
        raw = json.load(f, parse_float=Decimal)

    return [
        Offer(
            product=item["product"],
            store=item["store"],
            price=_validate_price(item["price"]),
            unit=item["unit"],
            valid_from=parse_date(item["valid_from"]),
            valid_to=parse_date(item["valid_to"]),
        )
        for item in raw
    ]
