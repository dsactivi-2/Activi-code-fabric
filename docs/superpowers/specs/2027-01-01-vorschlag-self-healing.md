# Vorschlag: Self-Healing CI/CD (Originaltext, unverändert)

Du möchtest einen **weitgehend autonomen KI-Entwicklungsworkflow mit automatischer Fehlerkorrektur (Self-Healing CI/CD)** aufbauen.

Die KI soll Aufgaben erhalten, planen, programmieren, testen, Fehler selbstständig beheben und dir erst dann das Ergebnis zur Freigabe vorlegen.

Ich würde das Ganze in zwei Bereiche unterteilen.

# 1. Wie bekommt die KI ihre Aufgaben? – Best Practice

Ich empfehle dir, mit einer Kombination aus **Projektdokumentation, GitHub Issues und klar definierten Arbeitspaketen** zu arbeiten.

Die KI sollte jederzeit nachvollziehen können, was das Projekt ist, wie es funktioniert und was sie konkret verändern soll.

## 1.1 Zentrale Projektdokumentation

Folgende Struktur würde ich in deinem Repository anlegen:

```text
📦 Mein-Projekt
│
├── 📄 README.md
├── 📄 AGENTS.md
│
├── 📁 docs/
│   ├── 📄 PRODUCT.md
│   ├── 📄 ARCHITECTURE.md
│   ├── 📄 ROADMAP.md
│   ├── 📄 CODING_STANDARDS.md
│   ├── 📄 SECURITY.md
│   ├── 📄 TESTING.md
│   ├── 📄 DATABASE.md
│   └── 📁 decisions/
│
├── 📁 .github/
│   ├── 📄 copilot-instructions.md
│   ├── 📁 ISSUE_TEMPLATE/
│   └── 📁 workflows/
│       ├── 📄 ci.yml
│       ├── 📄 ai-repair.yml
│       ├── 📄 security.yml
│       └── 📄 deploy.yml
│
├── 📁 src/
└── 📁 tests/
```

| Datei | Aufgabe |
|---|---|
| `README.md` | Projektübersicht und Installation |
| `AGENTS.md` | Arbeitsanweisungen für unterstützende KI-Agenten wie Codex |
| `PRODUCT.md` | Was das Produkt können soll |
| `ARCHITECTURE.md` | Technischer Aufbau und Zusammenhänge |
| `ROADMAP.md` | Entwicklungsphasen und langfristige Ziele |
| `CODING_STANDARDS.md` | Regeln für die Programmierung |
| `SECURITY.md` | Sicherheitsanforderungen |
| `TESTING.md` | Teststrategie und Testbefehle |
| `DATABASE.md` | Datenbankstruktur |
| `decisions/` | Dokumentation wichtiger technischer Entscheidungen |
| `copilot-instructions.md` | Repository-Anweisungen für GitHub Copilot |

Dabei solltest du doppelte und widersprüchliche Anweisungen vermeiden.

## 1.2 Die wichtigste Datei für deine KI – AGENTS.md

Hier definierst du, wie die KI grundsätzlich arbeiten soll.

Beispielsweise:

```markdown
# Anweisungen für KI-Agenten

## Vor der Entwicklung

- Lies das zugewiesene GitHub Issue vollständig.
- Prüfe die relevante Projektdokumentation.
- Untersuche den bestehenden Code.
- Erstelle einen kurzen Implementierungsplan.
- Prüfe mögliche Auswirkungen auf bestehende Funktionen.

## Während der Entwicklung

- Bearbeite ausschließlich die zugewiesene Aufgabe.
- Verwende die bestehende Architektur.
- Vermeide unnötige Änderungen.
- Schreibe Tests für neue Funktionen.
- Aktualisiere betroffene Dokumentation.
- Verwende einen eigenen Feature-Branch.

## Bei Fehlern

- Analysiere die Fehlermeldung.
- Ermittle die tatsächliche Fehlerursache.
- Behebe die Ursache.
- Führe die Tests erneut aus.
- Dokumentiere die Fehlerbehebung.

## Verbotene Aktionen

- Direkt auf main pushen.
- Pull Requests selbstständig mergen.
- Sicherheitsprüfungen deaktivieren.
- Fehlerhafte Tests löschen oder überspringen.
- Schutzregeln oder CI-Workflows verändern.
- Zugangsdaten veröffentlichen.
- Produktionsdaten ohne Freigabe verändern.

## Abschlussbedingungen

- Alle erforderlichen Tests bestanden.
- Build erfolgreich.
- Keine neuen relevanten Sicherheitsprobleme.
- Akzeptanzkriterien erfüllt.
- Dokumentation aktualisiert.
- Pull Request zur menschlichen Prüfung bereit.
```

Wichtig ist, dass solche Anweisungen durch technische Berechtigungen und GitHub-Regeln ergänzt werden. Eine Markdown-Datei allein garantiert keine Einhaltung.

# 2. Wie groß sollten die Aufgaben für die KI sein?

Ich empfehle eine hierarchische Aufteilung.

```text
📦 Gesamtprojekt
    │
    ├── Phase 1 – Grundsystem
    │   ├── Issue 1 – Projektstruktur
    │   ├── Issue 2 – Datenbank
    │   └── Issue 3 – Testumgebung
    │
    ├── Phase 2 – Benutzerverwaltung
    │   ├── Issue 4 – Registrierung
    │   ├── Issue 5 – Login
    │   ├── Issue 6 – Passwort zurücksetzen
    │   └── Issue 7 – Benutzerprofil
    │
    └── Phase 3 – Dashboard
        ├── Issue 8 – Navigation
        ├── Issue 9 – Statistiken
        └── Issue 10 – Einstellungen
```

### Meine Empfehlung zur Aufgabengröße

| Ebene | Umfang |
|---|---|
| Projekt | Gesamtes Produkt |
| Roadmap | Langfristige Planung |
| Milestone | Eine Entwicklungsphase |
| Epic | Ein größerer Funktionsbereich |
| Issue | Eine klar abgegrenzte, überprüfbare Aufgabe |
| Sub-Issue | Eine Teilaufgabe |
| Pull Request | Eine zusammenhängende Umsetzung |

**Grundregel: Ein Issue → ein Branch → ein Pull Request.**

Eine Aufgabe sollte möglichst unabhängig getestet, überprüft und bei Bedarf rückgängig gemacht werden können.

## 2.1 Beispiel eines gut geschriebenen KI-Issues

Anstatt der KI einfach „Baue einen Login“ zu schreiben, würde ich ein Issue folgendermaßen erstellen:

```markdown
# Benutzer-Login implementieren

## Ziel

Registrierte Benutzer sollen sich mit E-Mail-Adresse
und Passwort anmelden können.

## Anforderungen

- Eingabefeld für E-Mail-Adresse
- Eingabefeld für Passwort
- Login-Button
- Eingabevalidierung
- Fehlermeldung bei ungültigen Zugangsdaten
- Weiterleitung zum Dashboard nach erfolgreichem Login

## Technische Vorgaben

- Bestehendes Authentifizierungssystem verwenden
- Bestehende UI-Komponenten verwenden
- Keine neuen Abhängigkeiten ohne Begründung

## Akzeptanzkriterien

- [ ] Gültige Zugangsdaten ermöglichen den Login
- [ ] Ungültige Zugangsdaten werden abgelehnt
- [ ] Leere Felder werden erkannt
- [ ] Erfolgreicher Login öffnet das Dashboard
- [ ] Passwörter erscheinen nicht in Logs
- [ ] Bestehende Funktionen funktionieren weiterhin

## Erforderliche Tests

- Unit-Tests
- Integrationstests
- Browser-Test für erfolgreichen Login
- Browser-Test für fehlgeschlagenen Login

## Außerhalb des Aufgabenbereichs

- Registrierung
- Passwort zurücksetzen
- Änderungen am Datenbankschema

## Abhängigkeiten

- Issue #4 muss abgeschlossen sein.
```

So weiß die KI auch, wann ihre Aufgabe tatsächlich abgeschlossen ist.

# 3. Dein erweiterter KI-Workflow mit automatischer Fehlerkorrektur

Das ist der Ablauf, den ich für dein Vorhaben empfehlen würde.

```text
             👤 Du beschreibst deine Idee
                         ↓
              🧠 KI analysiert das Ziel
                         ↓
              📋 KI erstellt einen Plan
                         ↓
           📦 KI erstellt GitHub Issues
                         ↓
              👤 Du genehmigst den Plan
                         ↓
           ┌─────────────────────────────┐
           │ 🤖 KI übernimmt ein Issue   │
           │ Liest die Dokumentation     │
           │ Erstellt einen Branch       │
           │ Programmiert die Funktion   │
           │ Schreibt passende Tests     │
           └─────────────────────────────┘
                         ↓
                📦 Draft Pull Request
                         ↓
           ┌─────────────────────────────┐
       ┌──→│ 🔍 Automatische Codeprüfung │
       │   │ 🧪 Unit-Tests               │
       │   │ 🧩 Integrationstests        │
       │   │ 🌐 Browser-Tests            │
       │   │ 🛡️ Sicherheitsprüfung       │
       │   │ 🏗️ Build                    │
       │   └─────────────────────────────┘
       │                 ↓
       │         Alle Tests bestanden?
       │            ↙          ↘
       │         ❌ Nein       ✅ Ja
       │            ↓             ↓
       │    🤖 KI-Fehleranalyse   🤖 KI-Code-Review
       │            ↓             ↓
       │    Ursache ermitteln    Probleme gefunden?
       │            ↓             ↙          ↘
       │    Fehler korrigieren ← Ja          Nein
       │            ↓                          ↓
       │    Neuer Commit               👤 Deine Prüfung
       │            ↓                          ↓
       └──── Erneut testen               Deine Freigabe
                                             ↓
                                       Merge in main
                                             ↓
                                    🚀 Veröffentlichung
                                             ↓
                                    📊 Überwachung
```

Bei diesem Workflow bleibt der Merge bei Fehlern blockiert. Gleichzeitig beginnt automatisch die Fehlerbehebung.

# 4. Wie funktioniert die automatische Reparaturschleife?

Dafür brauchst du einen Mechanismus, der bei fehlgeschlagenen GitHub-Actions-Prüfungen einen KI-Agenten beauftragt.

Das nennt man häufig einen **AI Repair Loop**.

### Beispiel aus der Praxis

Die KI hat einen Login programmiert.

GitHub Actions liefert folgendes Ergebnis:

| Prüfung | Ergebnis |
|---|---|
| Codequalität | ✅ Bestanden |
| Unit-Tests | ✅ Bestanden |
| Integrationstests | ❌ Fehlgeschlagen |
| Browser-Tests | ❌ Fehlgeschlagen |
| Sicherheitsprüfung | ✅ Bestanden |
| Build | ✅ Bestanden |

Die Fehlermeldung lautet:

```text
Login test failed

Expected redirect to /dashboard
Received /login

Expected HTTP status 200
Received HTTP status 401
```

Jetzt wird automatisch ein Reparaturagent beauftragt.

Dieser erhält:

- Das ursprüngliche GitHub Issue
- Die Akzeptanzkriterien
- Den aktuellen Code und die Änderungen
- Die bereinigten Fehlerprotokolle
- Die fehlgeschlagenen Tests
- Die bisherigen Reparaturversuche

Anschließend analysiert er die Ursache, korrigiert den Code und erstellt einen neuen Commit auf demselben Branch.

Dadurch werden die Prüfungen erneut gestartet, sofern die entsprechenden GitHub-Trigger und Berechtigungen eingerichtet sind.

## 4.1 Wie oft soll die KI versuchen, den Fehler zu beheben?

Ich würde keine unbegrenzte Schleife einrichten.

| Versuch | Aktion |
|---|---|
| 1 | Ursprünglicher KI-Agent korrigiert den Fehler |
| 2 | Erneute Analyse unter Einbeziehung des ersten Versuchs |
| 3 | Unabhängiger KI-Agent untersucht die Ursache |
| Danach | Automatische Bearbeitung stoppen und dich benachrichtigen |

```text
❌ Test fehlgeschlagen
        ↓
🤖 Reparaturversuch 1
        ↓
❌ Weiterhin fehlerhaft
        ↓
🤖 Reparaturversuch 2
        ↓
❌ Weiterhin fehlerhaft
        ↓
🧠 Unabhängiger KI-Agent
        ↓
❌ Weiterhin fehlerhaft
        ↓
🛑 Automatisierung stoppen
        ↓
📩 Fehlerbericht an dich
```

Damit verhinderst du Endlosschleifen, unnötige KI-Kosten und immer größere Änderungen am Code.

Infrastrukturfehler, fehlende Berechtigungen und vorübergehende Ausfälle sollten separat behandelt werden. Sie benötigen häufig keine Codeänderung.

# 5. Eine KI oder mehrere KI-Agenten?

Ich würde für dein Vorhaben verschiedene Rollen verwenden.

| Agent | Aufgabe |
|---|---|
| 🧠 **Planner Agent** | Anforderungen analysieren, Aufgaben aufteilen |
| 👨‍💻 **Developer Agent** | Code implementieren |
| 🧪 **QA Agent** | Testfälle entwickeln und Anforderungen überprüfen |
| 🔧 **Repair Agent** | Fehlgeschlagene Prüfungen analysieren und Fehler beheben |
| 🔍 **Review Agent** | Änderungen unabhängig kontrollieren |
| 🛡️ **Security Agent** | Sicherheitsrelevante Änderungen überprüfen |
| 👤 **Du** | Entscheidungen und endgültige Freigabe |

Dafür brauchst du nicht zwingend sechs verschiedene KI-Modelle. Du kannst dasselbe Modell in getrennten Sitzungen mit unterschiedlichen Aufgaben, Kontexten und Berechtigungen verwenden.

### Welche Rollen sollten unabhängig voneinander arbeiten?

| Kombination | Empfehlung |
|---|---|
| Programmierung und erste Fehlerkorrektur | Gleicher Agent |
| Programmierung und abschließendes Review | Unabhängiger Agent |
| Programmierung und Abnahmetests | Möglichst unabhängig |
| Wiederholt fehlgeschlagene Reparaturen | Neuer Agent |
| Endgültige Freigabe | Mensch |

Ein unabhängiger Reviewer kann Annahmen hinterfragen, die der ursprüngliche Entwickler übernommen hat.

# 6. Wie setzt du das technisch mit GitHub um?

Dafür würde ich folgende Komponenten kombinieren.

| Komponente | Funktion |
|---|---|
| **GitHub Issues** | Aufgabenverwaltung |
| **GitHub Projects** | Fortschritt und Planung |
| **GitHub Milestones** | Entwicklungsphasen |
| **Codex oder Copilot Coding Agent** | Programmierung und Fehlerkorrektur |
| **GitHub Actions** | Automatische Ausführung und Steuerung |
| **Playwright** | Automatische Browsertests |
| **CodeQL** | Statische Sicherheitsanalyse |
| **Dependabot** | Abhängigkeiten überwachen |
| **GitHub Rulesets** | Merge-Schutz |
| **GitHub Environments** | Veröffentlichungsfreigabe |

## 6.1 Die GitHub-Actions-Workflows

Ich würde die Automatisierung auf mehrere Dateien aufteilen.

| Workflow | Auslöser | Aufgabe |
|---|---|---|
| `ai-planning.yml` | Freigegebene Projektanforderung | Aufgaben erstellen |
| `ai-development.yml` | Issue mit Label `ai-ready` | Programmierung starten |
| `ci.yml` | Neuer Pull Request oder Commit | Tests und Build |
| `ai-repair.yml` | Fehlgeschlagener CI-Lauf | Reparaturauftrag starten |
| `ai-review.yml` | Erfolgreiche Prüfungen | Unabhängiges Review |
| `deploy.yml` | Merge in `main` | Veröffentlichung |
| `monitoring.yml` | Nach Veröffentlichung oder zeitgesteuert | Verfügbarkeit prüfen |

Die KI-Workflows musst du mit einem geeigneten Agenten beziehungsweise einer API verbinden. GitHub Actions allein programmiert und repariert keinen Code.

Für die Reparaturschleife brauchst du außerdem einen Versuchszähler pro Pull Request, Schutz vor parallelen Reparaturen und einen zuverlässigen Mechanismus zum erneuten Starten der Tests. Ein normaler Push mit dem GitHub-Actions-`GITHUB_TOKEN` löst beispielsweise üblicherweise keine weiteren Push-Workflows aus.

# 7. Steuerung durch GitHub Labels

Du könntest den kompletten Workflow über Labels sichtbar machen und steuern.

| Label | Bedeutung |
|---|---|
| 🟣 `ai-planning` | KI soll die Aufgabe planen |
| 🔵 `ai-ready` | Aufgabe für die Umsetzung freigegeben |
| 🟡 `ai-working` | KI programmiert |
| 🟠 `ai-testing` | Tests laufen |
| 🔴 `ai-repair` | KI behebt Fehler |
| 🟣 `ai-review` | Unabhängige Prüfung |
| 🟢 `ready-for-approval` | Bereit für deine Freigabe |
| 🔴 `human-required` | Menschliche Entscheidung notwendig |
| ⚫ `ai-stop` | Automatisierung stoppen |
| 🟢 `completed` | Aufgabe abgeschlossen |

Die Berechtigung, Aufgaben zur automatischen Bearbeitung freizugeben, sollte auf vertrauenswürdige Personen beschränkt sein.

Damit könntest du in GitHub Projects ein übersichtliches Board erstellen.

```text
┌────────────┬────────────┬────────────┬────────────┬────────────┐
│ Geplant    │ Entwicklung│ Tests      │ Reparatur  │ Freigabe   │
├────────────┼────────────┼────────────┼────────────┼────────────┤
│ Dashboard  │ Login      │ Profil     │ Suche      │ Navigation │
│ Statistik  │            │            │            │            │
│ Export     │            │            │            │            │
└────────────┴────────────┴────────────┴────────────┴────────────┘
```

# 8. Besonders wichtig – Die KI darf sich nicht selbst durch die Tests schummeln

Eine Gefahr bei automatischer Fehlerkorrektur besteht darin, dass die KI einen Test verändert, damit er wieder besteht, obwohl die eigentliche Funktion weiterhin defekt ist.

Deshalb würde ich folgende Regeln technisch durchsetzen.

| Aktion | KI-Berechtigung |
|---|---|
| Anwendungscode schreiben | ✅ Erlaubt |
| Fehler korrigieren | ✅ Erlaubt |
| Neue Tests hinzufügen | ✅ Erlaubt |
| Dokumentation aktualisieren | ✅ Erlaubt |
| Eigene Feature-Branches bearbeiten | ✅ Erlaubt |
| Pull Requests erstellen | ✅ Erlaubt |
| Bestehende Abnahmetests abschwächen | 🔒 Geschützt |
| Tests deaktivieren oder löschen | 🔒 Geschützt |
| CI/CD-Workflows verändern | 🔒 Geschützt |
| Sicherheitsregeln verändern | 🔒 Gesperrt |
| Produktionszugangsdaten auslesen | 🔒 Gesperrt |
| Direkt auf `main` pushen | 🔒 Gesperrt |
| Eigene Pull Requests genehmigen | 🔒 Gesperrt |
| Selbstständig mergen | 🔒 Gesperrt |
| Produktion veröffentlichen | 🔒 Nur nach Freigabe |

Dafür eignen sich unter anderem Rulesets, verpflichtende Reviews, `CODEOWNERS`, eingeschränkte GitHub-App-Berechtigungen und isolierte Testumgebungen.

Auch Fehlerprotokolle und Inhalte aus Issues müssen als potenziell unvertrauenswürdige Eingaben behandelt werden. Ein Reparaturagent sollte keine Produktions-Secrets erhalten.

# 9. Wie ich das Ganze schrittweise aufbauen würde

| Phase | Umsetzung |
|---|---|
| **Phase 1** | Projektdokumentation und `AGENTS.md` |
| **Phase 2** | Issue-Vorlagen, Labels und GitHub Projects |
| **Phase 3** | Automatische Tests, Build und Sicherheitsprüfungen |
| **Phase 4** | Branch-Schutz und Merge-Regeln |
| **Phase 5** | KI-gestützte Programmierung |
| **Phase 6** | Automatische Reparaturschleife |
| **Phase 7** | Unabhängiger KI-Reviewer |
| **Phase 8** | Testumgebung und automatische Browsertests |
| **Phase 9** | Veröffentlichung mit menschlicher Freigabe |
| **Phase 10** | Monitoring und automatische Fehlererfassung |

## 10. Mein vorgeschlagenes Endziel für dich

Im fertigen Zustand könntest du beispielsweise einfach schreiben:

> Ich möchte, dass Benutzer ihr Passwort per E-Mail zurücksetzen können.

Danach passiert Folgendes:

1. Die KI analysiert dein bestehendes Projekt.
2. Sie erstellt einen Entwicklungsplan.
3. Sie zerlegt ihn in einzelne GitHub Issues.
4. Du genehmigst den Plan.
5. Die KI programmiert die einzelnen Funktionen.
6. Sie schreibt und ergänzt Tests.
7. GitHub Actions überprüft die Änderungen.
8. Bei Fehlern versucht die KI automatisch, diese zu beheben.
9. Ein unabhängiger KI-Agent kontrolliert das Ergebnis.
10. Eine Vorschau wird in einer Testumgebung bereitgestellt.
11. Du erhältst einen verständlichen Abschlussbericht.
12. Du überprüfst das Ergebnis und genehmigst den Merge.
13. Die Veröffentlichung erfolgt nach den festgelegten Freigaberegeln.

**Deine Hauptaufgabe wäre damit die Produktplanung, die Entscheidung bei Unklarheiten und die endgültige Freigabe.** Die wiederkehrende Entwicklungsarbeit könnte weitgehend automatisiert werden.

Eine vollständige Fehlerfreiheit kann auch dieser Workflow nicht garantieren. Wie zuverlässig er funktioniert, hängt insbesondere von der Qualität der Anforderungen, der unabhängigen Tests und der technischen Schutzregeln ab.
