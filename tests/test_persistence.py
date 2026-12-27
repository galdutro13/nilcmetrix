"""Results and precomputed analyses must not overwrite one another (#38, #66)."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import hashlib
import json
from pathlib import Path
import runpy
import sys
from unittest.mock import Mock

import pytest

import text_metrics as tm
from text_metrics import Text, DefaultResourcePool


class Clock(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2025, 3, 9, 8, 7, 6)


def test_all_six_commands_same_second_keep_an_existing_file(tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("datetime.datetime", Clock)
    results = tmp_path / "results"
    results.mkdir()
    prior = results / "nilcmetrix_result_20250309_080706.json"
    prior.write_text('{"text":"prévio"}', encoding="utf8")
    commands = [
        ("run_all.py", tm.nilc_metrics),
        ("run_min.py", tm.no_palavras_metrics),
        ("run50.py", tm.sentence_metrics),
        ("run156.py", tm.all_metrics),
        ("runport.py", tm.CMP_METRICS),
        ("runcmp.py", tm.CMP_METRICS),
    ]
    for command, catalog in commands:
        calc = Mock()
        calc.return_value.as_flat_dict.return_value = dict.fromkeys(catalog.column_names, 1)
        monkeypatch.setattr(catalog, "values_for_text", calc)
        monkeypatch.setattr(sys, "argv", [command, command, "true"])
        runpy.run_path(str(root / command))
    assert sorted(json.loads(p.read_text(encoding="utf8"))["text"]
                  for p in results.glob("*.json")) == sorted(["prévio"] + [c for c, _ in commands])


def test_concurrent_results_have_distinct_files(tmp_path, monkeypatch):
    from text_metrics.results import save_json
    monkeypatch.chdir(tmp_path)
    records = [json.dumps({"i": i}) for i in range(24)]
    with ThreadPoolExecutor(max_workers=8) as threads:
        paths = list(threads.map(lambda s: save_json(s, Clock.now()), records))
    assert len(set(paths)) == 24
    assert [Path(p).read_text(encoding="utf8") for p in paths] == records


def analysis_file(directory, content):
    return directory / (hashlib.sha256(content.encode("utf8")).hexdigest() + ".flat")


def test_flat_uses_exact_analyzer_input_even_with_identical_basenames(tmp_path, monkeypatch):
    cache = tmp_path / "cache"
    cache.mkdir()
    monkeypatch.setitem(tm.config, "FLAT_TREES", str(cache))
    remote = Mock(side_effect=AssertionError("Unexpected service call"))
    monkeypatch.setattr("text_metrics.resource_pool.palavras_flat", remote)
    (cache / "doc.txt").write_text("legacy")
    p = DefaultResourcePool()
    examples = [
        ("Vim.", "Vim [vir] <mv> V PS 1S IND VFIN @FS-STA"),
        ("Saí e voltei.", "Saí [sair] <mv> V PS 1S IND VFIN @FS-STA\n"
                          "e [e] KC @CO\nvoltei [voltar] <mv> V PS 1S IND VFIN @FS-STA"),
    ]
    for i, (body, annotations) in enumerate(examples, 1):
        src = tmp_path / str(i) / "doc.txt"
        src.parent.mkdir()
        src.write_text(body, encoding="utf8")
        t = Text(filepath=str(src))
        flat = "<s>\n" + annotations + "\n$.\n</s>\n"
        analysis_file(cache, body).write_text(flat, encoding="utf8")
        assert p.palavras_flat(t) == flat
        assert p.num_clauses(t) == i
        assert p.palavras_flat(Text(body)) == flat
    remote.assert_not_called()


def test_bare_v_in_cache_is_not_a_palavras_word(tmp_path, monkeypatch):
    monkeypatch.setitem(tm.config, "FLAT_TREES", str(tmp_path))
    analysis_file(tmp_path, "Vim.").write_text(" V  ", encoding="utf8")
    assert DefaultResourcePool().num_clauses(Text("Vim.")) == 0


def test_unverified_legacy_cache_cannot_be_silently_used_or_sent(tmp_path, monkeypatch):
    path = tmp_path / "doc.txt"
    path.write_text("mudou")
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / path.name).write_text("desatualizado")
    monkeypatch.setitem(tm.config, "FLAT_TREES", str(cache))
    remote = Mock(side_effect=AssertionError("Unexpected service call"))
    monkeypatch.setattr("text_metrics.resource_pool.palavras_flat", remote)
    with pytest.raises(ValueError, match="FLAT"):
        DefaultResourcePool().palavras_flat(Text(filepath=str(path)))
    remote.assert_not_called()
