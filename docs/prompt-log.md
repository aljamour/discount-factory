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

---

# Anden runde: svar fra mennesket (issue #5, 2026-12-09)

**Input:** fabrikkens spec v2 med to åbne spørgsmål + menneskets svar
(felter `product, store, price, unit, valid_from, valid_to`; `app/data/sample_offers.json` med mindst 30 tilbud fra 3 butikker; kun i hukommelsen).

## Version 2 i n8n (rigtig kørsel)

**Problem:** spec'en var ordret den samme som før. Spørgsmålene blev fjernet, og anbefalingen blev "Klar til godkendelse", men ingen af svarene stod i spec'en.
Mennesket ville have godkendt en spec uden sine egne beslutninger. n8n-delen var korrekt: svaret var med i beskeden til modellen.

## Version 3 (ca. 210 sek.)

**Ændring:** regel 8 skærpet ("Du SKAL skrive hvert svar ind ... Det er IKKE nok at fjerne spørgsmålet") og regel 8a: "Ændret siden sidst".

**Problem:** stadig ordret samme spec, men nu med en ændringsliste, der påstod, at svarene var tilføjet. Modellen beskrev ændringer, den ikke havde lavet.

## Version 4 (ca. 260 sek.)

**Ændring:** den gamle spec sendes ikke længere med. Modellen får kun sine tidligere spørgsmål og menneskets svar og skriver forfra.

**Resultat:** svarene stod nu i spec'en, men teksten var på engelsk, startede med "# Spec-skabelon", og "Anbefaling:" manglede.

## Version 5 (ca. 125 sek.)

**Ændring:** en kort påmindelse sidst i bruger-beskeden: dansk, start med "## Mål", slut med "Anbefaling:".

**Resultat:** dansk, alle tre svar står i "Input og output" og "Acceptkriterier", og anbefalingen er korrekt.
**Stadig svagt:** "Brugt fra svarene:" (regel 8a) blev ikke skrevet, og Afhængigheder er stadig "Ingen".

<details><summary>Output version 5</summary>


## Mål
Bygge en datamodel for tilbud og levere eksempeldata til test.

## Hvorfor
Giver en struktureret repræsentation af tilbud, som kan bruges til senere funktioner som planlægning og beregning.

## Afgrænsning
- Ingen databaseintegration  
- Ingen netværkskald  
- Ingen UI eller API  
- Ingen kategorier eller andre felter end specificeret  
- Ingen beregning af rabatter eller priser  

## Afhængigheder
Ingen

## Input og output
- **Input:** JSON-fil `app/data/sample_offers.json` med mindst 30 tilbud.  
- **Output:** Liste af `Offer` dataclass‑objekter.

## Acceptkriterier
- [ ] `load_offers()` returnerer en liste med mindst 30 `Offer` objekter.  
- [ ] Hvert `Offer` har de felter: `product`, `store`, `price`, `unit`, `valid_from`, `valid_to`.  
- [ ] `valid_from` og `valid_to` er `datetime.date` objekter og kan konverteres fra ISO‑formatte strenge.  
- [ ] Der er mindst 3 forskellige butikker i dataene (Netto, Rema 1000, Lidl).

## Tekniske rammer
- Sprog: Python 3  
- Kode ligger i `app/`, tests i `app/tests/` og køres med `pytest`  
- Ingen nye eksterne biblioteker uden at det står her  
- Ingen netværkskald i tests (brug eksempeldata)  
- Brug `dataclasses` og `datetime` fra standardbiblioteket

## Størrelse
M

## Åbne spørgsmål
Ingen

## Råd
Anbefaling: Klar til godkendelse

</details>

---

# Tredje runde: nyt svar efter en godkendelsesklar spec (issue #5, 2026-12-09)

**Input:** menneskets fire svar fordelt over to runder. Det nyeste svar er "priser i kroner med to decimaler".

## Version 5 i n8n (rigtig kørsel)

**Problem:** kun det nyeste svar kom med. Felterne blev `id, name, category` (kategori var fravalgt), og `sample_offers.json` forsvandt.
**Årsag:** n8n sendte kun kommentarer skrevet *efter* fabrikkens seneste spec, og den gamle spec sendes ikke længere. Beslutninger fra tidligere runder gik tabt.

## Version 6 (ca. 250-290 sek.)

**Ændring:** alle menneskets kommentarer på issuet sendes med, ældste først. Et senere svar går forud for et tidligere.
**Problem:** svaret kom helt tomt eller afkortet tilbage. Ollama svarede `done_reason: "length"`: 1.499 tokens prompt + 2.597 tokens tankegang og svar = 4.096, som er Ollamas standard-kontekstvindue.
Modellen skrev hele spec'en i sin tankegang og løb tør for plads, før det rigtige svar.

## Version 7 (ca. 95 sek.)

**Ændring:** `num_ctx: 16384` og `think: "low"`.
**Resultat:** `done_reason: "stop"`, 636 tokens svar. Alle fire svar står i spec'en, kategori er udelukket, og der er to nye relevante spørgsmål (datoformat, prisvalidering).
**Stadig svagt:** overskriften "## Råd" mangler (kun anbefalingslinjen), og Afhængigheder er stadig "Ingen".

<details><summary>Output version 7</summary>


## Mål
Byg en datamodel for tilbud, der kan repræsenteres i hukommelsen, samt eksempeldata i JSON-format til test.

## Hvorfor
Det giver udviklerne en fælles struktur til at håndtere tilbud, hvilket gør det nemt at skrive funktioner til filtrering, sortering og beregning af priser.

## Afgrænsning
- Ingen database eller vedvarende lagring.
- Ingen netværkskald eller API-integration.
- Ingen brugergrænseflade eller indkøbslistefunktion.
- Ingen kategorisering af produkter; kun de felter, der er specificeret.

## Afhængigheder
Ingen

## Input og output
- **Input:** JSON-fil `app/data/sample_offers.json` med mindst 30 tilbud fra mindst 3 butikker (Netto, Rema 1000, Lidl).
- **Output:** En liste af Python-objekter, der repræsenterer hvert tilbud med felterne: `product`, `store`, `price`, `unit`, `valid_from`, `valid_to`.

## Acceptkriterier
- [ ] Modellen kan indlæses fra JSON og konverteres til Python-objekter uden fejl.
- [ ] Hvert tilbudsobjekt har de korrekte datatyper (str, float, str, str, date, date).
- [ ] Priser er repræsenteret som float med to decimaler.
- [ ] Eksempeldata indeholder mindst 30 tilbud fra mindst 3 forskellige butikker.

## Tekniske rammer
- Sprog: Python 3
- Kode ligger i `app/`, tests i `app/tests/` og køres med `pytest`
- Ingen nye eksterne biblioteker uden at det står her
- Ingen netværkskald i tests (brug eksempeldata)

## Størrelse
S

## Åbne spørgsmål
- Hvordan skal datoformatet for `valid_from` og `valid_to` angives i JSON (f.eks. "YYYY-MM-DD")?
- Skal der være nogen validering af prisformatet (f.eks. kun to decimaler) ved indlæsning, eller er det tilgængeligt som float?

Anbefaling: Besvar de åbne spørgsmål først

</details>

## Version 8 (issue #16, rigtig kørsel)

**Problem:** issue #16 "Filtrér tilbud efter butik". Modellen gættede, at tilbud var ordbøger (`dict`), og spurgte, hvilken nøgle der indeholdt butiksnavnet. Appen bruger klassen `Offer` med feltet `store`, så svaret stod allerede i koden.
Mennesket bad om en forklaring på "tilbudsordbog". Modellen forklarede ikke, men stillede de samme spørgsmål igen.
**Årsag:** Refine fik kun issuet og kommentarerne, ikke koden. Systemprompten sagde ikke, hvad den skulle gøre, når mennesket beder om en forklaring.
**Ændring:** n8n henter `app/offers.py` fra `main` (ny node "Hent datamodel") og sender den med i beskeden. Nye regler 4c (brug koden, gæt ikke) og 4d (forklar, når mennesket spørger).
**Ændring 2:** påmindelsen sidst i beskeden siger nu også "fjern tidligere spørgsmål, som koden eller svarene besvarer". I første test brugte modellen `Offer` og `store` i spec'en, men kopierede stadig de gamle spørgsmål.
**Resultat (replay af #16, ca. 85 sek.):** spec'en bruger `list[Offer]` og feltet `store`, "Åbne spørgsmål" er "Ingen", og anbefalingen er "Klar til godkendelse".
**Stadig svagt:** modellen skrev ingen "Forklaring:" under Råd (regel 4d), og Størrelse blev M for en lille opgave.
