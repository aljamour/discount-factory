# Arkitektur

![Arkitekturdiagram for Discount Factory](architecture.svg)

`architecture.svg` er kilden. `architecture.png` er den samme tegning som billede til rapporten.

## Dele

| Del | Hvad den gør | Hvor |
|---|---|---|
| **Mennesket** | Opretter idéer, svarer på spørgsmål, godkender spec'en, reviewer og merger PR'en. | GitHub |
| **GitHub** | Labels på issuet er opgavens tilstand. Kommentarer bærer spec, spørgsmål og svar. Hver opgave får sin egen branch `issue-N` og én PR. | offentligt repo |
| **n8n** | Styrer flowet med fem workflows, der kører på et skema. Den læser og skriver kun til GitHub via REST API og henter prompts og kode fra `main`. | Docker, `workflows/` |
| **Ollama** | AI-trinnet i Refine. `gpt-oss:20b` skriver spec'en ud fra idé, skabelon, `app/offers.py` og menneskets svar. | lokalt, `docs/refine-prompt.md` |
| **Runner** | Lille Python-server, som n8n kalder. Den gør branchen klar, starter Claude Code, pusher og gemmer resultatet. | `runner/runner.py` |
| **Claude Code** | Coding agenten. Skriver kode og tests i `app/`, kører pytest og committer. | `claude -p`, `docs/agent-prompt.md` |

## Workflows

| # | Workflow | Fra → til |
|---|---|---|
| 1 | Refine | `Ideas` → `Refining` → `Ready for approval`. Kører igen, når mennesket kommenterer spec'en. |
| 2 | Start | `Approved` → `Building`. Sender prompten til runneren. |
| 3 | Track PRs | PR merget eller lukket uden merge → `Done`. Er der en åben PR fra `issue-N`, mens opgaven står i `Building`, sættes `Your QA` (en sikkerhed fra Basic A; i Basic B gør workflow 4 det først). |
| 4 | Hent resultater | Runnerens resultat → PR og `Your QA`, `Waiting for you` eller `Stuck`. `Stuck`, når agenten giver op, ikke skriver en STATUS-linje, ikke laver commits, fejler eller kører over 30 minutter. |
| 5 | Svar | Menneskets svar på et spørgsmål → `Approved`, så agenten starter igen. |

## Vigtige valg

- **Labels som tilstand.** Alt kan ses og styres fra GitHub. n8n gemmer ingen tilstand selv.
- **Mennesket er porten.** Kun mennesket sætter `Approved` og merger. AI'en kan ikke selv sætte en opgave i gang. Workflow 5 sætter `Approved` igen, men kun når mennesket har svaret. En opgave i `Stuck` bliver stående, til mennesket retter den og sætter `Approved` igen eller lukker den.
- **Asynkron runner.** En agentkørsel kan tage op til 30 minutter. Runneren svarer straks, og workflow 4 henter resultatet hvert minut.
- **Færrest mulige rettigheder til agenten.** Agenten må ikke pushe eller bruge nettet. Runneren pusher, og n8n opretter PR'en.
- **Én opgave ad gangen.** Start tager den godkendte opgave med lavest nummer, kun når ingen anden står i `Building`.

Detaljer om hvert workflow står i [workflows/README.md](../workflows/README.md), og om runneren i [runner/README.md](../runner/README.md).
