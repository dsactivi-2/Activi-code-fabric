"""Meldet, wenn ein Diff bestehende Tests schwächt. Aufruf: test_schutz.py BASIS KOPF"""

import json
import re
import subprocess
import sys
import tomllib

TESTS = re.compile(
    r"(^|/)(tests?|__tests__|e2e)/|(^|/)test_[^/]+\.py$|\.(test|spec)\.[cm]?[jt]sx?$", re.I
)
FALL = re.compile(r"^\s*(async\s+)?def test_|\b(test|it)\(")
PRUEFUNG = re.compile(r"\bassert\b|\bassert\.|\bexpect\(|pytest\.raises|\.assert_")
AUS = re.compile(
    r"mark\.(skip|xfail)|pytest\.(skip|xfail)\(|importorskip|\b(test|it|describe)\.(skip|todo|only)\b|skip:\s*true"
)


def git(*args: str) -> str:
    return subprocess.run(
        ["git", "-c", "core.quotepath=off", *args],
        check=True,
        capture_output=True,
        text=True,
        errors="replace",
    ).stdout


def zahl(muster: re.Pattern[str], text: str) -> int:
    return sum(bool(muster.search(z)) for z in text.splitlines())


def ist_test(rev: str, pfad: str) -> bool:
    """Bei x_test.py entscheidet der Inhalt: So kann auch Produktcode heißen."""
    if TESTS.search(pfad):
        return True
    return pfad.endswith("_test.py") and zahl(FALL, git("show", f"{rev}:{pfad}")) > 0


def pruefregeln(rev: str, pfad: str) -> object:
    """[tool] aus pyproject.toml oder scripts aus package.json: bestimmt, was geprüft wird."""
    text = git("show", f"{rev}:{pfad}")
    return (
        tomllib.loads(text).get("tool")
        if pfad.endswith(".toml")
        else json.loads(text).get("scripts")
    )


def befunde(basis: str, kopf: str) -> list[str]:
    gefunden = []
    teile = git("diff", "--name-status", "-z", "-M", basis, kopf).split("\0")[:-1]
    i = 0
    while i < len(teile):
        status, alt = teile[i], teile[i + 1]
        umbenannt = status[0] in "RC"
        neu = teile[i + 2] if umbenannt else alt
        i += 3 if umbenannt else 2
        if re.search(r"(^|/)(pyproject\.toml|package\.json)$", alt) and status[0] in "MD":
            if status[0] == "D" or pruefregeln(basis, alt) != pruefregeln(kopf, alt):
                gefunden.append(f"{alt}: Prüfregeln geändert")
        if status[0] in "AC" or not ist_test(basis, alt):
            continue
        if status[0] == "D" or not ist_test(kopf, neu):
            gefunden.append(f"{alt}: Testdatei gelöscht oder verschoben")
            continue
        vorher, nachher = git("show", f"{basis}:{alt}"), git("show", f"{kopf}:{neu}")
        for name, muster, schlecht in (
            ("weniger Testfälle", FALL, lambda a, b: b < a),
            ("weniger Prüfungen", PRUEFUNG, lambda a, b: b < a),
            ("mehr übersprungene Tests", AUS, lambda a, b: b > a),
        ):
            a, b = zahl(muster, vorher), zahl(muster, nachher)
            if schlecht(a, b):
                gefunden.append(f"{neu}: {name} ({a} -> {b})")
    return gefunden


if __name__ == "__main__":
    funde = befunde(sys.argv[1], sys.argv[2])
    print("\n".join(funde) or "Keine Abschwächung gefunden.")
    sys.exit(bool(funde))
