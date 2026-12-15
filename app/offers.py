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
