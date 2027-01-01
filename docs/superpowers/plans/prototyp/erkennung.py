"""Erkennt benutzte Dienste mit Beleg, ohne Netz und Modell. Aufruf: erkennung.py ORDNER"""

import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ENDE = r"(?!\.?[\w-])"  # api.stripe.com.mirror.io gehört nicht zu Stripe

# Name: (Spur im Code, Paketname). Dazu zählen NAME_…KEY|TOKEN|SECRET|URL und der n8n-Baustein.
# Was hier fehlt, erscheint mit seiner Adresse unter „unbekannt“.
DIENSTE = {
    "airtable": (rf"(api|content)\.airtable\.com{ENDE}|import pyairtable\b", r"(py)?airtable"),
    "cloudflare": (rf"api\.cloudflare\.com{ENDE}|cloudflare:workers", r"wrangler|cloudflare"),
    "google": (rf"\.googleapis\.com{ENDE}", r"google-(genai|api|cloud).*|googleapis"),
    "livekit": (
        rf"\.livekit\.cloud{ENDE}|(from|import) (livekit\b|LiveKit)"
        r"|(from |\()['\"](@livekit/|livekit-)",
        r"livekit.*|@livekit/.*",
    ),
    "n8n": (r"n8n-nodes-base\.|(from |\()['\"]@n8n/", r"n8n.*|@n8n/.*"),
    "openai": (
        rf"api\.openai\.com{ENDE}|(from|import) openai\b|plugins import .*\bopenai\b"
        r"|(from |\()['\"]openai['\"]",
        r"openai|livekit-plugins-openai|@ai-sdk/openai",
    ),
    "postgres": (
        r"postgres(ql)?://|(from|import) (psycopg|asyncpg)|(from |\()['\"]pg['\"]",
        r"psycopg.*|asyncpg|pg",
    ),
    "qdrant": (
        r"(from|import) qdrant_client\b|(from |\()['\"]@qdrant/",
        r"qdrant-client|@qdrant/.*",
    ),
    "stripe": (rf"api\.stripe\.com{ENDE}|import stripe\b|(from |\()['\"]stripe['\"]", r"stripe"),
    "theirstack": (rf"api\.theirstack\.com{ENDE}", r"theirstack"),
}
SPUREN = {
    d: re.compile(rf"{spur}|\b{d.upper()}_(\w+_)?(KEY|TOKEN|SECRET|URL)\b|n8n-nodes-base\.{d}\b")
    for d, (spur, _) in DIENSTE.items()
}
CODE = re.compile(r"\.(py|[cm]?[jt]sx?|sh|go|rb|php|java|cs|swift|json)$")
KEIN_PRODUKT_ORDNER = re.compile(
    r"(^|/)(tests?|__tests__|e2e|evals?|docs|examples?|fixtures|mocks?|dev|node_modules|vendor|dist)/",
    re.I,
)
KEIN_PRODUKT_DATEI = re.compile(
    r"(^|/)(test_|conftest|mock)[^/]*$|\.(test|spec|min)\.|lock\.json$"
    r"|(^|/)(package|tsconfig|renovate)\.json$",
    re.I,
)
KOMMENTAR = re.compile(r"\s*(#|//|\*|/\*)")
ADRESSE = re.compile(r"https?://([a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)*\.[a-zA-Z]{2,})")
KEIN_DIENST = re.compile(
    r"(^|\.)(example(\.\w+)?|localhost|test|invalid|local)$"
    r"|(^|\.)(w3|json-schema|schemastore)\.org$|(^|\.)github\.com$"
    r"|^(docs|developers?)\.",
    re.I,
)
MAX_BELEGE = 3


def pakete(pfad: Path) -> list[str]:
    """Paketnamen aus package.json, pyproject.toml oder requirements*.txt."""
    text = pfad.read_text(encoding="utf-8")
    if pfad.name == "package.json":
        daten = json.loads(text)
        return [*daten.get("dependencies", {}), *daten.get("devDependencies", {})]
    if pfad.name == "pyproject.toml":
        projekt = tomllib.loads(text).get("project", {})
        zeilen = projekt.get("dependencies", [])
        zeilen += [
            z for gruppe in projekt.get("optional-dependencies", {}).values() for z in gruppe
        ]
    else:
        zeilen = text.splitlines()
    return [m[0] for z in zeilen if (m := re.match(r"[\w.-]+", z.strip()))]


def erkenne(ordner: Path) -> dict:
    """{"dienste": {name: {stand, belege}}, "unbekannt": {adresse: belege}}"""
    dateien = subprocess.run(
        ["git", "-C", str(ordner), "ls-files", "-z"], check=True, capture_output=True, text=True
    ).stdout.split("\0")[:-1]
    benutzt: dict[str, list[str]] = {}
    deklariert: dict[str, list[str]] = {}
    unbekannt: dict[str, list[str]] = {}
    for name in dateien:
        pfad = Path(ordner) / name
        if KEIN_PRODUKT_ORDNER.search(name) or not pfad.is_file():
            continue
        if re.search(r"(^|/)(package\.json|pyproject\.toml|requirements[^/]*\.txt)$", name):
            for dienst, (_, paket) in DIENSTE.items():
                if any(re.fullmatch(paket, p, re.I) for p in pakete(pfad)):
                    deklariert.setdefault(dienst, []).append(name)
        if re.search(r"(^|/)wrangler\.(toml|jsonc?)$", name):
            benutzt.setdefault("cloudflare", []).append(f"{name}:1")
        if not CODE.search(name) or KEIN_PRODUKT_DATEI.search(name):
            continue
        for nr, zeile in enumerate(
            pfad.read_text(encoding="utf-8", errors="replace").splitlines(), 1
        ):
            if KOMMENTAR.match(zeile):
                continue
            for dienst in (d for d, spur in SPUREN.items() if spur.search(zeile)):
                benutzt.setdefault(dienst, []).append(f"{name}:{nr}")
            for adresse in ADRESSE.findall(zeile):
                bekannt = any(spur.search(f"https://{adresse}") for spur in SPUREN.values())
                if not bekannt and not KEIN_DIENST.search(adresse):
                    unbekannt.setdefault(adresse.lower(), []).append(f"{name}:{nr}")
    dienste = {
        d: {"stand": "nur deklariert", "belege": b[:MAX_BELEGE]} for d, b in deklariert.items()
    }
    dienste |= {d: {"stand": "benutzt", "belege": b[:MAX_BELEGE]} for d, b in benutzt.items()}
    return {
        "dienste": dict(sorted(dienste.items())),
        "unbekannt": {a: b[:MAX_BELEGE] for a, b in sorted(unbekannt.items())},
    }


def abgleich(gefunden: dict, eintraege: dict[str, str]) -> list[str]:
    """Jeder benutzte Dienst braucht einen Eintrag: seine Prüfung oder den Grund, warum keine."""
    benutzt = {d: x["belege"] for d, x in gefunden["dienste"].items() if x["stand"] == "benutzt"}
    benutzt |= gefunden["unbekannt"]
    meldungen = [
        f"{d}: benutzt, aber ohne Eintrag ({b[0]})"
        for d, b in benutzt.items()
        if d not in eintraege
    ]
    meldungen += [
        f"{d}: Eintrag ohne Prüfung oder Grund" for d, e in eintraege.items() if not e.strip()
    ]
    meldungen += [
        f"{d}: eingetragen, aber nicht mehr benutzt" for d in eintraege if d not in benutzt
    ]
    return meldungen


if __name__ == "__main__":
    ziel = Path(sys.argv[1])
    ergebnis = erkenne(ziel)
    print(json.dumps(ergebnis, ensure_ascii=False, indent=2))
    datei = ziel / ".github" / "projekt.json"
    eintraege = json.loads(datei.read_text(encoding="utf-8"))["dienste"] if datei.exists() else {}
    fehlt = abgleich(ergebnis, eintraege)
    print("\n".join(fehlt) or "Alle Dienste haben einen Eintrag.", file=sys.stderr)
    sys.exit(bool(fehlt))
