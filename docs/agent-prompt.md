# Prompt til coding agenten (Claude Code)

n8n-workflowet **2 - Start** udfylder skabelonen nedenfor, sender den til runneren og poster den
som kommentar på issuet, når opgaven sættes til `Building`. Runneren starter Claude Code med prompten
uden et menneske (Basic B).

Felter i `{{ dobbelte krøllede parenteser }}` udfyldes af n8n.

---

## Skabelon

```text
Du er coding agent i softwarefabrikken "Discount Factory". Løs issue #{{NUMMER}} ({{TITEL}}) ud fra specifikationen nedenfor. Du kører uden et menneske ved tastaturet.

REGLER
1. Du står allerede på branchen issue-{{NUMMER}}, som runneren har gjort klar. Skift ikke branch.
2. Byg kun det, specifikationen beder om. Alt under "Afgrænsning" er ikke en del af opgaven.
3. Er noget uklart, så gæt ikke. Commit det, du har lavet, og afslut med STATUS: QUESTION og dit spørgsmål. Mennesket svarer på issuet, og du bliver startet igen med svaret.
4. Skriv tests i app/tests/, så hvert acceptkriterie er dækket af mindst én test, og kør dem med python -m pytest.
5. Ændr kun filer under app/. Rør ikke workflows/, docs/, runner/ eller .github/.
6. Ændr ikke eksisterende tests for at få dem til at bestå. Er en eksisterende test forkert, så spørg (regel 3).
7. Når pytest er grøn: commit dine ændringer med git add og git commit. Push ikke og opret ikke en pull request. Runneren pusher, og fabrikken opretter pull requesten.
8. Afslut med et kort resumé til pull requesten: hvad du har lavet, acceptkriterierne med om de er opfyldt, og de sidste linjer af pytest-output. Den allersidste linje skal være præcis én af disse:
   STATUS: DONE
   STATUS: QUESTION: <dit spørgsmål>
   STATUS: STUCK: <hvorfor>

SPECIFIKATION
{{SPEC}}

TIDLIGERE SPØRGSMÅL OG SVAR
{{SVAR}}
```

---

## Hvorfor reglerne er der

| Regel | Hvorfor |
|---|---|
| 1. Skift ikke branch | Runneren har lavet `issue-N`. n8n kobler PR'en til opgaven via branchnavnet. `main` røres kun af mennesket ved merge |
| 2. Kun det, spec'en beder om | Holder PR'en lille og nem at reviewe |
| 3. Spørg i stedet for at gætte | Krav i opgaven. Spørgsmålet postes på issuet (`Waiting for you`), og svaret kommer med i prompten under "Tidligere spørgsmål og svar". Commit først, så arbejdet ikke går tabt |
| 4. Tests pr. acceptkriterie | Acceptkriterierne er skrevet, så de kan testes. Testene er beviset i PR'en |
| 5. Kun `app/` | Agenten må ikke ændre fabrikken selv (workflows, prompts, runner) |
| 6. Ændr ikke eksisterende tests | Forhindrer, at agenten "snyder" for at få grønne tests. Tjekkes automatisk i Advanced |
| 7. Commit, men push ikke | Agenten må ikke pushe (det er heller ikke på dens hvidliste). Runneren pusher, og n8n opretter PR'en, så fabrikken styrer, hvad der kommer på GitHub |
| 8. Resumé og STATUS-linje til sidst | Runneren læser den sidste linje for at vide, om agenten er færdig, har et spørgsmål eller sidder fast. Resuméet over linjen bliver PR'ens beskrivelse |
