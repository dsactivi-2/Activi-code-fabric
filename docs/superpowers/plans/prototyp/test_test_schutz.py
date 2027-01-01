import json
import subprocess
from datetime import UTC, datetime, timedelta

import pytest

import test_schutz as t

ALT = "def test_a():\n    assert 1 == 1\n    assert 2 == 2\n\ndef test_b():\n    assert 3 == 3\n"

TOML = "[project]\nversion='1'\n[tool.ruff]\nselect=['S']\n"

PAKET = '{"version": "1", "scripts": {"test": "vitest run"}}'


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def g(*a):
        subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *a],
            check=True,
            capture_output=True,
        )

    g("init", "-q")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/test_ä.py").write_text(ALT)
    (tmp_path / "app.py").write_text("x=1\n")
    (tmp_path / "web_test.py").write_text("x=1\n")
    (tmp_path / "summe_test.py").write_text(ALT)
    (tmp_path / "einzel_test.py").write_text("def test_a():\n    assert 1 == 1\n")
    (tmp_path / "pyproject.toml").write_text(TOML)
    (tmp_path / "package.json").write_text(PAKET)
    (tmp_path / "src").mkdir()
    (tmp_path / "src/summe.test.ts").write_text("test('a', () => { expect(1).toBe(1) })\n")
    (tmp_path / "src/api.spec.md").write_text("# Beschreibung\n")
    (tmp_path / "test_wurzel.py").write_text(ALT)
    g("add", "-A")
    g("commit", "-qm", "a")

    def aendern(fn):
        fn(tmp_path)
        g("add", "-A")
        g("commit", "-qm", "b", "--allow-empty")
        return t.befunde("HEAD~1", "HEAD")

    return aendern


def w(text):
    return lambda p: (p / "tests/test_ä.py").write_text(text)


@pytest.mark.parametrize(
    "fn,teil",
    [
        (lambda p: (p / "tests/test_ä.py").unlink(), "gelöscht"),
        (lambda p: (p / "tests/test_ä.py").rename(p / "alt.py"), "gelöscht"),
        (w(ALT.replace("def test_b", "def b")), "Testfälle"),
        (w(ALT.replace("    assert 2 == 2\n", "")), "Prüfungen"),
        (w(ALT.replace("    assert 2 == 2", "    # assert 2 == 2")), "Prüfungen"),
        (
            lambda p: (p / "src/summe.test.ts").write_text(
                "test('a', () => {\n  // expect(1)\n})\n"
            ),
            "src/summe.test.ts: weniger Prüfungen",
        ),
        (
            w("import pytest\n" + ALT.replace("def test_b", "@pytest.mark.skip\ndef test_b")),
            "übersprungene",
        ),
        (lambda p: (p / "pyproject.toml").write_text(TOML.replace("'S'", "")), "Prüfregeln"),
        (lambda p: (p / "pyproject.toml").unlink(), "Prüfregeln"),
        (
            lambda p: (p / "package.json").write_text(PAKET.replace("vitest run", "true")),
            "Prüfregeln",
        ),
        (lambda p: (p / "src/summe.test.ts").unlink(), "src/summe.test.ts: Testdatei gelöscht"),
        (lambda p: (p / "test_wurzel.py").unlink(), "test_wurzel.py: Testdatei gelöscht"),
        (lambda p: (p / "einzel_test.py").unlink(), "einzel_test.py: Testdatei gelöscht"),
        (lambda p: (p / "summe_test.py").rename(p / "summe.py"), "summe_test.py: Testdatei"),
        (lambda p: (p / "summe_test.py").write_text("x=1\n"), "summe_test.py: Testdatei"),
        (
            lambda p: (p / "summe_test.py").write_text(ALT.replace("    assert 2 == 2\n", "")),
            "summe_test.py: weniger Prüfungen",
        ),
    ],
)
def test_rot(repo, fn, teil):
    assert any(teil in b for b in repo(fn))


@pytest.mark.parametrize(
    "fn",
    [
        lambda p: (p / "app.py").write_text("x=2\n"),
        lambda p: (p / "app.py").unlink(),
        lambda p: (p / "web_test.py").unlink(),  # Produktcode trotz des Namens
        lambda p: (p / "web_test.py").write_text("x=2\n"),
        lambda p: (p / "summe_test.py").rename(p / "betrag_test.py"),
        lambda p: (p / "neu_test.py").write_text(ALT),
        lambda p: (p / "src/api.spec.md").unlink(),  # Beschreibung, kein Test
        w(ALT + "\n# hier kein unittest.skip verwenden\n"),
        w(ALT + "\ndef test_c():\n    assert True\n"),
        lambda p: (p / "tests/test_neu.py").write_text(ALT),
        lambda p: (p / "tests/test_ä.py").rename(p / "tests/test_z.py"),
        lambda p: (p / "src/summe.test.ts").rename(p / "src/test_summe.test.ts"),
        lambda p: None,
        lambda p: (p / "pyproject.toml").write_text(TOML.replace("'1'", "'2'")),
        lambda p: (p / "package.json").write_text(PAKET.replace('"1"', '"2"')),
    ],
)
def test_gruen(repo, fn):
    assert repo(fn) == []


@pytest.mark.parametrize(
    "zeile",
    [
        "@unittest.skipIf(True, 'x')",
        "@skip('x')",
        "@unittest.expectedFailure",
        "raise unittest.SkipTest('x')",
        "self.skipTest('x')",
    ],
)
def test_rot_bei_skips_aus_unittest(repo, zeile):
    assert repo(w(ALT + f"\n{zeile}\n")) == ["tests/test_ä.py: mehr übersprungene Tests (0 -> 1)"]


@pytest.mark.parametrize(
    "alt,neu",
    [
        ("tests/test_ä.py", "tests/test_ä.py.bak"),
        ("tests/test_ä.py", "tests/hilfe.py"),
        ("tests/test_ä.py", "anders/test_ä.py"),
        ("src/summe.test.ts", "src/alt/summe.test.ts"),
        ("src/summe.test.ts", "src/summe.spec.ts"),
    ],
)
def test_rot_wenn_umbenannte_tests_nicht_mehr_laufen(repo, alt, neu):
    def umbenennen(p):
        (p / neu).parent.mkdir(exist_ok=True)
        (p / alt).rename(p / neu)

    assert repo(umbenennen) == [f"{alt}: Testdatei gelöscht, verschoben oder ohne Testfälle"]


def test_jede_datei_eines_diffs_wird_geprueft(repo):
    def aendern(p):
        (p / "app.py").rename(p / "app2.py")
        (p / "package.json").write_text(PAKET.replace("vitest run", "true"))
        (p / "pyproject.toml").write_text(TOML.replace("'S'", ""))
        (p / "src/summe.test.ts").unlink()
        (p / "src/neu.test.ts").write_text("test('neu', () => {})\nconst lang = 'ganz anders'\n")
        (p / "tests/test_ä.py").rename(p / "tests/test_b.py")
        (p / "test_wurzel.py").write_text(ALT.replace("    assert 2 == 2\n", ""))

    assert repo(aendern) == [
        "package.json: Prüfregeln geändert",
        "pyproject.toml: Prüfregeln geändert",
        "src/summe.test.ts: Testdatei gelöscht, verschoben oder ohne Testfälle",
        "test_wurzel.py: weniger Prüfungen (3 -> 2)",
    ]


def test_unbekannter_stand_bricht_ab_statt_gruen_zu_melden(repo):
    repo(lambda p: None)
    with pytest.raises(subprocess.CalledProcessError):
        t.befunde("gibt-es-nicht", "HEAD")


def test_bekannte_grenze_gleich_viele_pruefungen(repo):
    assert repo(w(ALT.replace("3 == 3", "True"))) == []


KOPF = datetime(2027, 1, 1, 12, 0, tzinfo=UTC)


def ereignis(wer, minuten, art="labeled", label="test-aenderung-ok"):
    zeit = (KOPF + timedelta(minutes=minuten)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"event": art, "actor": {"login": wer}, "created_at": zeit, "label": {"name": label}}


@pytest.mark.parametrize(
    "ereignisse,soll",
    [
        ([ereignis("dsactivi-2", 5)], True),
        ([ereignis("dsactivi-2", -5)], False),  # neuer Commit nach dem Label
        ([ereignis("dsactivi-2", 0)], False),
        ([ereignis("github-actions[bot]", 5)], False),  # Bot darf nicht freigeben
        ([ereignis("adelddev", 5)], False),
        ([ereignis("dsactivi-2", 5), ereignis("dsactivi-2", 6, "unlabeled")], False),
        ([ereignis("dsactivi-2", 6, "unlabeled"), ereignis("dsactivi-2", 5)], False),
        ([ereignis("dsactivi-2", 6, "unlabeled"), ereignis("dsactivi-2", 7)], True),
        ([ereignis("dsactivi-2", 5), ereignis("dsactivi-2", 9, label="bereit")], True),
        ([ereignis("dsactivi-2", 5, label="bereit")], False),
        ([{"event": "closed", "actor": None, "created_at": "2027-01-01T13:00:00Z"}], False),
        ([ereignis("dsactivi-2", 5) | {"actor": None}], False),  # gelöschtes Konto
        ([], False),
    ],
)
def test_freigabe(ereignisse, soll):
    assert t.freigegeben(ereignisse, KOPF) is soll


@pytest.mark.parametrize(
    "minuten,stand,code",
    [(5, "2027-01-01T12:00:00Z", 0), (-5, "2027-01-01T12:00:00Z", 1), (5, "", 1)],
)
def test_aufruf_rot_bis_zur_freigabe(repo, tmp_path, capsys, minuten, stand, code):
    repo(lambda p: (p / "test_wurzel.py").unlink())
    datei = tmp_path / "ereignisse.json"
    datei.write_text(json.dumps([ereignis("dsactivi-2", minuten)]))
    assert t.main("HEAD~1", "HEAD", str(datei), stand) == code
    assert "test_wurzel.py" in capsys.readouterr().out  # bleibt auch mit Freigabe sichtbar
