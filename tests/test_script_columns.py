"""Exercise the original entry points with all columns of their real catalog."""
import ast
import json
import os
from pathlib import Path
import runpy
import sys
from unittest.mock import Mock

import pytest

import text_metrics as tm

ROOT = Path(__file__).resolve().parents[1]


def columns(script):
    tree = ast.parse((ROOT / script).read_text(encoding="utf-8"))
    return next(ast.literal_eval(n.value) for n in tree.body
                if isinstance(n, ast.Assign) and n.targets[0].id == "feat_list")


def results(monkeypatch, catalog):
    calc = Mock()
    calc.return_value.as_flat_dict.return_value = {
        col: i for i, col in enumerate(catalog.column_names)
    }
    monkeypatch.setattr(catalog, "values_for_text", calc)
    return calc


@pytest.mark.parametrize("script,catalog,n", [
    ("run50.py", tm.sentence_metrics, 50), ("porsimples.py", tm.all_metrics, 189),
])
def test_columns_exist_in_the_selected_catalog(script, catalog, n):
    names = columns(script)
    assert len(names) == len(set(names)) == n
    assert set(names) <= set(catalog.column_names)


@pytest.mark.parametrize("sep", [" ", "\n", "\r\n", "\r", "{{enter}}"])
def test_separators_preserve_words_and_paragraphs(sep, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["run50.py", "Uma casa" + sep + "nova."])
    calc = Mock(side_effect=StopIteration)
    monkeypatch.setattr(tm.sentence_metrics, "values_for_text", calc)
    with pytest.raises(StopIteration):
        runpy.run_path(str(ROOT / "run50.py"))
    doc = calc.call_args[0][0]
    assert tm.rp.all_words(doc) == tm.rp.all_words(tm.Text("Uma casa nova."))
    assert len(doc.paragraphs) == (1 if sep == " " else 2)


@pytest.mark.parametrize("to_file", [False, True])
def test_run50_preserves_column_order(to_file, tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    calc = results(monkeypatch, tm.sentence_metrics)
    monkeypatch.setattr(sys, "argv", ["run50.py", "Vim.", str(to_file)])
    runpy.run_path(str(ROOT / "run50.py"))
    names = columns("run50.py")
    assert names[8:10] == ["dalechall_adapted", "content_word_max"]
    assert names[19:21] == ["content_word_min", "verbs_min"]
    vals = calc.return_value.as_flat_dict.return_value
    if to_file:
        data = json.loads(next((tmp_path / "results").glob("*.json")).read_text(encoding="utf8"))
        assert list(data["metrics"].items()) == [(k, vals[k]) for k in names]
    else:
        assert json.loads(capsys.readouterr().out.splitlines()[-1]) == [vals[k] for k in names]


def test_porsimples_retries_partial_file_and_skips_complete(tmp_path, monkeypatch):
    src, dst = tmp_path / "doc.txt", tmp_path / "doc.metrix"
    src.write_text("A lição.", encoding="cp1252")
    calc = results(monkeypatch, tm.all_metrics)
    vals = calc.return_value.as_flat_dict.return_value
    names = columns("porsimples.py")
    assert len(names) == 189
    monkeypatch.setattr(os, "walk", lambda _: [(str(tmp_path), [], [src.name, dst.name])])

    def batch():
        runpy.run_path(str(ROOT / "porsimples.py"))

    batch()
    expected = ["%s:\t%s" % (k, vals[k]) for k in names]
    assert dst.read_text(encoding="utf-8").splitlines() == expected
    assert calc.call_args[0][0].raw_content.strip() == "A lição."
    batch()
    assert calc.call_count == 1
    for sentinel in ("", "\n".join(expected[:10]), "\n".join(expected[:-1] + ["foo:\t0"]),
                     "\n".join(expected[:-1] + [names[-1] + ":\t"])):
        dst.write_text(sentinel, encoding="utf8")
        batch()
        assert dst.read_text(encoding="utf8").splitlines() == expected
    assert calc.call_count == 5


@pytest.mark.parametrize("broken", ["absent", "parser"])
def test_failed_analysis_does_not_create_a_completed_file(broken, tmp_path, monkeypatch):
    (tmp_path / "a.txt").write_text("Sim.")
    calc = results(monkeypatch, tm.all_metrics)
    if broken == "parser":
        calc.side_effect = RuntimeError("PALAVRAS offline")
    else:
        del calc.return_value.as_flat_dict.return_value["words"]
    monkeypatch.setattr(os, "walk", lambda _: [(str(tmp_path), [], ["a.txt"])])
    with pytest.raises((KeyError, RuntimeError), match="words|PALAVRAS"):
        runpy.run_path(str(ROOT / "porsimples.py"))
    assert [p.name for p in tmp_path.iterdir()] == ["a.txt"]
