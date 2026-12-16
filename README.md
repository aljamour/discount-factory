# Discount Factory

En softwarefabrik bygget med n8n. Mennesket skriver en løs idé som et GitHub-issue. Fabrikken gør den til en spec med en lokal AI-model, og når mennesket har godkendt spec'en, bygger Claude Code opgaven og leverer en pull request til review.

Appen, som fabrikken bygger, er **Discount Factory**: en Python-app, der læser ugens tilbud fra danske supermarkeder og bruger dem til at planlægge mad og indkøb.

Projektet er lavet til eksamen i AI-agenter (E2026) og dækker Basic A og Basic B.

![Arkitekturdiagram](docs/architecture.png)

## Sådan virker det

1. Mennesket opretter et issue med labelen `Ideas`.
2. **Refine** (n8n + Ollama `gpt-oss:20b`) skriver en spec ud fra idéen, spec-skabelonen og appens kode, og sætter `Ready for approval`. Mennesket kan svare på spørgsmål i spec'en, og så skrives den om.
3. Mennesket sætter `Approved`.
4. **Start** sender opgaven til **runneren**, som starter Claude Code på branchen `issue-N`.
5. **Hent resultater** opretter en PR og sætter `Your QA`. Har agenten et spørgsmål, sættes `Waiting for you`, og når mennesket har svaret, starter **Svar** agenten igen.
6. Mennesket reviewer og merger. **Track PRs** sætter `Done`.

Alle fem workflows og vigtige valg er forklaret i [docs/architecture.md](docs/architecture.md).

## Afleveringen

| Krav | Hvor |
|---|---|
| n8n-workflows | [workflows/](workflows/) ([README](workflows/README.md)) |
| Runner | [runner/](runner/) ([README](runner/README.md)) |
| Arkitekturdiagram | [docs/architecture.png](docs/architecture.png) og [docs/architecture.md](docs/architecture.md) |
| Spec-skabelon | [docs/spec-template.md](docs/spec-template.md) (eksempel: [docs/spec-example.md](docs/spec-example.md)) |
| Prompt til AI-trinnet i n8n | [docs/refine-prompt.md](docs/refine-prompt.md) (udvikling: [docs/prompt-log.md](docs/prompt-log.md)) |
| Prompt til coding agenten | [docs/agent-prompt.md](docs/agent-prompt.md) |
| Appen | [app/](app/) |

## Opgaver kørt gennem fabrikken

| Issue | Opgave | PR | Bemærkning |
|---|---|---|---|
| [#5](https://github.com/aljamour/discount-factory/issues/5) | Datamodel for tilbud | [#9](https://github.com/aljamour/discount-factory/pull/9) | Basic A |
| [#16](https://github.com/aljamour/discount-factory/issues/16) | Filtrér tilbud efter butik | [#18](https://github.com/aljamour/discount-factory/pull/18) | Første opgave gennem Basic B |
| [#19](https://github.com/aljamour/discount-factory/issues/19) | Beregn den samlede pris for en indkøbsliste | [#22](https://github.com/aljamour/discount-factory/pull/22) | Agenten stillede et spørgsmål (`Waiting for you`) |
| [#20](https://github.com/aljamour/discount-factory/issues/20) | Find tilbud, der gælder på en bestemt dato | [#23](https://github.com/aljamour/discount-factory/pull/23) | |
| [#24](https://github.com/aljamour/discount-factory/issues/24) | Samlet pris kun med tilbud på en bestemt dato | [#25](https://github.com/aljamour/discount-factory/pull/25) | Retter en svaghed fundet i review af #19 |

Opgaver, der stoppede:

| Issue | Opgave | Hvorfor |
|---|---|---|
| [#11](https://github.com/aljamour/discount-factory/issues/11) | Halal-krav til datamodel og eksempeldata | Droppet. Spec'en omdøbte felter og kunne have fjernet almindelige varer som mælk og brød |
| [#21](https://github.com/aljamour/discount-factory/issues/21) | Hvor langt er der til solen? | Uden for appens formål. Lukket som not planned |

## Opsætning

Fabrikken kører lokalt på én Windows-maskine med Docker Desktop.

**Det skal være installeret**
- Docker Desktop
- [Ollama](https://ollama.com) og modellen: `ollama pull gpt-oss:20b`
- Python 3 og pytest: `pip install pytest`
- Git, logget ind på GitHub, så runneren kan pushe
- [Claude Code](https://claude.com/claude-code), logget ind, så `claude` virker i en terminal

**n8n**
```
docker run -d --name n8n -p 5678:5678 -v n8n_data:/home/node/.n8n n8nio/n8n
```
1. Åbn http://localhost:5678.
2. Opret en credential af typen **GitHub API** med et personal access token, der må læse og skrive issues og pull requests i repoet.
3. Importér de fem filer i `workflows/`, vælg credentialen i GitHub-noderne, og tryk **Publish** på hvert workflow.

**Labels i GitHub-repoet**

`Ideas`, `Refining`, `Ready for approval`, `Approved`, `Building`, `Your QA`, `Done`, `Waiting for you`, `Stuck`.

**Runneren** skal køre i en terminal, mens fabrikken arbejder:
```
python runner/runner.py
```

## Tests

```
python -m pytest -q
```
Kører både appens tests (`app/tests/`) og runnerens tests (`runner/tests/`). Runnerens tests bruger en falsk agent og et lokalt git-repo, så de hverken bruger tokens eller rører GitHub.
