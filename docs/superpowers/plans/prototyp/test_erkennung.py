import json
import subprocess

import pytest

from erkennung import abgleich, erkenne


@pytest.fixture
def projekt(tmp_path):
    def bauen(**dateien):
        for pfad, text in dateien.items():
            ziel = tmp_path / pfad
            ziel.parent.mkdir(parents=True, exist_ok=True)
            ziel.write_text(text, encoding="utf-8")
        subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
        subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
        return erkenne(tmp_path)

    return bauen


@pytest.mark.parametrize(
    "pfad,text,dienst,beleg",
    [
        ("src/a.ts", "\nconst u = 'https://api.stripe.com/v1/x';\n", "stripe", "src/a.ts:2"),
        ("a.py", 'url = os.environ["N8N_CALLBACK_URL"]\n', "n8n", "a.py:1"),
        ("a.py", "from livekit.plugins import openai\n", "openai", "a.py:1"),
        ("a.py", "from livekit import rtc\n", "livekit", "a.py:1"),
        ("flow.json", '{"type": "n8n-nodes-base.postgres"}\n', "postgres", "flow.json:1"),
        ("n8n/a.ts", "  type: 'n8n-nodes-base.airtable',\n", "airtable", "n8n/a.ts:1"),
        ("App/Ansicht.swift", "import LiveKit\n", "livekit", "App/Ansicht.swift:1"),
        ("web/wrangler.jsonc", "{}\n", "cloudflare", "web/wrangler.jsonc:1"),
    ],
)
def test_benutzt_mit_beleg(projekt, pfad, text, dienst, beleg):
    gefunden = projekt(**{pfad: text})
    assert gefunden["dienste"][dienst] == {"stand": "benutzt", "belege": [beleg]}
    assert gefunden["unbekannt"] == {}


@pytest.mark.parametrize(
    "pfad,text",
    [
        ("README.md", "https://api.stripe.com\n"),
        ("tests/a.py", "u = 'https://api.stripe.com'\n"),
        ("src/a.test.ts", "const u = 'https://api.stripe.com'\n"),
        ("test_a.py", "u = 'https://api.stripe.com'\n"),
        ("a.py", "# siehe https://api.stripe.com\n"),
        ("a.ts", "  // siehe https://api.stripe.com\n"),
        ("a.py", "art = 'stripe'\n"),
        ("a.ts", "type Anbieter = 'openai' | 'stripe';\n"),
        ("a.js", "const THEIRSTACK_SIZE_TRUSTED_FROM = 10;\n"),
        ("package-lock.json", '{"u": "https://api.stripe.com"}\n'),
        ("a.py", "import stripe_helpers\n"),
        ("a.py", "from openai_mock import x\n"),
        ("tests/fixtures/wrangler.toml", "name = 'x'\n"),
        ("examples/package.json", '{"dependencies": {"pg": "^8"}}'),
    ],
)
def test_nur_erwaehnt_zaehlt_nicht(projekt, pfad, text):
    assert projekt(**{pfad: text}) == {"dienste": {}, "unbekannt": {}}


@pytest.mark.parametrize(
    "pfad,text",
    [
        ("infra/package.json", '{"dependencies": {"pg": "^8"}}'),
        ("package.json", '{"devDependencies": {"pg": "^8"}}'),
        ("requirements.txt", "# Datenbank\npsycopg[binary]>=3\n"),
        ("pyproject.toml", "[project]\ndependencies = ['psycopg>=3']\n"),
        ("pyproject.toml", "[project.optional-dependencies]\nx = ['psycopg>=3']\n"),
    ],
)
def test_paket_ohne_nutzung_ist_nur_deklariert(projekt, pfad, text):
    soll = {"postgres": {"stand": "nur deklariert", "belege": [pfad]}}
    assert projekt(**{pfad: text})["dienste"] == soll


def test_nutzung_geht_vor_paket_und_belege_sind_begrenzt(projekt):
    gefunden = projekt(
        **{"requirements.txt": "qdrant-client\n", "a.py": "import qdrant_client\n" * 5}
    )
    assert gefunden["dienste"]["qdrant"] == {
        "stand": "benutzt",
        "belege": ["a.py:1", "a.py:2", "a.py:3"],
    }


def test_unbekannter_dienst_wird_gemeldet_statt_verschwiegen(projekt):
    gefunden = projekt(
        **{
            "a.py": "u = 'https://api.neuer-dienst.io/v1'\n"
            "v = 'https://docs.neuer-dienst.io'\n"
            "w = 'http://localhost:80'\n"
            "x = 'https://a.example.com'\n"
            "y = 'https://www.jobportal.de/suche'\n"
        }
    )
    assert gefunden == {
        "dienste": {},
        "unbekannt": {"api.neuer-dienst.io": ["a.py:1"], "www.jobportal.de": ["a.py:5"]},
    }


def test_adresse_die_einen_dienst_nur_nachahmt_ist_unbekannt(projekt):
    gefunden = projekt(**{"a.py": "u = 'https://api.stripe.com.mirror.io/v1'\n"})
    assert gefunden == {"dienste": {}, "unbekannt": {"api.stripe.com.mirror.io": ["a.py:1"]}}


def test_im_arbeitsordner_geloeschte_paketdatei_wird_uebersprungen(projekt, tmp_path):
    projekt(**{"package.json": "{}", "a.py": "import stripe\n"})
    (tmp_path / "package.json").unlink()
    assert list(erkenne(tmp_path)["dienste"]) == ["stripe"]


def test_sucht_nach_uebersprungenen_dateien_und_zeilen_weiter(projekt, tmp_path):
    (tmp_path / "b.py").write_bytes(b"# Kommentar\nname = '\xff'\nimport qdrant_client\n")
    gefunden = projekt(
        **{"README.md": "x", "a/tests/x.py": "x", "a_test.md": "x", "c.py": "import stripe\n"}
    )
    assert gefunden["dienste"] == {
        "qdrant": {"stand": "benutzt", "belege": ["b.py:3"]},
        "stripe": {"stand": "benutzt", "belege": ["c.py:1"]},
    }


def test_kein_git_ordner_bricht_ab_statt_nichts_zu_finden(tmp_path):
    with pytest.raises(subprocess.CalledProcessError):
        erkenne(tmp_path)


def test_kaputte_paketdatei_bricht_ab(projekt):
    with pytest.raises(json.JSONDecodeError):
        projekt(**{"package.json": "{"})


GEFUNDEN = {
    "dienste": {
        "stripe": {"stand": "benutzt", "belege": ["a.py:1"]},
        "postgres": {"stand": "nur deklariert", "belege": ["package.json"]},
    },
    "unbekannt": {"api.x.io": ["b.py:2"]},
}


@pytest.mark.parametrize(
    "eintraege,soll",
    [
        (
            {},
            [
                "stripe: benutzt, aber ohne Eintrag (a.py:1)",
                "api.x.io: benutzt, aber ohne Eintrag (b.py:2)",
            ],
        ),
        ({"stripe": "Test", "api.x.io": "keine: nur Link"}, []),
        ({"stripe": " ", "api.x.io": "Test"}, ["stripe: Eintrag ohne Prüfung oder Grund"]),
        (
            {"stripe": "Test", "api.x.io": "Test", "airtable": "Drift"},
            ["airtable: eingetragen, aber nicht mehr benutzt"],
        ),
    ],
)
def test_abgleich(eintraege, soll):
    assert abgleich(GEFUNDEN, eintraege) == soll
