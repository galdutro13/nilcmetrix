"""Temporary corpora only. No installed embeddings or data are rewritten."""
import importlib
import io
from pathlib import Path
import runpy
import subprocess
import sys
from unittest.mock import patch

from gensim.corpora import Dictionary, MmCorpus
from gensim.models import LsiModel
import pytest

import text_metrics as tm
from text_metrics.utils import CorpusIterator


@pytest.fixture(autouse=True)
def isolate_script_configuration(monkeypatch):
    monkeypatch.setattr(tm.config, "from_object", lambda *args: None)


def script(name):
    return importlib.import_module("text_metrics.scripts." + name)


def test_plnbr_cli_processes_year_directories(tmp_path):
    src = tmp_path / "input"
    target = tmp_path / "output"
    direct = tmp_path / "control"
    for year in ("A1994", "A1995"):
        (src / year).mkdir(parents=True)
        (direct / year).mkdir(parents=True)
        f = src / year / "a.txt"
        f.write_text("Título\n{meta}\nO gato correu.", encoding="utf-16le")
        script("process_plnbr").process_file((str(f), 0, 1, str(direct)))
        assert (direct / year / f.name).read_text(encoding="utf8") == "título\ngato correu"
    # Exercise multiprocessing and a target tree which does not yet exist.
    subprocess.run([sys.executable, "-m", "text_metrics.scripts.process_plnbr",
                    str(src), str(target), "2"], check=True, timeout=120)
    for f in src.rglob("*.txt"):
        key = f.relative_to(src)
        assert (target / key).read_bytes() == (direct / key).read_bytes()


@pytest.mark.parametrize("name", ["tokenize_fapesp", "tokenize_lacio"])
@pytest.mark.parametrize("reverse", [False, True])
def test_no_fusion_at_document_boundaries(tmp_path, name, reverse):
    directory = tmp_path / "input"
    folder = directory / "exatas" if "lacio" in name else directory
    folder.mkdir(parents=True)
    documents = ["Ana corre. Agora pula.", "cabeçalho", "Bia dorme."]
    for i, body in enumerate(documents[::-1] if reverse else documents):
        (folder / str(i)).write_text(body, encoding="latin1" if "lacio" in name else "utf8")
    out = tmp_path / "corpus.txt"
    script(name).main(str(directory), str(out))
    rows = out.read_text(encoding="utf8").splitlines()
    assert sorted(rows) == ["agora pula .", "ana corre .", "bia dorme ."]
    assert rows.index("agora pula .") == rows.index("ana corre .") + 1


def test_no_empty_terms_after_stopwords_or_whitespace(tmp_path):
    src = tmp_path / "wiki-1.txt"
    out = tmp_path / "output"
    out.mkdir()
    src.write_text("Gatos dormem.\nEu e ele.\nChoveu.", encoding="utf8")
    script("process_wiki").process_file((src.name, 0, 1, str(tmp_path), str(out)))
    corpus = CorpusIterator([str(out)])
    assert list(corpus) == [["gatos", "dormem", "choveu"]]
    (out / src.name).write_text("gatos  dormem\n \nchoveu\t\tchuva\n", encoding="utf8")
    assert list(CorpusIterator([str(out)], chain=False)) == [
        [["gatos", "dormem"], [], ["choveu", "chuva"]]]
    dictionary = Dictionary(corpus)
    assert set(dictionary.token2id) == {"gatos", "dormem", "choveu", "chuva"}
    bow, = list(CorpusIterator([str(out)], bow=True, dictionary=dictionary))
    assert len(bow) == 4 and all(n == 1 for _, n in bow)
    (out / src.name).write_text("\n   \n", encoding="utf8")
    assert list(corpus) == [[]]


def test_all_consumes_only_its_own_stage_outputs(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["build_lsa_model.py", "all"])
    with patch("text_metrics.utils.CorpusIterator"), patch("gensim.corpora.Dictionary") as d, \
            patch("gensim.corpora.MmCorpus") as m, patch("gensim.models.TfidfModel"), \
            patch("gensim.models.lsimodel.LsiModel"):
        runpy.run_module("text_metrics.scripts.build_lsa_model", run_name="__main__")
    produced = [Path(c.args[0]) for c in
                d.return_value.save_as_text.call_args_list + m.serialize.call_args_list]
    consumed = [Path(c.args[0]) for c in d.load_from_text.call_args_list + m.call_args_list]
    assert len(produced) == 4
    assert consumed == [produced[1]] * 3 + produced[2:]


@pytest.mark.parametrize("stale", [True, False])
def test_temporary_lsa_build(tmp_path, stale):
    src = tmp_path / "source"
    dest = tmp_path / "corpora"
    src.mkdir()
    dest.mkdir()
    # Eleven terms occur ten times each. The shared and rare terms are filtered.
    for i in range(110):
        (src / str(i)).write_text("geral  termo%d\n\nunico%d" % (i % 11, i), encoding="utf8")
    previous = dest / "new"
    if stale:
        previous.mkdir()
        for name in ["wordids_filtered.txt.bz2", "bow.mm", "tfidf.mm"]:
            (previous / ("lsamodel_" + name)).write_bytes(b"stale")
    script("build_lsa_model").build_all([str(src)], str(dest))
    full = Dictionary.load_from_text(str(dest / "lsamodel_wordids.txt.bz2"))
    kept = Dictionary.load_from_text(str(dest / "lsamodel_wordids_filtered.txt.bz2"))
    assert len(full) == 122 and "" not in full.token2id
    assert set(kept.token2id) == {"termo%d" % i for i in range(11)}
    bow = MmCorpus(str(dest / "lsamodel_bow.mm"))
    tfidf = MmCorpus(str(dest / "lsamodel_tfidf.mm"))
    assert len(bow) == len(tfidf) == 110
    assert list(bow) == list(tfidf)
    assert all(len(row) == 1 and row[0][1] == 1 for row in bow)
    model = LsiModel.load(str(dest / "lsamodel_lsi.model"))
    assert model.num_topics == 400 and len(model.id2word) == 11
    if stale:
        assert all(f.read_bytes() == b"stale" for f in previous.iterdir())


@pytest.mark.parametrize("action", ["process", "tokenize"])
@pytest.mark.parametrize("corpus", ["plnbr", "fapesp", "lacio", "wiki"])
def test_tokenize_already_segmented_portuguese_only_once(tmp_path, monkeypatch, action, corpus):
    mod = script(action + "_" + corpus)
    folder = tmp_path / "orig"
    dest = tmp_path / "out"
    folder.mkdir()
    (dest / folder.name).mkdir(parents=True)
    f = folder / "wiki-1.txt"
    body = ("Título\n{meta}\n" if corpus == "plnbr" else "") + "Veja a pág. 26."
    f.write_text(body, encoding={"plnbr": "utf-16le", "lacio": "latin1"}.get(corpus, "utf8"))
    args = (f.name, 0, 1, str(folder)) if corpus in ("fapesp", "wiki") else (str(f), 0, 1)
    dest_arg = str(dest) if action == "process" else io.StringIO()
    received = {}
    tokenize = mod.word_tokenize

    def observe(sentence, **kwargs):
        received[sentence] = tokenize(sentence, **kwargs)
        return received[sentence]

    monkeypatch.setattr(mod, "word_tokenize", observe)
    mod.process_file((*args, dest_arg))
    assert received["Veja a pág. 26."] == ["Veja", "a", "pág.", "26", "."]
