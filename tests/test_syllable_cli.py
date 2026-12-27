"""Validate the concrete separators via their actual module entry points."""
import runpy
import sys

import pytest

from text_metrics.tools.syllable import Silva2011SyllableSeparator


@pytest.fixture(params=["ceci", "silva2011"])
def invoke(request, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def run(*args):
        monkeypatch.setattr(sys, "argv", [request.param, *args])
        runpy.run_module("text_metrics.tools.syllable." + request.param, run_name="__main__")

    return run


def test_word(invoke, capsys):
    invoke("casa")
    assert capsys.readouterr().out.strip() == "['ca', 'sa']"


def test_paired_files(invoke, tmp_path, capsys):
    (tmp_path / "words").write_text("casa\nteste\n", encoding="utf8")
    (tmp_path / "reference").write_text("ca-sa\ntes-te\n", encoding="utf8")
    invoke("words", "reference")
    assert "100.00%" in capsys.readouterr().out


def test_usage_without_inputs(invoke, capsys):
    with pytest.raises(SystemExit) as info:
        invoke()
    assert info.value.code == 2
    assert "usage" in capsys.readouterr().err.lower()


def test_legacy_silva_batch(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    folder = tmp_path / "test"
    folder.mkdir()
    (folder / "biderman-UTF-8.txt").write_text("casa,x\nteste,y\n", encoding="utf8")
    Silva2011SyllableSeparator()._test()
    assert (folder / "biderman_output.txt").read_text(encoding="utf8").splitlines() == [
        "ca sa - 2 silabas", "tes te - 2 silabas"]
