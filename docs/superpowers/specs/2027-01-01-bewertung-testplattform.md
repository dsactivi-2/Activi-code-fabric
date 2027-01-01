# Bewertung: Testplattform für alle Projekte

**Bewertet:** [`2027-01-01-vorschlag-testplattform.md`](2027-01-01-vorschlag-testplattform.md) (unverändert)
**Verglichen mit:** [Umsetzungsplan](../plans/2027-01-01-self-healing-ki-workflow.md), `StepSales_v2` (`6d3b169`), `my_workflows` (`56f707e`), `DS-Scripts` (`665cbb0`)
**Stand:** 2027-01-01

Kennzeichnung: **Fehler** = nachgestellt oder im Quelltext eindeutig. **Risiko** = möglich, nicht eingetreten. **Vorschlag** = Verbesserung.

## 1. Ergebnis

**Das Ziel ist richtig und übernommen: ein Standard für alle Projekte statt Sonderlösungen für StepSales. Die Bauweise ist zu groß und an drei Stellen unsicher.** Deshalb ist der Vorschlag als neue Stufe C in den Plan eingearbeitet, mit deutlich weniger Bauteilen.

1. **Die vorgeschlagene Erkennung über Pakete trägt nicht.** An zehn deiner Repos gemessen übersieht sie 13 von 24 benutzten Diensten. In `StepSales_v2` fehlen ihr Airtable, n8n, Stripe, Google und TheirStack, weil du sie direkt über HTTP ansprichst. Ein kleiner Prototyp, der den Code liest, findet sie (Abschnitt 3).
2. **Dein Airtable-Beispiel trifft eine echte Lücke.** Der heutige Abgleich meldet „Kein Drift“, wenn eine Auswahl wie „Neu“ fehlt oder ein Feld den Typ wechselt (nachgestellt). Er vergleicht nur Namen. Wird als Erstes repariert, Aufgabe 0b.
3. **„Tests schreiben sich von selbst“ stimmt nur halb.** Technische Tests: ja. Was fachlich richtig ist, kann die KI nicht wissen. Der Vorschlag sagt das selbst (§6, §15). Ohne Akzeptanzkriterien schreibt sie nur fest, was der Code heute tut, samt Fehlern.
4. **Mutation Testing lohnt sich sofort.** An unseren eigenen Prototypen hat es Lücken gezeigt, die 38 grüne Tests verdeckt haben. Sie sind geschlossen (Abschnitt 4).
5. **Die Reihenfolge bleibt: erst sichern, dann verteilen.** Eine Fabrik vervielfältigt auch Fehler. Nur die Erkennung kann sofort und parallel starten, weil sie nichts verändert.

## 2. Punkt für Punkt

| § | Vorschlag | Urteil | Im Plan |
|---|---|---|---|
| 1 | Ein System für alle Repos | **übernommen**, das ist der Kern | Stufe C |
| 2 | Dienste erkennen | **übernommen, anders gebaut:** liest Code statt Pakete, ohne Modell, mit Beleg je Treffer | Aufgabe 10, Prototyp fertig |
| 2 | `.ds/project-profile.yml`, von der KI aktualisiert | **geändert:** siehe Abschnitt 5, Punkt 1 | `.github/projekt.json` |
| 3 | 19 Dienstmodule mit je 10 Dateien | **verkleinert:** je Dienst ein Skript, und erst wenn ein Projekt es braucht. Start mit zwei | Aufgabe 11 |
| 4 | Airtable: Felder, Typen, Auswahl vergleichen | **übernommen**, schließt eine echte Lücke | Aufgaben 0b und 11 |
| 4 | 11 erzeugte Airtable-Testdateien, auch zum Löschen | **nicht übernommen:** prüft Airtable statt deinen Code. Dein Code wird gegen eine Nachbildung getestet | – |
| 5 | Ganze Geschäftsabläufe testen | **übernommen, begrenzt:** höchstens drei je Projekt, Erwartung kommt von dir | Aufgabe 14 |
| 6 | QA-Agent mit Rangfolge der Quellen | **Rangfolge übernommen.** Kein neuer Agent, sondern eine Anweisung im vorhandenen Ablauf | Aufgabe 12 |
| 7 | Mutation Testing | **übernommen**, nur für geänderten Code und als Bericht | Aufgabe 13 |
| 8 | Anpassung bei Änderungen | **übernommen:** ein neuer Dienst ohne Eintrag hält den Pull Request an | Aufgabe 10 |
| 8 | Tests nie automatisch abschwächen | schon enthalten | Aufgabe 2 |
| 9 | Unbekannte Dienste | **übernommen:** jede unbekannte Adresse im Code wird gemeldet. Ein Modul entsteht erst nach deinem Ja | Aufgaben 10 und 11 |
| 10 | Simulation, Staging, Produktion | **übernommen, verschärft:** im Pull Request nur Simulation, nie Zugangsdaten | Regel für Stufe C |
| 11 | Zentrale Repos | **übernommen:** Logik in `my_workflows`, Einrichtung in `DS-Scripts`. Statt 8 Workflows und 6 Agenten: 2 Workflows, 0 neue Agenten | Aufgaben 9 bis 13 |
| 12 | Schlankes Kundenprojekt, feste Version, Update-PRs | **übernommen.** Renovate macht die Update-PRs schon, braucht aber Versions-Tags | Aufgabe 9 |
| 12 | Ordner `tests/generated/` | **nicht übernommen:** wirkt wie Wegwerfware und wird überschrieben. KI-Tests liegen bei den anderen und sind genauso geschützt | – |
| 13 | Zeitplan, alle 5 Minuten | **verkleinert:** Dienste täglich. Engere Überwachung nicht mit GitHub: Läufe können sich verspäten oder ausfallen und werden in öffentlichen Repos nach 60 Tagen ohne Aktivität abgeschaltet ([Quelle](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)) | E10 |
| 13 | Monatliche KI-Prüfung der Architektur | **nicht übernommen:** Kosten für 30 Repos ohne klaren Auslöser | – |
| 14 | Jeder Fehler hinterlässt einen Test, der vorher rot war | **übernommen** und maschinell geprüft | Aufgabe 12 |
| 15 | Ehrliche Grenzen | richtig, aber „Dienste erkennen: sehr hoch“ ist zu optimistisch | Abschnitt 3 |
| 15 | Arbeitspakete 13 bis 20, vier davon P0 | **neu geordnet:** P0 bleibt die Sicherung (Stufe A) | Abschnitt 6 |

## 3. Messung: Dienste erkennen

Zehn Repos, zehn Dienste, 24 tatsächlich benutzte Verbindungen. Was „benutzt“ heißt, habe ich im Code nachgelesen.

| Verfahren | Gefunden | Übersehen | Falsch gemeldet |
|---|---|---|---|
| Name kommt irgendwo vor | 24 | 0 | 18 |
| Paket ist eingetragen (Tabelle in §2 des Vorschlags) | 11 | 13 | 1 |
| Prototyp [`erkennung.py`](../plans/prototyp/erkennung.py) | 24 | 0 | 0 |

**Diese 24 von 24 sind geschönt:** An diesen Repos habe ich die Muster eingestellt. Die ehrliche Zahl stammt von neun Repos, die der Prototyp vorher nie gesehen hatte: **9 von 11 gefunden, 2 übersehen, 1 falsch gemeldet.** Die Ursachen der beiden Lücken (Airtable als n8n-Baustein, LiveKit in Swift) sind behoben, der Fehltreffer besteht weiter. Andere Projekte werden andere Lücken zeigen.

**Folge:** Die Liste ist ein Vorschlag, den du beim Einrichten einmal bestätigst. Sie ist kein Beweis.

**Nebenfund:** In `StepSales_v2` meldet der Prototyp zusätzlich Telegram, WorkOS, Apify, OpenRouter und das Jobportal `www.stepstone.de`. Keiner davon steht im Vorschlag. Dafür ist die Meldung unbekannter Adressen da.

## 4. Messung: Mutation Testing

Das Werkzeug `mutmut` baut kleine Fehler in den Code ein und schaut, ob die Tests sie merken.

| Prototyp | Eingebaute Fehler | Unbemerkt vorher | Unbemerkt jetzt | Dauer |
|---|---|---|---|---|
| `autofix_entscheidung.py` | 229 | 23 | 5 | 5 Sekunden |
| `test_schutz.py` | 201 | mindestens 32 (von 177, Lauf abgebrochen) | 18 | etwa 2 Minuten |
| `erkennung.py` (neu) | 207 | 19 (von 205, erste Fassung) | 8 | 9 Sekunden |

Was dabei aufgefallen ist:

- „Nur der neueste Prüflauf zählt“ war unsere erste Review-Regel, aber nicht wirklich getestet.
- Der Test-Schutz war für `package.json`, für gelöschte Prüfregeln und für Änderungen an mehreren Dateien ungetestet.
- Die Erkennung hätte in einem falschen Ordner „keine Dienste“ gemeldet, ohne dass ein Test das absichert.

Die übrigen 5 und 8 habe ich angesehen: Sie ändern Texte, Vorgabewerte oder Schreibweisen. Von den 18 im Test-Schutz ist etwa die Hälfte angesehen, der Rest betrifft den Aufruf von `git`. Null ist kein sinnvolles Ziel.

**Zweiter Fund für „alle Projekte“:** Der Test-Schutz erkannte Tests nur in Ordnern `test` und `tests`. Viele Projekte legen `*.test.ts` neben den Code. Behoben, auch für `x_test.py` in Python: Dort zählt der Inhalt, weil so auch Produktcode heißen kann. Testfälle zählen kann er weiterhin nur in Python, JavaScript und TypeScript.

## 5. Was am Vorschlag unsicher ist

| Nr. | Problem | Auswirkung | Lösung im Plan |
|---|---|---|---|
| 1 | **Fehler im Entwurf:** Die KI schreibt selbst das Profil, das festlegt, welche Prüfungen laufen | Sie könnte ihre eigene Prüfung abschalten (`detected: false`) | Erkanntes wird bei jedem Lauf neu berechnet. Gespeichert wird nur deine Entscheidung, in `.github/projekt.json`. Dort kann OpenCode nichts ändern |
| 2 | **Risiko:** Tests gegen echte Testkonten im Pull Request | Von der KI geschriebener Code liefe neben Zugangsdaten und könnte sie auslesen | Pull Request ohne Zugangsdaten. Abgleich mit echten Diensten nur auf `main`, nur lesend |
| 3 | **Fehler:** Ein zentral aufgerufener Workflow ändert den Namen der Prüfung zu `Job / zentraler Job` ([Quelle](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/troubleshooting-rules)) | Das Ruleset wartet auf einen Namen, den es nicht mehr gibt. Kein Pull Request ließe sich mergen. Auch unser Plan hatte das übersehen | Aufgabe 9: erst neuer Name grün, dann Ruleset umstellen |
| 4 | **Fehler (heute):** Fehlt der Airtable-Zugang, endet der Lauf grün | In 30 Projekten wäre „grün“ oft „nie geprüft“ | Fehlender Zugang ist rot. Die n8n-Prüfung in StepSales macht das schon so |
| 5 | `confidence: high` vom Modell | Klingt nach Messwert, ist keiner | Statt Einschätzung ein Beleg: Datei und Zeile |
| 6 | **Risiko:** Update einer zentralen Datei erreicht niemanden | Renovate aktualisiert feste Commits nur mit Versionsangabe dahinter ([Quelle](https://docs.renovatebot.com/modules/manager/github-actions/)). Im Hub fehlt sie | Aufgabe 9: Versions-Tags |
| 7 | Keine Kosten genannt | 30 Repos mal tägliche, wöchentliche und monatliche KI-Läufe | Erkennung, Abgleich und Mutation laufen ohne Modell. KI nur, wenn ein Test fehlt. Grenze aus E4 |

**Beide „Referenzmodule“ aus dem Hub sind fehlerhaft.** Die n8n-Fassung übersieht echte Abweichungen, die Airtable-Fassung übersieht Auswahl und Typen und legt jede Woche ein neues Issue an. Als Vorlage dienen deshalb die reparierten Fassungen aus StepSales.

## 6. Die zusammengeführte Fassung

```text
Neues oder vorhandenes Projekt
  → Erkennung ohne KI: benutzte Dienste mit Datei und Zeile, dazu unbekannte Adressen
  → du bestätigst die Liste einmal → .github/projekt.json
  → je Dienst: eine Prüfung oder ein Grund, warum keine
  → fehlt ein Test: Issue → KI schreibt ihn → Beweis, dass er Fehler findet → Review → du mergst
  → täglich: echte Dienste nur lesend abgleichen → Abweichung wird ein Issue

Später kommt Stripe dazu
  → Pull Request hält an: „stripe: benutzt, aber ohne Eintrag (src/zahlung.ts:12)“
```

| Maßstab | Vorschlag | Zusammengeführt |
|---|---|---|
| Neue Agenten | 6 | 0, eine Anweisung |
| Neue zentrale Workflows | 8 | 2 |
| Dienstmodule zum Start | 12 mit je rund 10 Dateien | 2 mit je einem Skript und Test |
| Dateien je Projekt | 4 in `.ds/` plus Workflow | 1 plus Workflow |
| Wer entscheidet, was geprüft wird | die KI | du |

**Wichtigster Nachteil:** Ein neuer Dienst bekommt nicht sofort fertige Tests, sondern hält erst an und fragt. Das ist Absicht.

### Reihenfolge

1. **Sofort:** Aufgabe 0 und 0b (jetzt mit Airtable-Auswahl und Feldtypen).
2. **Parallel möglich:** Aufgabe 10, Erkennung. Liest nur.
3. **Sichern:** Aufgaben 1 bis 5 und Meilenstein A in `StepSales_v2`.
4. **Verteilen:** Aufgabe 9, dann 11 bis 13 mit einem zweiten, andersartigen Projekt.
5. **Danach:** Aufgabe 14 und weitere Projekte.

## 7. Was geprüft ist und was nicht

**Geprüft**
- Vorschlag vollständig gelesen und mit Plan, Hub, Wizard und StepSales verglichen.
- Erkennung an 19 öffentlichen Repos ausgeführt. Ein weiteres eigenes Repo ist leer, `browserOsSer` ist Fremdsoftware und zählt nicht mit.
- Airtable-Abgleich mit dem echten Skript und dem echten Schema: entfernte Auswahl und geänderter Feldtyp bleiben unbemerkt.
- Aussagen zu GitHub, Renovate und Stryker in der offiziellen Dokumentation vom selben Tag.

**Nicht geprüft**
- Private Repos.
- Ob die KI brauchbare Tests schreibt. Dafür ist Aufgabe 12 mit einer Messung vorgesehen.
- Stryker praktisch. Laut Dokumentation kann es mit dem Testläufer des Dashboards (`node --test`) umgehen.
- Kosten je Projekt.
- Die „Wahrheit“ der Messung stammt von mir, nicht von einer zweiten Person.
