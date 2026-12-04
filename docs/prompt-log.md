# Prompt-log: AI-trinnet (Refine)

Test af `docs/refine-prompt.md` mod `gpt-oss:20b` (Ollama, temperatur 0.2), kørt 2026-12-01.

**Input (issue):** "Ugeplan" - *lav en ugeplan ud fra tilbuddene med morgenmad, frokost og aftensmad*

## Version 1 (ca. 120 sek.)

**Problemer:**
- Fandt selv på krav: indkøbsliste og totalpris (det er separate opgaver)
- Ingen åbne spørgsmål, selvom beskrivelsen er meget løs
- Anbefalede "Klar til godkendelse"

**Ændringer til version 2:** regel 4 (andre dele af appen er separate opgaver), 4a (mindst 2 spørgsmål første gang),
4b (skriv afhængigheder), og "ingen godkendelses-anbefaling når der er åbne spørgsmål".

<details><summary>Output version 1</summary>


## Mål
Udvikle en funktion, der genererer en ugentlig madplan (morgenmad, frokost og aftensmad) baseret på ugens tilbudsaviser fra danske supermarkeder, inklusive en indkøbsliste og totalpris.

## Hvorfor
Brugere kan spare tid og penge ved at få en struktureret madplan, der udnytter aktuelle tilbud.

## Afgrænsning
- Ingen brugergrænseflade eller webserver.
- Ingen database eller persistent lagring.
- Ingen netværkskald under test.
- Ingen eksterne biblioteker udover standardbiblioteket.

## Afhængigheder
- Ingen

## Input og output
- **Input:** En liste af tilbud, hver med `product_name`, `price`, `category` (f.eks. "morgenmad", "frokost", "aftensmad") og `valid_until`.
- **Output:** En dict med:
  - `weekly_plan`: dict med 7 dage, hver indeholder `breakfast`, `lunch`, `dinner`.
  - `shopping_list`: dict med produktnavne og mængder.
  - `total_price`: float.

## Acceptkriterier
- [ ] Funktionen returnerer en `weekly_plan` med 7 dage, hver med `breakfast`, `lunch` og `dinner`.
- [ ] `shopping_list` indeholder kun produkter fra inputtilbuddene og angiver korrekte mængder.
- [ ] `total_price` er summen af alle produkter i `shopping_list` og matcher den forventede værdi.

## Tekniske rammer
- Sprog: Python 3
- Kode ligger i `app/`, tests i `app/tests/` og køres med `pytest`
- Ingen nye eksterne biblioteker uden at det står her
- Ingen netværkskald i tests (brug eksempeldata)
- Filstruktur: `app/plan_generator.py`

## Størrelse
M

## Åbne spørgsmål
Ingen

## Råd
- Overvej at opdele logikken i mindre funktioner (f.eks. filtrering, planlægning, indkøbsliste).
- Sørg for at skrive enhedstest for hver funktion.
- Anbefaling: Klar til godkendelse

</details>

## Version 2 (ca. 105 sek.)

**Forbedret:** holder sig til ugeplanen, afgrænser indkøbsliste/priser væk, stiller 2 relevante spørgsmål, anbefaler at besvare dem først.

**Stadig svagt:** skriver "Ingen" under Afhængigheder, selvom opgaven kræver tilbud i et fast format (regel 4b blev ikke fulgt).
Spørgsmålet om tilbuddenes format dækker det dog delvist.

<details><summary>Output version 2</summary>


## Mål
Byg en funktion, der genererer en ugeplan med morgenmad, frokost og aftensmad ud fra en liste af tilbud.

## Hvorfor
Det giver brugeren en struktureret madplan for ugen, baseret på aktuelle tilbud, hvilket sparer tid og penge.

## Afgrænsning
- Hentning af tilbud fra supermarkeder
- Beregning af indkøbsliste og priser
- Brugergrænseflade (UI)
- Integration med andre systemer

## Afhængigheder
- Ingen

## Input og output
- **Input:**
  - En liste af tilbud i et struktureret format (f.eks. JSON eller dict).
- **Output:**
  - En ugeplan som en dict eller JSON, der indeholder 7 dage med 3 måltider hver.

## Acceptkriterier
- [ ] Ugeplanen indeholder præcis 7 dage.
- [ ] Hver dag har præcis 3 måltider: morgenmad, frokost og aftensmad.
- [ ] Hvert måltid refererer til et gyldigt tilbud fra inputlisten.

## Tekniske rammer
- Sprog: Python 3
- Kode ligger i `app/`, tests i `app/tests/` og køres med `pytest`
- Ingen nye eksterne biblioteker uden at det står her
- Ingen netværkskald i tests (brug eksempeldata)
- Opgaven skal kunne importeres som en modulfunktion `generate_week_plan(offers)`.

## Størrelse
M

## Åbne spørgsmål
- Hvilket format er tilbuddene i (JSON, CSV, dict osv.)?
- Hvilke regler skal følges for at vælge retter fra tilbuddene (f.eks. kostrestriktioner, budget, variation)?

## Råd
- Besvar de åbne spørgsmål først
- Anbefaling: Besvar de åbne spørgsmål først

</details>
