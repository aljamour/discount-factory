# Runner
Programmet der starter coding agenten uden et menneske (Basic B). Kun Python-standardbiblioteket.

```
n8n (2 - Start)  --POST /tasks-->  runner  --starter-->  claude -p  (på branchen issue-N)
n8n (4 - Hent resultater)  --GET /results-->  runner  (done / question / stuck)
```

## Start
```powershell
python runner/runner.py
```
Runneren lytter på `127.0.0.1:8765`. n8n i Docker når den på `http://host.docker.internal:8765`.
Lad terminalen stå åben, mens fabrikken kører.

## Hvad runneren gør
1. Modtager en opgave fra n8n og svarer straks `202 started` (eller `409`, hvis den er optaget).
2. Gør branchen `issue-N` klar i sin **egen kopi** af repoet (`~/factory-workspace`), ikke i din arbejdsmappe.
   Findes `issue-N` allerede på GitHub (agenten har stillet et spørgsmål før), fortsættes derfra.
3. Starter Claude Code med prompten på stdin og stopper den efter 30 minutter.
4. Læser agentens sidste linje: `STATUS: DONE`, `STATUS: QUESTION: ...` eller `STATUS: STUCK: ...`.
5. Pusher branchen, hvis agenten har lavet commits. Kun runneren pusher.
6. Gemmer resultatet i `~/factory-runner-results.json`, til n8n har kvitteret for det.

| Endpoint | Gør |
|---|---|
| `GET /health` | `{"ok": true, "running": <issue eller null>}` |
| `POST /tasks` | Start en opgave: `{"number", "title", "prompt"}` |
| `GET /results` | Liste over resultater, n8n ikke har behandlet |
| `POST /results/<n>/ack` | n8n har behandlet resultatet for issue n |

## Agentens rettigheder (hvidliste)
Agenten kører på din maskine med dine rettigheder, så runneren begrænser, hvad den må:

| Må | Må ikke |
|---|---|
| Læse og rette filer (`Read`, `Edit`, `Write`, `Glob`, `Grep`) | `git push` |
| `python -m pytest`, `pytest` | Hente fra nettet (`WebFetch`, `WebSearch`) |
| `git status`, `diff`, `log`, `add`, `commit` | Alle andre kommandoer, fx `pip install` |

I `claude -p` afvises alt, der ikke er på hvidlisten, automatisk, fordi der ikke er nogen til at sige ja.
Svagheden: agenten kan stadig læse filer på maskinen. Det løses først i Advanced med en container.

## Indstillinger (miljøvariabler)
`RUNNER_PORT`, `RUNNER_HOST`, `RUNNER_WORKSPACE`, `RUNNER_REPO_URL`, `RUNNER_TIMEOUT` (sekunder) og
`RUNNER_AGENT_CMD` (JSON-liste, bruges i tests til en falsk agent).

## Tests
```powershell
python -m pytest -q runner
```
Testene bruger en falsk agent og et lokalt git-repo i stedet for GitHub, så de hverken koster tokens eller rører GitHub.

## Kendte begrænsninger
- Genstartes runneren midt i en opgave, går kørslen tabt, og issuet bliver stående i `Building`. Sæt det til `Approved` igen i hånden.
- Ikke-committede ændringer går tabt, når agenten startes igen efter et spørgsmål. Derfor beder prompten agenten committe først.
