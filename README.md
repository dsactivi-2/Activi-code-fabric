# Activi Code Fabric

Plan und getestete Bausteine für einen KI-Workflow, der freigegebene Aufgaben umsetzt, Fehler höchstens dreimal selbst repariert und danach einen Menschen ruft. Er soll als Standard für jedes Projekt einsetzbar sein, unabhängig von Sprache und benutzten Diensten.

**Stand:** In Umsetzung. Hier läuft keine Automatik; erster Einsatzort ist `StepSales_v2`. Dort ist seit dem 2027-01-01 der Test-Schutz aktiv (Aufgabe 2, PR [1105](https://github.com/dsactivi-2/StepSales_v2/pull/1105)).

## So soll es funktionieren

1. Der Owner gibt eine Aufgabe als GitHub Issue frei.
2. Die KI arbeitet auf einem eigenen Branch und öffnet einen Draft Pull Request.
3. Tests und ein Review prüfen das Ergebnis.
4. Ist etwas rot, repariert die KI, höchstens dreimal. Danach stoppt sie und meldet sich.
5. Ist alles grün, wird der Pull Request „bereit“. Zusammenführen entscheidet immer ein Mensch.

Für weitere Projekte kommt hinzu: Die benutzten Dienste werden ohne KI erkannt. Jeder braucht eine Prüfung oder einen Grund, warum keine nötig ist. Fehlende Tests schreibt die KI, der Owner gibt sie frei.

## Inhalt

| Pfad | Inhalt |
| --- | --- |
| [Umsetzungsplan](docs/superpowers/plans/2027-01-01-self-healing-ki-workflow.md) | Lücken, Entscheidungen (E1 bis E10), Aufgaben, Risiken, was geprüft ist und was nicht |
| [Ursprünglicher Vorschlag](docs/superpowers/specs/2027-01-01-vorschlag-self-healing.md) | Grundlage des Plans, unverändert |
| [KI-Workflow-Inventar](docs/superpowers/specs/2027-01-01-ki-workflow-inventar.md) | Zweiter Vorschlag: Bestand aus `my_workflows` und `DS-Scripts`, unverändert |
| [Bewertung des Inventars](docs/superpowers/specs/2027-01-01-bewertung-ki-workflow-inventar.md) | Schritt für Schritt mit dem Plan verglichen, kombinierte Fassung |
| [Vorschlag Testplattform](docs/superpowers/specs/2027-01-01-vorschlag-testplattform.md) | Dritter Vorschlag: ein System für alle Projekte, unverändert |
| [Bewertung der Testplattform](docs/superpowers/specs/2027-01-01-bewertung-testplattform.md) | Punkt für Punkt geprüft, an 19 Repos gemessen, zusammengeführte Fassung |
| [`test_schutz.py`](docs/superpowers/plans/prototyp/test_schutz.py) | Meldet, wenn eine Änderung bestehende Tests löscht oder abschwächt. Dasselbe Skript wie in `StepSales_v2` |
| [`autofix_entscheidung.py`](docs/superpowers/plans/prototyp/autofix_entscheidung.py) | Prototyp: entscheidet je Pull Request, ob repariert, gemeldet oder freigegeben wird |
| [`erkennung.py`](docs/superpowers/plans/prototyp/erkennung.py) | Prototyp: findet benutzte Dienste im Code mit Datei und Zeile, meldet Dienste ohne Prüfung |
| [`AGENTS.md`](AGENTS.md) | Regeln für KI-Agenten und Mitarbeit |

## Prototypen testen

Voraussetzungen: Git, Python ab 3.11 und [uv](https://docs.astral.sh/uv/). Im Hauptordner ausführen:

```bash
uvx pytest -q docs/superpowers/plans/prototyp
```

Alle Tests müssen bestehen.

## Nächster Schritt

E1 bis E3 sind entschieden, E4 bis E10 offen (Plan, Abschnitt 1). Eine Aufgabe beginnt, sobald der Owner sie freigibt und die dafür nötigen Entscheidungen beantwortet sind.
