# Workflows
n8n-workflows eksporteret som JSON. Ændringer laves i en PR og importeres i n8n i hånden efter review.
Efter import skal workflowet **publiceres** (Publish), ellers kører det ikke af sig selv.

| Fil | Workflow | Hvad den gør |
|---|---|---|
| `1-refine.json` | 1 - Refine | Hvert 2. minut: `Ideas` → `Refining` → AI-trin → kommentar → `Ready for approval`. En ny kommentar fra mennesket på en opgave i `Ready for approval` sender den igennem igen. |
| `2-start.json` | 2 - Start | Hvert 2. minut: ældste `Approved` → sendes til runneren → `Building`, men kun hvis ingen anden opgave er i `Building`. Poster prompten som kommentar. |
| `3-track-prs.json` | 3 - Track PRs | Hvert 2. minut: åben PR fra `issue-N` → opgaven til `Your QA`. PR merget eller lukket → `Done`. |
| `4-hent-resultater.json` | 4 - Hent resultater | Hvert minut: henter runnerens resultater. Done → PR + `Your QA`. Spørgsmål → kommentar + `Waiting for you`. Fejl eller over 30 min → `Stuck`. |
| `5-svar.json` | 5 - Svar på spørgsmål | Hvert 2. minut: har mennesket svaret på agentens spørgsmål, sættes opgaven til `Approved`, og agenten starter igen. |

Workflow 2, 4 og 5 kræver, at runneren kører (`python runner/runner.py`, se `runner/README.md`).

```
Approved --2--> runner --> Building --4--> Your QA (PR) --3--> Done
                                    \--4--> Waiting for you --5--> Approved (agenten starter igen)
                                    \--4--> Stuck
```

## 1 - Refine

```
Hver 2. minut → Hent prompt → Hent skabelon → Hent datamodel → Hent issues → Hent kommentarer
  → Find opgaver → Sæt Refining → Spørg Ollama → Skriv kommentar → Sæt Ready for approval
```

- Prompt og skabelon hentes fra `main` (`docs/refine-prompt.md`, `docs/spec-template.md`), så n8n altid bruger den reviewede version.
- `app/offers.py` hentes også fra `main` og sendes med til modellen, så den kender appens datamodel (`Offer` og dens felter) og ikke gætter.
- Fabrikkens kommentarer starter med `<!-- factory:... -->` (fx `factory:refine`, `factory:start`), så n8n kan skelne dem fra menneskets kommentarer.
- Ollama kaldes på `http://host.docker.internal:11434`, fordi n8n kører i Docker.

**Kendte begrænsninger**
- Fejler Ollama-kaldet, bliver issuet hængende i `Refining`. Sæt det tilbage til `Ideas` i hånden.
- Kun de seneste 100 kommentarer i repoet læses.
- Labels sættes ved at erstatte alle labels på issuet.

## 2 - Start

```
Hver 2. minut → Hent agent-prompt → Hent issues → Vælg opgave → Hent kommentarer
  → Byg agent-prompt → Send til runner → Sæt Building → Skriv startkommentar
```

- **Runneren først:** opgaven sættes kun til `Building`, hvis runneren har sagt ja. Er runneren nede eller optaget, fejler noden, og intet ændres. Workflowet prøver igen om 2 minutter.
- Spørgsmål fra agenten og dine svar kommer med i prompten under "Tidligere spørgsmål og svar".

- **Én opgave ad gangen:** står en opgave i `Building`, starter workflowet ikke en ny.
- **Ældste først:** den godkendte opgave med lavest issue-nummer vælges.
- Prompten til agenten hentes fra `main` (`docs/agent-prompt.md`), og den godkendte spec er fabrikkens seneste `factory:refine`-kommentar.
- Startkommentaren indeholder prompten, så man kan se, hvad agenten fik.

**Kendte begrænsninger**
- En opgave i `Your QA` blokerer ikke en ny start. Kun `Building` gør.
- Afhængigheder mellem opgaver tjekkes ikke. Mennesket godkender i den rigtige rækkefølge.

## 3 - Track PRs

```
Hver 2. minut → Hent PR'er → Hent issues → Find ændringer → Sæt label → Skriv kommentar
```

- **Kobling via branchnavn:** en PR fra branchen `issue-5` hører til issue #5. Andre branches ignoreres.
- **Åben PR** på en opgave i `Building` → `Your QA` og en kommentar om, at PR'en venter på review.
- **Merget eller lukket PR** på en opgave i `Your QA` eller `Building` → `Done` og en kommentar.
- Har en opgave flere PR'er, bruges den nyeste.
- Workflowet er idempotent: står opgaven allerede i den rigtige label, sker der intet.
- Issues hentes med `state=all`, fordi `Closes #N` lukker issuet, når PR'en merges.

**Kendte begrænsninger**
- Kun de 50 senest opdaterede PR'er og 100 issues læses.
- En PR, der lukkes uden merge, sætter også opgaven til `Done`. Skal den laves om, oprettes en ny idé.

## 4 - Hent resultater

```
Hvert minut → Hent resultater → Forbered → Er færdig? ─ja→ Opret PR → Sæt label → Skriv kommentar → Kvittér
                                                   └nej──────────────→ Sæt label ...
```

- Runneren svarer n8n med det samme og arbejder i baggrunden. Derfor spørger n8n efter resultater hvert minut.
- **Done:** n8n opretter PR'en (titel `#N: titel`, agentens resumé og `Closes #N`) og sætter `Your QA`.
- **Spørgsmål:** postes som `<!-- factory:question -->`-kommentar, og opgaven sættes til `Waiting for you`.
- **Stuck:** agenten fejlede, lavede ingen commits, skrev ingen STATUS-linje eller kørte over 30 minutter.
- **Kvittér** til sidst: først når label og kommentar er sat, sletter runneren resultatet. Går noget galt undervejs, prøves det igen om et minut.
- Findes PR'en allerede, fortsætter flowet alligevel (`On Error: Continue`).

**Kendte begrænsninger**
- Er runneren nede, fejler workflowet hvert minut, til den kører igen.

## 5 - Svar på spørgsmål

```
Hver 2. minut → Hent issues (Waiting for you) → Hent kommentarer → Find svar → Sæt Approved → Skriv kommentar
```

- Et svar er en kommentar fra mennesket, skrevet efter agentens seneste `factory:question`-kommentar.
- `Approved` får workflow 2 til at starte agenten igen på den samme branch, med spørgsmål og svar i prompten.
