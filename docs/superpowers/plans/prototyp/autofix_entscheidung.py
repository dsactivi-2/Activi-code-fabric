"""Entscheidet je Pull Request den nächsten Schritt. Reine Logik: kein Netz, kein Modell."""

from datetime import datetime, timedelta

REPARIERBAR = (
    "Tests und ruff (agent, n8n-Code-Nodes)",
    "Dashboard (Typen, Tests, Probe-Build)",
    "Code-Prüfung (ruff, Regelgruppe S)",
)
PFLICHT = (
    REPARIERBAR[0],
    REPARIERBAR[2],
    "Secret-Scan (gitleaks)",
    "Abhängigkeiten (pip-audit, npm audit)",
    "Graphify",
)
REVIEW = "KI-Review"
ROT = {"FAILURE", "TIMED_OUT", "ERROR", "STARTUP_FAILURE"}
LAEUFT = {"queued", "in_progress", "waiting", "pending", "requested"}
MAX_REPARATUR, MAX_KONFLIKT_COMMIT, MAX_KONFLIKT_PR, PAUSE = 3, 2, 6, timedelta(minutes=30)


def neueste(checks: list[dict]) -> dict[str, str]:
    """Nur der neueste Lauf je Name zählt; offene Läufe haben den Stand "" (leer)."""
    stand: dict[str, str] = {}
    for c in sorted(checks, key=lambda c: c.get("startedAt") or ""):
        wert = (c.get("conclusion") or c.get("state") or "").upper()
        stand[c.get("name") or c.get("context") or ""] = (
            "" if wert in {"PENDING", "EXPECTED"} else wert
        )
    return stand


def entscheide(pr: dict, laeufe: list[dict], jetzt: datetime) -> tuple[str, str, int]:
    """(aktion, grund, versuch); aktion: nichts | starten | eskalieren | bereit."""
    if {"human-required", "ai-stop"} & {x["name"] for x in pr.get("labels", [])}:
        return "nichts", "gestoppt", 0
    eigene = [r for r in laeufe if r["displayTitle"].startswith(f"OpenCode #{pr['number']}:")]
    if any(r["status"] in LAEUFT for r in eigene):
        return "nichts", "läuft", 0
    autofix = [r for r in eigene if ": Autofix " in r["displayTitle"]]
    konflikte = [r for r in autofix if ": Autofix conflict " in r["displayTitle"]]
    stand = neueste(pr.get("statusCheckRollup") or [])
    rot = [n for n, s in stand.items() if s in ROT]
    if pr["mergeable"] == "CONFLICTING" or pr["mergeStateStatus"] == "DIRTY":
        grund, zahl = "conflict", len(konflikte)
        am_commit = sum(pr["headRefOid"] in r["displayTitle"] for r in konflikte)
        erschoepft = zahl >= MAX_KONFLIKT_PR or am_commit >= MAX_KONFLIKT_COMMIT
    elif fremd := [n for n in rot if n in PFLICHT and n not in REPARIERBAR]:
        return "eskalieren", "nicht automatisch behebbar: " + ", ".join(fremd), 0
    elif stand.get(REVIEW) == "ERROR":
        return "eskalieren", "Review ohne Urteil", 0
    elif any(n in REPARIERBAR for n in rot) or REVIEW in rot:
        grund = "checks" if any(n in REPARIERBAR for n in rot) else "review"
        zahl = len(autofix) - len(konflikte)
        erschoepft = zahl >= MAX_REPARATUR
    elif pr["isDraft"] and all(stand.get(n) == "SUCCESS" for n in (*PFLICHT, REVIEW)):
        return "bereit", "alles grün", 0
    else:
        return "nichts", "wartet", 0
    if erschoepft:
        return "eskalieren", f"{zahl} Versuche ohne Erfolg ({grund})", zahl
    if any(jetzt - datetime.fromisoformat(r["createdAt"]) < PAUSE for r in autofix):
        return "nichts", "Pause", 0
    return "starten", grund, zahl + 1


PRUEFSCHRITTE = {
    "ruff check",
    "ruff format --check",
    "pytest (ohne live)",
    "Test-Schutz",
    "Doku-Folgestellen prüfen",
    "Typen und Tests",
    "Probe-Build ohne Upload",
    "Riskante Muster im Agent-Code suchen",
}


def ist_infrastruktur(job: dict) -> bool:
    """Erster Lauf scheitert vor den eigentlichen Prüfungen oder an der Zeit: einmal wiederholen."""
    if job["run_attempt"] > 1:
        return False
    rot = [s["name"] for s in job["steps"] if s["conclusion"] in ("failure", "timed_out")]
    return job["conclusion"] == "timed_out" or not PRUEFSCHRITTE.intersection(rot)
