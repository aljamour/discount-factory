# Workflows
n8n-workflows eksporteret som JSON. Ændringer laves i en PR og importeres i n8n i hånden efter review.

| Fil | Workflow | Hvad den gør |
|---|---|---|
| `1-refine.json` | 1 - Refine | Hvert 2. minut: `Ideas` → `Refining` → AI-trin → kommentar → `Ready for approval`. En ny kommentar fra mennesket på en opgave i `Ready for approval` sender den igennem igen. |

## 1 - Refine

```
Hver 2. minut → Hent prompt → Hent skabelon → Hent issues → Hent kommentarer
  → Find opgaver → Sæt Refining → Spørg Ollama → Skriv kommentar → Sæt Ready for approval
```

- Prompt og skabelon hentes fra `main` (`docs/refine-prompt.md`, `docs/spec-template.md`), så n8n altid bruger den reviewede version.
- Fabrikkens kommentarer starter med `<!-- factory:refine -->`, så n8n kan skelne dem fra menneskets kommentarer.
- Ollama kaldes på `http://host.docker.internal:11434`, fordi n8n kører i Docker.

**Kendte begrænsninger**
- Fejler Ollama-kaldet, bliver issuet hængende i `Refining`. Sæt det tilbage til `Ideas` i hånden.
- Kun de seneste 100 kommentarer i repoet læses.
- Labels sættes ved at erstatte alle labels på issuet.
