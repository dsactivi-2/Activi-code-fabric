from datetime import UTC, datetime, timedelta

import pytest

from autofix_entscheidung import (
    PFLICHT,
    REPARIERBAR,
    REVIEW,
    entscheide,
    ist_infrastruktur,
    neueste,
)

JETZT = datetime(2027, 1, 1, 12, tzinfo=UTC)


def c(n, s, t="2027-01-01T10:00:00Z"):
    return {"name": n, "conclusion": s, "startedAt": t}


GRUEN = [c(n, "SUCCESS") for n in PFLICHT] + [
    {"context": REVIEW, "state": "SUCCESS", "startedAt": "2027-01-01T10:00:00Z"}
]


def pr(**k):
    return {
        "number": 7,
        "headRefOid": "abc",
        "isDraft": True,
        "mergeable": "MERGEABLE",
        "mergeStateStatus": "BLOCKED",
        "labels": [],
        "statusCheckRollup": GRUEN,
    } | k


def lauf(art="checks", nr=7, sha="alt", status="completed", h=2):
    return {
        "displayTitle": f"OpenCode #{nr}: Autofix {art} {sha}",
        "status": status,
        "createdAt": (JETZT - timedelta(hours=h)).isoformat(),
    }


ROT = pr(statusCheckRollup=[*GRUEN, c(REPARIERBAR[0], "FAILURE", "2027-01-01T11:00:00Z")])


@pytest.mark.parametrize(
    "p,laeufe,soll",
    [
        (pr(), [], ("bereit", "alles grün", 0)),
        (pr(isDraft=False), [], ("nichts", "wartet", 0)),
        (ROT, [], ("starten", "checks", 1)),
        (ROT, [lauf()], ("starten", "checks", 2)),
        (ROT, [lauf(), lauf("review")], ("starten", "checks", 3)),
        (ROT, [lauf()] * 3, ("eskalieren", "3 Versuche ohne Erfolg (checks)", 3)),
        (ROT, [lauf("conflict")] * 3, ("starten", "checks", 1)),
        (ROT, [lauf(nr=70)] * 3, ("starten", "checks", 1)),
        (ROT, [lauf(h=0)], ("nichts", "Pause", 0)),
        (ROT, [lauf(status="in_progress")], ("nichts", "läuft", 0)),
        (ROT | {"labels": [{"name": "ai-stop"}]}, [], ("nichts", "gestoppt", 0)),
        (ROT | {"labels": [{"name": "human-required"}]}, [lauf()] * 3, ("nichts", "gestoppt", 0)),
        (pr(mergeable="CONFLICTING"), [], ("starten", "conflict", 1)),
        (
            pr(mergeable="CONFLICTING"),
            [lauf("conflict", sha="abc")] * 2,
            ("eskalieren", "2 Versuche ohne Erfolg (conflict)", 2),
        ),
        (
            pr(statusCheckRollup=[*GRUEN, c("Graphify", "FAILURE", "2027-01-01T11:00:00Z")]),
            [],
            ("eskalieren", "nicht automatisch behebbar: Graphify", 0),
        ),
        (
            pr(
                statusCheckRollup=[
                    *GRUEN,
                    {"context": REVIEW, "state": "FAILURE", "startedAt": "2027-01-01T11:00:00Z"},
                ]
            ),
            [],
            ("starten", "review", 1),
        ),
        (
            pr(statusCheckRollup=[*GRUEN, c(REPARIERBAR[0], "", "2027-01-01T11:00:00Z")]),
            [],
            ("nichts", "wartet", 0),
        ),
        (
            pr(statusCheckRollup=[c(REPARIERBAR[0], "FAILURE", "2027-01-01T09:00:00Z"), *GRUEN]),
            [],
            ("bereit", "alles grün", 0),
        ),
        (pr(statusCheckRollup=GRUEN[:-1]), [], ("nichts", "wartet", 0)),
        # Reihenfolge der Liste ist egal, nur die Startzeit zählt
        (
            pr(statusCheckRollup=[*GRUEN, c(REPARIERBAR[0], "FAILURE", "2027-01-01T09:00:00Z")]),
            [],
            ("bereit", "alles grün", 0),
        ),
        # Ein Lauf ohne Startzeit gilt als ältester
        (
            pr(statusCheckRollup=[*GRUEN, c(REPARIERBAR[0], "FAILURE", None)]),
            [],
            ("bereit", "alles grün", 0),
        ),
        (pr(mergeStateStatus="DIRTY"), [], ("starten", "conflict", 1)),
        (
            pr(mergeable="CONFLICTING"),
            [lauf("conflict", sha=f"alt{i}") for i in range(6)],
            ("eskalieren", "6 Versuche ohne Erfolg (conflict)", 6),
        ),
        # Genau 30 Minuten: Pause ist vorbei
        (ROT, [lauf(h=0.5)], ("starten", "checks", 2)),
    ],
)
def test_entscheidung(p, laeufe, soll):
    assert entscheide(p, laeufe, JETZT) == soll


def test_review_ohne_urteil_wird_gemeldet():
    status = {"context": REVIEW, "state": "ERROR", "startedAt": "2027-01-01T11:00:00Z"}
    soll = ("eskalieren", "Review ohne Urteil", 0)
    assert entscheide(pr(statusCheckRollup=[*GRUEN, status]), [], JETZT) == soll


@pytest.mark.parametrize("zustand", ["PENDING", "EXPECTED", "pending"])
def test_offener_status_hat_keinen_stand(zustand):
    assert neueste([{"context": REVIEW, "state": zustand, "startedAt": None}]) == {REVIEW: ""}


@pytest.mark.parametrize(
    "schritt,versuch,ergebnis,soll",
    [
        ("Python-Umgebung aus uv.lock", 1, "failure", True),
        ("Python-Umgebung aus uv.lock", 2, "failure", False),
        ("pytest (ohne live)", 1, "failure", False),
        ("pytest (ohne live)", 1, "timed_out", True),
    ],
)
def test_infrastruktur(schritt, versuch, ergebnis, soll):
    job = {
        "run_attempt": versuch,
        "conclusion": ergebnis,
        "steps": [
            {"name": "x", "conclusion": "success"},
            {"name": schritt, "conclusion": ergebnis},
        ],
    }
    assert ist_infrastruktur(job) is soll


def test_zeitlimit_in_pruefschritt_ist_keine_infrastruktur():
    schritt = {"name": "pytest (ohne live)", "conclusion": "timed_out"}
    job = {"run_attempt": 1, "conclusion": "failure", "steps": [schritt]}
    assert ist_infrastruktur(job) is False
