# Bewertung: KI-Workflow-Inventar gegen unseren Plan

**Bewertet:** [`2027-01-01-ki-workflow-inventar.md`](2027-01-01-ki-workflow-inventar.md) (unverändert), dazu alle Vorlagen und Skripte in `my_workflows` (`56f707e`) und `DS-Scripts` (`665cbb0`)
**Verglichen mit:** [Umsetzungsplan](../plans/2027-01-01-self-healing-ki-workflow.md) und `StepSales_v2` (`ae200dd`)
**Stand:** 2027-01-01

Kennzeichnung: **Fehler** = nachgestellt oder im Quelltext eindeutig. **Risiko** = möglich, nicht eingetreten. **Vorschlag** = Verbesserung.

## 1. Ergebnis

**Empfehlung: unseren Plan behalten und um zehn Punkte aus dem Inventar und dieser Prüfung ergänzen.** Der vorhandene OpenCode-Ablauf in `StepSales_v2` bleibt der Motor. `my_workflows` wird später das Lager für die erprobten Teile, `DS-Scripts` richtet damit neue Repos ein.

1. **Das Inventar ist eine gute Bestandsliste, aber kein lauffähiger Gesamtablauf.** Es sagt das selbst: 22 Vorlagen starten nicht von allein, Phase 5 ist ein Skript für Handbetrieb, Phase 9 fehlt.
2. **Sein stärkster Teil sind die 7 Abnahmekriterien.** Sie sind klarer als unsere bisherigen Messwerte. Übernommen.
3. **Sein schwächster Teil ist die Reparatur.** `recover_pr.py` ruft keine KI auf. Es formatiert Python, startet einmal neu und schließt den Pull Request danach im Standard des Wizards. Das widerspricht den eigenen Kriterien 3 und 5.
4. **Das KI-Review des Hubs kann nicht mehr laufen.** Es nutzt GitHub Models. Der Dienst ist seit 30.07.2026 abgeschaltet ([Quelle](https://github.com/github/docs/blob/main/content/github-models/index.md)). Das Inventar nennt das nicht.
5. **Auch unser Plan hatte Lücken.** Sechs sind durch den Vergleich aufgefallen und jetzt ergänzt (Abschnitt 5).

### Gesamtvergleich

| Maßstab | Inventar (Hub und Wizard) | Unser Plan | Besser |
|---|---|---|---|
| Läuft nachweislich | Nein. `wizard-status.md` nennt Pilot und Betriebsprüfung als offen | Grundlage läuft: 20 von 26 KI-PRs gemergt | Plan |
| KI startet selbst | Nein, Skript von Hand | Ja | Plan |
| KI repariert selbst | Nein, nur Format und Neustart | Ja, höchstens 3 Versuche | Plan |
| Schutz vor abgeschwächten Tests | fehlt | Aufgabe 2, an 634 Merges gemessen | Plan |
| Abnahme vor dem Betrieb | 7 klare Kriterien | nur Messwerte | **Inventar** |
| Neue Repos einrichten | Wizard mit Regeln, Rückprüfung und Vorschau | offen gelassen | **Inventar** |
| Wiederverwendung | zentraler, fest versionierter Aufruf | erst Aufgabe 9 | **Inventar** |
| Ein Weg statt mehrerer | je zwei Wege für Tests, KI und Review, drei Prioritätssysteme | ein Weg | Plan |

## 2. Bewertung Schritt für Schritt

### Phase 1: Dokumentation und Regeln

| Teil | Befund | Unterschied zum Plan | Urteil |
|---|---|---|---|
| `opencode-doku-check` | Braucht die Tabelle in `AGENTS.md` §6, das Inventar nennt das richtig. Fremder Text im Diff kann den Textblock schließen (**Risiko**) | läuft in StepSales schon, dort behoben | StepSales-Fassung nehmen |
| `opencode-post-merge-doku` | **Fehler:** darf kein Issue anlegen, `issues: write` fehlt. **Fehler:** „NICHT VOLLSTAENDIG“ zählt als vollständig (nachgestellt) | in StepSales ist beides behoben | StepSales-Fassung nehmen |
| `changelog-generator` | Ein PR je Merge, also viele kleine PRs | StepSales sammelt auf einem Branch | StepSales-Fassung nehmen |
| `sync_repo.py`, `inventory.yml` | Schreibt dieselbe Dateiliste in vier Dateien. Claude lädt sie doppelt, weil `CLAUDE.md` schon `AGENTS.md` einbindet | nicht enthalten | Nicht übernehmen, kein Nutzen für die KI |
| `HUB.md`, `AGENTS.md` | ehrlich über offene Punkte | passt | behalten |

**Ergebnis:** Plan bleibt. Nichts Neues nötig.

### Phase 2: Issues und Aufgaben

| Teil | Befund | Unterschied zum Plan | Urteil |
|---|---|---|---|
| `opencode-issue-decompose` | `/zerlegen` schlägt nur vor. Inventar verlangt Bestätigung und einmalige Anlage | genau unsere Aufgabe 6 | gleich, Plan ist konkreter |
| `label-auto-apply` | **Fehler, wichtig:** setzt in der Nachstellung nie ein Label. `grep -v '^\|---'` filtert unter Linux jede Zeile heraus, der Lauf bricht ab. Betrifft Hub **und** StepSales. Zweiter Fehler dahinter: aus „Backlog 3“ würde „Backlog“. Der Autor des Vorschlags wird nicht geprüft | fehlte im Plan | **neu: Aufgabe 0b** |
| `opencode-issue-triage`, `agents/triage/run.py` | drei Prioritätssysteme: `prio:p0` bis `p3`, `prio:sofort` bis `low`, `P0` bis `P3` | Plan nutzt `Backlog N` und `blocked` | ein System: `prio:p0` bis `p3`. Kein zusätzliches `agent:ready`, sonst gibt es zwei Startregeln |
| `backlog-status-report` | **Fehler:** zählt höchstens 30 je Label, weil `--limit` fehlt | fehlte | **neu: Aufgabe 0b** |
| `stale-pr-reminder` | überspringt Drafts. Bei uns bleibt ein gescheiterter PR Draft, er bekäme nie eine Erinnerung | fehlte | **neu: Aufgabe 0b** |

**Ergebnis:** Plan ist besser, das Inventar hat aber auf drei fehlerhafte Helfer geführt.

### Phase 3: Tests und Prüfungen

| Teil | Befund | Unterschied zum Plan | Urteil |
|---|---|---|---|
| `repo-kit/project-check` | Testbefehl liegt in `.github/project-test.sh`. OpenCode darf dort nichts ändern | StepSales hat feste Befehle in `ci.yml` | **gut, für neue Repos übernehmen** |
| `examples/pull-request`, `pr.yml` | zentral und fest versioniert, gute Idee. **Risiko:** der Testbefehl `ci/test.sh` liegt im normalen Code, die KI kann ihre eigene Prüfung ändern. Die Vorlage zeigt auf eine ältere Fassung: dort laufen die Tests nicht, wenn das Review rot ist | Aufgabe 9 | Bauweise übernehmen, Testbefehl aber aus `.github/` |
| `test-coverage-comment` | meldet „Alle Tests bestanden“, auch wenn viele übersprungen wurden | unsere Lücke L7, Aufgabe 2 | Plan |
| `commit-message-lint` | kommentiert nur. Inventar sagt richtig, dass der Coder-Text nicht passt | in Aufgabe 3 gelöst | Plan |
| `validate_automation.py` | prüft Workflows auf Sicherheitsfehler. Mit `--templates-strict` fällt der Hub selbst durch: 3 hohe, 3 mittlere, 8 niedrige Funde | Plan nutzt dieselben Werkzeuge direkt | Im Hub streng einschalten, bevor Vorlagen verteilt werden |

**Fehlt im Inventar ganz:** Schutz gegen abgeschwächte Tests, Suche nach Geheimnissen, Prüfung der Abhängigkeiten. StepSales hat die letzten beiden.
**Ergebnis:** Plan ist sicherer, das Inventar ist besser wiederverwendbar.

### Phase 4: Schutz von `main` und Zusammenführen

| Teil | Befund | Unterschied zum Plan | Urteil |
|---|---|---|---|
| `repo_wizard.py` | Sehr ordentlich: Vorschau als Normalfall, liest die Regeln zurück, kann fortsetzen. Aber nur eine Pflichtprüfung, keine Suche nach Geheimnissen, keine `AGENTS.md`, Standard `repair-close`. **Risiko:** Regeln für private Repos gibt es laut GitHub erst ab Pro. Bei einem Free-Konto wäre das Repo angelegt, aber ungeschützt | Plan hatte nichts für neue Repos | **übernehmen, mit Anpassungen (Aufgabe 9)** |
| „null Reviews“ | Inventar nennt es als Auffälligkeit | bewusst so: niemand kann den eigenen PR freigeben | bleibt bei 0, nur du mergst |
| `branch-cleanup` | löscht ohne Vorschau. Erkennt „Squash“-Merges nicht | läuft schon in StepSales | nicht verteilen. GitHub kann das per Einstellung: „Automatically delete head branches“ |

**Ergebnis:** Wizard ist der wertvollste Baustein aus `DS-Scripts`.

### Phase 5: KI setzt Aufgabe um

| Teil | Befund | Unterschied zum Plan | Urteil |
|---|---|---|---|
| `agents/coder/run.sh` | Gut: Draft-PR, das Modell lädt nicht selbst hoch. Aber: Start von Hand, und die erlaubten Dateien müssen **vorher** feststehen. Andere Änderungen fehlen danach ohne Hinweis im PR. Läuft mit deinem Konto | OpenCode startet aus dem Issue, das Modell hat keine Schreibrechte | Plan |
| Regel „genau ein PR je Issue“ (Kriterium 1) | **Lücke in StepSales:** jeder Lauf bekommt einen neuen Branch (`opencode/<Nr>-<Lauf>`), vorhandene PRs werden nicht geprüft. Zweimal `/oc` ergibt zwei PRs | fehlte | **neu in Aufgabe 3** |

**Ergebnis:** OpenCode behalten, Codex-Skript ruhen lassen. Zwei KI-Wege bedeuten doppelte Zugänge, Kosten und Fehlerquellen.

### Phase 6: Reparaturschleife

| Teil | Befund | Unterschied zum Plan | Urteil |
|---|---|---|---|
| `recover_pr.py`, `pr-recovery.yml` | Kein Modell, kein Fehlerprotokoll, kein Zähler. Im Standard des Wizards wird der PR nach dem zweiten roten Lauf **geschlossen** | Plan: 3 echte Versuche mit Protokoll, dann Meldung, PR bleibt offen | Plan |
| Prüfung „ist der PR noch auf diesem Stand?“ vor jeder Aktion | vorbildlich und getestet | StepSales vergleicht an der Stelle nur mit sich selbst. Git lehnt einen veralteten Push trotzdem ab (nachgestellt). Ein Stopp-Label **während** des Laufs hielte aber nichts auf | **neu in Aufgabe 3** |
| Format ohne Modell reparieren | billig und schnell. StepSales prüft das Format als Pflicht, die KI soll es selbst richten, muss aber nicht | fehlte | **neu in Aufgabe 4**, aber früher: vor dem Hochladen formatieren, dann wird es gar nicht erst rot |

**Achtung:** `pr-recovery` nie neben unserer Schleife einsetzen. Es würde den PR schließen, während die KI noch repariert.
**Ergebnis:** Plan klar besser, zwei Details übernommen.

### Phase 7: Unabhängiges Review

| Teil | Befund | Unterschied zum Plan | Urteil |
|---|---|---|---|
| `opencode-review` | Nur ein Kommentar, blockiert nie. Gleiches Modell wie der Entwickler. Änderungen an `.github` bleiben ungeprüft. `ready_for_review` fehlt, das Inventar sagt das richtig | Aufgabe 5 löst alles | Plan |
| `ready_for_review` | fehlt nicht nur dort, sondern in **allen 9** Hub-Vorlagen, die Drafts überspringen. In StepSales ebenso | Plan hatte es nur beim Review | **neu in Aufgabe 3 für alle** |
| `agents/review/run.sh` | reine Formprüfung, kein inhaltliches Review | `ruff` läuft schon | nicht nötig |
| `model_review.py` | **Fehler:** Dienst abgeschaltet. Gute Idee: bei zu großem Diff lieber rot als stillschweigend halb geprüft | StepSales kürzt ab 100.000 Zeichen | **Idee neu in Aufgabe 5** |
| `opencode-pr-summary`, `-prompt-review`, `-tool-contract-check` | nützlich, laufen in StepSales | unverändert | behalten, nicht verallgemeinern: Texte und Pfade sind auf StepSales zugeschnitten |
| `prompt-length-monitor` | misst die ganze Python-Datei statt des Prompts. „Blockade“ blockiert nicht | unverändert | niedrige Priorität |

**Ergebnis:** Plan besser, zwei Ergänzungen.

### Phase 8: Testumgebung und Browser

| Teil | Befund | Unterschied zum Plan | Urteil |
|---|---|---|---|
| `dashboard-preview` | Baut und lädt eine Vorschau hoch, testet aber nichts. **Risiko:** Code aus dem PR läuft im selben Schritt wie der Cloudflare-Schlüssel. Ein KI-PR könnte ihn lesen. Vorschau-Adressen sind in StepSales bewusst aus | Aufgabe 7: echte Browsertests mit Testdaten, ohne Schlüssel | Plan |

**Ergebnis:** Erst Browsertests, Vorschau später und nur hinter Login. Das Inventar fordert Browsertests ebenfalls.

### Phase 9: Veröffentlichen

| Teil | Befund | Unterschied zum Plan | Urteil |
|---|---|---|---|
| `agent_wizard.py` | Gut gebaut für **neue** LiveKit-Agenten: Vorschau, Sperre, eindeutige Fassung. Kein Rückweg, kein Test nach dem Deploy, das sagt das Skript selbst | StepSales hat ein eigenes Runbook mit Rückweg | für neue Agenten nutzen, StepSales nicht umstellen |
| „Nach dem Deploy Erreichbarkeit und Kernfunktion prüfen“ | richtige Forderung | Plan hatte nur die regelmäßige Überwachung | **neu in Aufgabe 8** |

### Phase 10: Betrieb überwachen

| Teil | Befund | Unterschied zum Plan | Urteil |
|---|---|---|---|
| `n8n-drift-check` | **Fehler (Hub):** lädt nur den letzten Commit, deshalb haben alle Dateien dasselbe Datum (nachgestellt: 20 Dateien, 1 Datum). Echte Abweichungen werden übersehen | in StepSales neu gebaut | StepSales-Fassung nehmen |
| `airtable-schema-drift` | **Fehler:** legt bei bleibender Abweichung jede Woche ein neues Issue an | gleich in StepSales | **neu: Aufgabe 0b** |
| Verfügbarkeit | Inventar sagt richtig: Drift ist kein Verfügbarkeitstest | `live-status.yml` prüft n8n, Airtable, LiveKit und Stripe; Aufgabe 8 macht daraus ein Issue | Plan |

## 3. Die 7 Abnahmekriterien

| Nr. | Kriterium (kurz) | Hub/Wizard | StepSales heute | Nach dem ergänzten Plan |
|---|---|---|---|---|
| 1 | Genau ein Draft-PR, gesperrtes Issue keiner | teilweise, von Hand | Sperre ja, Draft nein, Doppel-PR möglich | Aufgabe 3 |
| 2 | Falsches Ergebnis macht die Pflichtprüfung rot | ja, wenn Tests es abdecken | ebenso, aber Tests abschwächbar | Aufgabe 2 |
| 3 | Reparatur mit Fehlerdaten auf demselben Branch | **nein** | Branch ja, Fehlerdaten nein | Aufgabe 4 |
| 4 | Veralteter Lauf schreibt nichts, nur ein Auftrag | ja | Push ja, Stopp während des Laufs nein | Aufgabe 3 |
| 5 | Nach 3 Versuchen offen, gemeldet, stoppbar | **nein, schließt** | offen ja, Meldung und Stopp nein | Aufgabe 3 |
| 6 | Draft → bereit startet Review ohne Commit | nein | nein | Aufgaben 3 und 5 |
| 7 | Merge und Deploy je mit Freigabe, danach prüfen | Merge ja, Rest nein | Freigaben ja, Prüfung nach Deploy von Hand | Aufgabe 8 |

**Korrektur an Kriterium 6:** Stellt ein Workflow mit `GITHUB_TOKEN` den PR auf „bereit“, startet GitHub **keinen** Lauf ([Quelle](https://github.com/github/docs/blob/main/data/reusables/actions/actions-do-not-trigger-workflows.md)). `ready_for_review` einzutragen reicht also nur, wenn ein Mensch klickt. Bei KI-PRs läuft das Review deshalb schon im Draft.

**Korrektur an Kriterium 7:** „Unabhängige Freigabe“ heißt bei uns: du mergst selbst. Eine Pflichtfreigabe würde deine eigenen PRs blockieren, solange kein Zweiter freigibt.

## 4. Die kombinierte Fassung

```text
Issue ohne Sperre
  → OpenCode setzt um (Modell ohne Schreibrechte)
  → ein Draft-PR je Issue
  → Pflichtprüfungen + Test-Schutz + Review mit zweitem Modell
       rot  → Reparatur mit Fehlerprotokoll, höchstens 3-mal, immer derselbe Branch
              danach: PR bleibt offen, Label human-required, Meldung an dich
       grün → „bereit“ + Abschlussbericht
  → du prüfst und mergst
  → du gibst den Deploy frei → Prüfung danach → laufende Überwachung → Störung wird ein Issue
```

| Baustein | Woher | Warum |
|---|---|---|
| Motor: Issue → PR → Reparatur | StepSales | läuft nachweislich |
| Test-Schutz, Zähler, Meldung, Urteil | unser Plan | fehlt in allen drei Repos |
| Stand vor dem Schreiben prüfen | `recover_pr.py` | sauberste Lösung, getestet |
| Format fest richten, ohne Modell | `recover_pr.py`, vorgezogen | spart einen von drei Versuchen |
| Zu großer Diff gilt als nicht geprüft | `model_review.py` | sonst falsche Sicherheit |
| 7 Abnahmekriterien | Inventar | klare Ja/Nein-Proben |
| Zentraler Aufruf mit fester Version | `pr.yml` | eine Fassung statt Kopien |
| Testbefehl unter `.github/` | Repo-Kit | KI kann ihn nicht ändern |
| Neue Repos mit Regeln anlegen | `repo_wizard.py` | schnell, mit Rückprüfung |

**Bewusst nicht übernommen**

| Was | Warum |
|---|---|
| `repair-close` | schließt unfertige Arbeit statt dich zu rufen |
| `agents/coder` (Codex) als zweiter Weg | doppelte Zugänge und Kosten, kein eigener Start |
| `model_review.py` | Dienst abgeschaltet |
| `dashboard-preview` in heutiger Form | Schlüssel für PR-Code erreichbar |
| `sync_repo.py` in weiteren Repos | Dateilisten füllen nur den Kontext |
| Label `agent:ready` | StepSales startet schon ohne `Backlog N` und `blocked` |

### Reihenfolge

1. **Sofort:** Aufgabe 0 (Ursache PR 1091) und Aufgabe 0b (vier kleine Fehler). Unabhängig vom Rest.
2. **Sichern:** Aufgaben 1 bis 5.
3. **Abnahme:** die 7 Kriterien als Proben, dann 10 echte Aufgaben.
4. **Erweitern:** Aufgaben 6 bis 8.
5. **Verteilen:** Aufgabe 9. Erst dann die 13 abweichenden Hub-Vorlagen durch die reparierten StepSales-Fassungen ersetzen und den Wizard anpassen.

**Wichtigster Nachteil dieser Empfehlung:** Andere Repos profitieren erst nach dem Pilot. Dafür wird nichts verteilt, was noch nie echt gelaufen ist.

## 5. Was sich im Plan geändert hat

| Nr. | Ergänzung | Aufgabe |
|---|---|---|
| 1 | Label-Übernahme, Statusbericht, PR-Erinnerung und Airtable-Meldung reparieren | 0b (neu) |
| 2 | Kein zweiter PR zum selben Issue | 3 |
| 3 | Vor dem Hochladen Stand und Stopp-Label neu prüfen | 3 |
| 4 | `ready_for_review` in allen betroffenen Workflows | 3 |
| 5 | Gekürzter Diff gilt als nicht geprüft | 5 |
| 6 | 7 Kriterien als Abnahme | Meilenstein A |
| 7 | Prüfung direkt nach dem Deploy | 8 |
| 8 | Hub aus StepSales auffrischen, ein Testbefehl unter `.github/`, Vorlagen streng prüfen | 9 |
| 9 | Python vor dem Hochladen fest formatieren | 4 |
| 10 | Wizard: `repair-open`, mehr Pflichtprüfungen, Kontotyp vorher prüfen | 9 |

Neue Entscheidung **E7**: nur OpenCode als KI-Weg, Codex-Skripte ruhen. Empfehlung: ja.

## 6. Was geprüft ist und was nicht

**Geprüft**
- Inventar vollständig gelesen, dazu alle 22 Vorlagen, die genannten Skripte, Tests und Anleitungen beider Repos.
- Eigene Tests der Repos ausgeführt: `my_workflows` 7 bestanden, `DS-Scripts` 4 bestanden. Strenge Vorlagenprüfung: nicht bestanden.
- Nachgestellt: Label-Übernahme (mit dem echten Code beider Repos), „NICHT VOLLSTAENDIG“, n8n-Datum, abgelehnter veralteter Push.
- Aussagen zu GitHub in der offiziellen Dokumentation vom selben Tag.

**Nicht geprüft**
- Echte Läufe. Kein Workflow wurde gestartet, und auf Protokolle von `StepSales_v2` besteht kein Zugriff.
- Ob die Label-Übernahme je funktioniert hat: in Issue 1015 steht der Text „Labels gesetzt“, den Zusammenhang konnte ich nicht lesen.
- Cloudflare-Vorschau und LiveKit-Deploy praktisch.
- Ob dein GitHub-Konto Pro ist.
- Weitere Anhänge: angekommen ist nur die Inventar-Datei. Eine zusätzliche Beschreibung oder Flow-Dateien lagen nicht bei.
