# KI-Entwicklung auf GitHub · Bestandsaufnahme

Geprüfte Hauptstände sind DS-Scripts `665cbb0` und my_workflows `56f707e`. Die Links verweisen auf die geprüften Dateien. Die Bewertung beruht auf Quelltext, GitHub-Regeln und Laufdaten. Es wurde kein neuer Lauf ausgelöst.

## Alle 22 Workflow-Vorlagen in my_workflows

Die Dateien im [Vorlagenverzeichnis](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/scripts/workflow-templates.txt) liegen außerhalb von `.github/workflows/`. Sie starten dort nicht von selbst. Für Phase 5 gibt es ein separates Skript, für Phase 9 keinen allgemeinen Produktionsworkflow.

| Phase | Vorlage | Verwendung und Grenzen |
|---|---|---|
| 1 | [opencode-doku-check.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/opencode-doku-check.yml) | Prüft Dokumentationspflichten. Die referenzierte Tabelle in AGENTS.md §6 zuerst im Zielprojekt definieren. |
| 1 | [opencode-post-merge-doku.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/opencode-post-merge-doku.yml) | Legt bei Dokumentationslücken nach dem Merge ein Issue an. |
| 1 | [changelog-generator.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/changelog-generator.yml) | Schlägt einen Changelog-Eintrag per Folge-PR vor. |
| 2 | [opencode-issue-decompose.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/opencode-issue-decompose.yml) | /zerlegen liefert einen Kommentar. Bestätigung und einmalige Anlage verknüpfter Teilaufgaben ergänzen. |
| 2 | [opencode-issue-triage.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/opencode-issue-triage.yml) | Empfiehlt Labels. Prioritäten mit agents/triage/run.py vereinheitlichen. |
| 2 | [label-auto-apply.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/label-auto-apply.yml) | Übernimmt Vorschläge nach Bestätigung. Freigabelabel ausnehmen und vertrauenswürdigen Kommentar prüfen. |
| 2 | [backlog-status-report.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/backlog-status-report.yml) | Berichtet über Backlog und Blockaden. Labelnamen abstimmen. |
| 2 | [stale-pr-reminder.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/stale-pr-reminder.yml) | Erinnert an inaktive PRs. Für manuelle Eskalationen hilfreich. |
| 3 | [repo-kit/project-check.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/repo-kit/project-check.yml) | Wizard-Pfad. Prüft Python-Format und startet .github/project-test.sh. Als zentralen Einstieg für den Pilotbetrieb verwenden. |
| 3 | [examples/pull-request.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/examples/pull-request.yml) | Hub-Pfad. Ruft pr.yml mit fester Revision auf und benötigt ci/test.sh. Testbefehl mit dem Wizard teilen. |
| 3 | [test-coverage-comment.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/test-coverage-comment.yml) | Coverage-Kommentar für agent/. Kein verbindlicher Funktionstest. |
| 3 | [commit-message-lint.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/commit-message-lint.yml) | Konventionen für Commit-Nachrichten. Der Coder erzeugt aktuell „Implement issue …“ ohne vorgesehenes Präfix. |
| 4 | [branch-cleanup.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/branch-cleanup.yml) | Räumt alte gemergte Branches auf. Erst nach Prüfung des Löschumfangs einsetzen. Kein Merge-Schutz. |
| 6 | [repo-kit/pr-recovery.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/repo-kit/pr-recovery.yml) | Reagiert auf fehlgeschlagene PR-Läufe mit Namen Projektprüfung. Benötigt recover_pr.py. Andere Workflow-Namen lösen ihn nicht aus. |
| 7 | [opencode-review.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/opencode-review.yml) | Kommentiert den Diff. Für Draft-PRs ausgelassen. ready_for_review ergänzen. |
| 7 | [opencode-pr-summary.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/opencode-pr-summary.yml) | Deutsche PR-Zusammenfassung für die Freigabe. |
| 7 | [opencode-prompt-review.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/opencode-prompt-review.yml) | Prüft Promptänderungen. Für Sprachagenten sinnvoll. |
| 7 | [opencode-tool-contract-check.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/opencode-tool-contract-check.yml) | Vergleicht Tool-Code und Schnittstellenbeschreibung. Ergänzend echte Vertragstests einrichten. |
| 7 | [prompt-length-monitor.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/prompt-length-monitor.yml) | Meldet Promptlängen. Auf projektspezifische Pfade und Grenzwerte abstimmen. |
| 8 | [dashboard-preview.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/dashboard-preview.yml) | Cloudflare-Vorschau für dashboard/. Drafts werden übersprungen. Browser-Abnahmetests und verbindlichen Build ergänzen. |
| 10 | [airtable-schema-drift.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/airtable-schema-drift.yml) | Vergleicht Airtable-Schema mit Sollstand. Nur bei Airtable relevant. |
| 10 | [n8n-drift-check.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/n8n-drift-check.yml) | Vergleicht n8n-Workflows mit Live-Stand. Kein Verfügbarkeitstest. |

## Skripte und eingebundene Workflows

| Phase | Repository | Datei | Funktion |
|---|---|---|---|
| 1 | DS-Scripts | [AGENTS.md](https://github.com/dsactivi-2/DS-Scripts/blob/665cbb082f31ff182d806b246fce8536d5b3023c/AGENTS.md) | Anweisungen für DS-Scripts |
| 1 | my_workflows | [AGENTS.md](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/AGENTS.md) | Anweisungen für den Hub |
| 1 | my_workflows | [HUB.md](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/HUB.md) | Einbindung und offene Betriebsschritte |
| 1 | my_workflows | [.github/workflows/inventory.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/.github/workflows/inventory.yml) | Inventarabgleich nach Push auf main oder manuellem Start |
| 1 | my_workflows | [scripts/sync_repo.py](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/scripts/sync_repo.py) | Generiert Inventar und synchronisiert Anleitungen |
| 2 | my_workflows | [agents/triage/run.py](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/agents/triage/run.py) | Priorisiert freigegebene Issues |
| 3 | my_workflows | [.github/workflows/project-verification.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/.github/workflows/project-verification.yml) | Prüft den Hub selbst |
| 3 | my_workflows | [scripts/validate_automation.py](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/scripts/validate_automation.py) | Schema, Ruff und zizmor. Vorlagen erst mit --templates-strict verbindlich prüfen. |
| 3 | my_workflows | [.github/workflows/pr.yml](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/.github/workflows/pr.yml) | Wiederverwendbare PR-Prüfung über workflow_call |
| 3 | my_workflows | [agents/test/run.sh](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/agents/test/run.sh) | Startet projektspezifische Tests |
| 3 | my_workflows | [agents/docs/run.sh](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/agents/docs/run.sh) | Zeigt Dokumentationsänderungen |
| 3 | DS-Scripts | [tests/test_wizards.py](https://github.com/dsactivi-2/DS-Scripts/blob/665cbb082f31ff182d806b246fce8536d5b3023c/tests/test_wizards.py) | Tests der Wizards |
| 4 | DS-Scripts | [automation/repo_wizard.py](https://github.com/dsactivi-2/DS-Scripts/blob/665cbb082f31ff182d806b246fce8536d5b3023c/automation/repo_wizard.py) | Legt neue private Repos mit Kit und Ruleset an. Standardmäßig null Reviews und repair-close. |
| 5 | my_workflows | [agents/coder/run.sh](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/agents/coder/run.sh) | Codex-CLI mit optionalem Draft-PR und expliziter Dateiliste |
| 5 | my_workflows | [tests/test_coder_publication.py](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/tests/test_coder_publication.py) | Tests der Veröffentlichung durch den Coder |
| 6 | my_workflows | [repo-kit/recover_pr.py](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/repo-kit/recover_pr.py) | Formatiert Python, wiederholt Jobs und kommentiert oder schließt |
| 6 | my_workflows | [tests/test_pr_recovery.py](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/tests/test_pr_recovery.py) | Isolierte Tests der Fehlerbehandlung |
| 7 | my_workflows | [agents/review/run.sh](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/agents/review/run.sh) | Statische Prüfung |
| 7 | my_workflows | [agents/review/model_review.py](https://github.com/dsactivi-2/my_workflows/blob/56f707efbe8253820461a30b658e4f4916b6a0a3/agents/review/model_review.py) | Optionales Modellreview mit Fehlerstatus bei Befunden |
| 9 | DS-Scripts | [automation/agent_wizard.py](https://github.com/dsactivi-2/DS-Scripts/blob/665cbb082f31ff182d806b246fce8536d5b3023c/automation/agent_wizard.py) | Manuelle Bereitstellung von LiveKit-Agenten |
| 9 | DS-Scripts | [docs/wizard-status.md](https://github.com/dsactivi-2/DS-Scripts/blob/665cbb082f31ff182d806b246fce8536d5b3023c/docs/wizard-status.md) | Dokumentierte offene Pilot- und Betriebsprüfungen |

## Abnahme im Pilotprojekt

1. Ein freigegebenes Issue erzeugt genau einen Draft-PR. Ein gesperrtes Issue erzeugt keinen.
2. Ein absichtlich falsches fachliches Ergebnis lässt den Pflichtcheck scheitern. Der Merge bleibt gesperrt.
3. Ein Reparaturauftrag erhält bereinigte Fehlerdaten und die Akzeptanzkriterien. Er korrigiert den Code auf demselben Branch. Der neue Stand durchläuft alle Pflichtchecks.
4. Ein überholter Lauf darf nach einem neueren Commit nichts schreiben. Zwei parallele Fehler erzeugen nur einen Reparaturauftrag.
5. Nach drei erfolglosen Reparaturen bleibt der PR offen. Ein Mensch erhält den Fehlerbericht. Ein manueller Stopp verhindert weitere Versuche.
6. Ein Wechsel von Draft auf prüfbereit startet Review und Vorschau ohne zusätzlichen Commit.
7. Erst nach unabhängiger Freigabe ist der Merge möglich. Ein Deployment benötigt eine eigene Freigabe. Nach dem Deployment werden Erreichbarkeit und Kernfunktion geprüft.

