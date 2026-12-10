# Eksempel: udfyldt spec

Sådan kan en opgave se ud, når AI-trinnet har forfinet den.

**Din løse idé (issue i `Ideas`):**
> Lav en datamodel for tilbud og noget eksempeldata vi kan teste med.

**Efter AI-trinnet:**

---

## Mål
Lav en datamodel for et tilbud og en fil med eksempeldata, som resten af appen kan bygge på.

## Hvorfor
Alle senere dele (ugeplan, indkøbsliste, priser) skal bruge tilbud i det samme format. Med eksempeldata kan vi bygge og teste uden en rigtig datakilde.

## Afgrænsning
- Ingen hentning af rigtige tilbudsaviser
- Ingen kategorisering af varer (det er en senere opgave)
- Ingen brugerflade

## Afhængigheder
- Ingen

## Input og output
- **Input:** `app/data/sample_offers.json`
- **Output:** en `Offer`-dataklasse i `app/models.py` og en funktion `load_offers(path) -> list[Offer]`

## Acceptkriterier
- [ ] `Offer` har felterne `product`, `store`, `price`, `unit`, `valid_from`, `valid_to`
- [ ] `sample_offers.json` indeholder mindst 30 tilbud fra mindst 3 butikker
- [ ] `load_offers` returnerer en liste af `Offer` med korrekte typer (pris som tal, datoer som `date`)
- [ ] `load_offers` giver en tydelig fejl, hvis et felt mangler
- [ ] `pytest` kører grønt

## Tekniske rammer
- Sprog: Python 3
- Kode ligger i `app/`, tests i `app/tests/` og køres med `pytest`
- Ingen nye eksterne biblioteker uden at det står her
- Ingen netværkskald i tests (brug eksempeldata)
- Halal: ingen svinekød, ingen alkohol, intet gelatine uden halal-certifikat, og kød og pålæg kun med halal-certifikat. Er det uklart, regnes varen som ikke halal
- Brug `dataclasses` fra standardbiblioteket

## Størrelse
S

## Åbne spørgsmål
- Skal prisen gemmes i kroner (fx `12.95`) eller i øre (fx `1295`)?
- Skal en pris pr. kg/liter også gemmes, når avisen viser den?
