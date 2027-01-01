import subprocess

import pytest

import test_schutz as t

ALT = "def test_a():\n    assert 1 == 1\n    assert 2 == 2\n\ndef test_b():\n    assert 3 == 3\n"

TOML = "[project]\nversion='1'\n[tool.ruff]\nselect=['S']\n"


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
    (tmp_path / "pyproject.toml").write_text(TOML)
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
        (
            w("import pytest\n" + ALT.replace("def test_b", "@pytest.mark.skip\ndef test_b")),
            "übersprungene",
        ),
        (lambda p: (p / "pyproject.toml").write_text(TOML.replace("'S'", "")), "Prüfregeln"),
    ],
)
def test_rot(repo, fn, teil):
    assert any(teil in b for b in repo(fn))


@pytest.mark.parametrize(
    "fn",
    [
        lambda p: (p / "app.py").write_text("x=2\n"),
        lambda p: (p / "app.py").unlink(),
        w(ALT + "\ndef test_c():\n    assert True\n"),
        lambda p: (p / "tests/test_neu.py").write_text(ALT),
        lambda p: (p / "tests/test_ä.py").rename(p / "tests/test_z.py"),
        lambda p: None,
        lambda p: (p / "pyproject.toml").write_text(TOML.replace("'1'", "'2'")),
    ],
)
def test_gruen(repo, fn):
    assert repo(fn) == []


def test_bekannte_grenze_gleich_viele_pruefungen(repo):
    assert repo(w(ALT.replace("3 == 3", "True"))) == []
