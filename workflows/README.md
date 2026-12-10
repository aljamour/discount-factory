# Workflows
n8n-workflows eksporteret som JSON. Ændringer laves i en PR og importeres i n8n i hånden efter review.

| Fil | Workflow | Hvad den gør |
|---|---|---|
| `1-refine.json` | 1 - Refine | Hvert 2. minut: `Ideas` → `Refining` → AI-trin → kommentar → `Ready for approval`. En ny kommentar fra mennesket på en opgave i `Ready for approval` sender den igennem igen. |
| `2-start.json` | 2 - Start | Hvert 2. minut: ældste `Approved` → `Building`, men kun hvis ingen anden opgave er i `Building`. Poster prompten til coding agenten som kommentar. |

## 1 - Refine

```
Hver 2. minut → Hent prompt → Hent skabelon → Hent issues → Hent kommentarer
  → Find opgaver → Sæt Refining → Spørg Ollama → Skriv kommentar → Sæt Ready for approval
```

- Prompt og skabelon hentes fra `main` (`docs/refine-prompt.md`, `docs/spec-template.md`), så n8n altid bruger den reviewede version.
- Fabrikkens kommentarer starter med `<!-- factory:... -->` (fx `factory:refine`, `factory:start`), så n8n kan skelne dem fra menneskets kommentarer.
- Ollama kaldes på `http://host.docker.internal:11434`, fordi n8n kører i Docker.

**Kendte begrænsninger**
- Fejler Ollama-kaldet, bliver issuet hængende i `Refining`. Sæt det tilbage til `Ideas` i hånden.
- Kun de seneste 100 kommentarer i repoet læses.
- Labels sættes ved at erstatte alle labels på issuet.

## 2 - Start

```
Hver 2. minut → Hent agent-prompt → Hent issues → Vælg opgave → Hent kommentarer
  → Byg agent-prompt → Sæt Building → Skriv startkommentar
```

- **Én opgave ad gangen:** står en opgave i `Building`, starter workflowet ikke en ny.
- **Ældste først:** den godkendte opgave med lavest issue-nummer vælges.
- Prompten til agenten hentes fra `main` (`docs/agent-prompt.md`), og den godkendte spec er fabrikkens seneste `factory:refine`-kommentar.
- Startkommentaren indeholder prompten. I Basic A kopierer mennesket den ind i Claude Code.

**Kendte begrænsninger**
- En opgave i `Your QA` blokerer ikke en ny start. Kun `Building` gør.
- Afhængigheder mellem opgaver tjekkes ikke. Mennesket godkender i den rigtige rækkefølge.
