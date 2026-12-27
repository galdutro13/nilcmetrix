"""Process failures are distinct from valid scores and from empty input."""
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from text_metrics import DefaultResourcePool, Text
from text_metrics.tools.parse.lxparser import LxParser
from text_metrics.tools.tag.universal import OpenNLPUniversalTagger
from text_metrics.tools.tag.opennlp import OpenNLPTagger
from text_metrics.tools.dependency.maltparser import MaltParser


def child(stdout="", stderr="", code=0):
    script = ("import sys\nsys.stdout.write(%r)\nsys.stderr.write(%r)\nsys.exit(%d)"
              % (stdout, stderr, code))
    return [sys.executable, "-c", script]


def test_lx_preserves_tokenization_flag_and_class():
    command = LxParser()._cmd("controle.txt")
    index = command.index("-escaper")
    assert command[index + 1:index + 3] == [
        "edu.stanford.nlp.process.PTBEscapingProcessor", "-tokenized"]
    assert command[command.index("-sentences") + 1] == "newline"


@pytest.mark.parametrize("output,exit_status", [
    ("", 1), ("(ROOT (S (N item)))\n", 3),
    ("", 0), ("(ROOT (N forma))\n(ROOT (N outra))\n", 0),
    ("(ROOT (S", 0), ("(ROOT )", 0),
])
def test_lx_rejects_missing_incomplete_or_invalid_trees(monkeypatch, tmp_path, output, exit_status):
    parser = LxParser()
    monkeypatch.setattr("tempfile.tempdir", str(tmp_path))
    monkeypatch.setattr(parser, "_cmd", lambda _: child(output, "model unavailable", exit_status))
    with pytest.raises(RuntimeError, match="LXParser"):
        parser.parse_sents(["item"])
    assert not list(tmp_path.iterdir())


def test_lx_diagnostics_are_not_trees(monkeypatch):
    parser = LxParser()
    monkeypatch.setattr(parser, "_cmd", lambda _: child("(ROOT (N item))\n", "(warning)\n"))
    trees = parser.parse_sents(iter(["item"]))
    assert [tree.leaves() for tree in trees] == [["item"]]


@pytest.mark.parametrize("output,exit_status", [
    ("", 1), ("item_NOUN\n", 2), ("", 0), ("item_NOUN\nitem_NOUN\n", 0),
    ("item\n", 0), ("item_\n", 0), ("outro_VERB\n", 0), ("item_NOUN x_NOUN\n", 0),
])
def test_open_nlp_rejects_inconsistent_analyses(monkeypatch, output, exit_status):
    command = child(output, "ignored\n", exit_status)
    monkeypatch.setattr(OpenNLPTagger, "_cmd", property(lambda _: command))
    with pytest.raises(RuntimeError, match="OpenNLP"):
        OpenNLPUniversalTagger().tag_sents([["item"]])


def test_open_nlp_keeps_tokens_and_sentence_positions(monkeypatch):
    command = child("de_fato_ADV ._.\nitem_NOUN\n", "diagnostic\n")
    monkeypatch.setattr(OpenNLPTagger, "_cmd", property(lambda _: command))
    tagged = OpenNLPUniversalTagger().tag_sents([["de_fato", "."], [], ["item"]])
    assert tagged == [[("de_fato", "ADV"), (".", ".")], [], [("item", "NOUN")]]


def test_failure_is_not_stored_as_an_empty_resource(monkeypatch):
    p = DefaultResourcePool()
    parser = LxParser()
    p.register("parser", lambda: parser)
    p.register("tokens", lambda _: [["item"]])
    t = Text("item")
    monkeypatch.setattr(parser, "_cmd", lambda _: child("", "error", 1))
    with pytest.raises(RuntimeError, match="LXParser"):
        p.parse_trees(t)
    monkeypatch.setattr(parser, "_cmd", lambda _: child("(ROOT (N item))\n"))
    assert p.parse_trees(t)[0].leaves() == ["item"]


@pytest.mark.parametrize("cmd", ["lx", "open"])
def test_empty_input_needs_no_model(monkeypatch, cmd):
    if cmd == "lx":
        parser = LxParser()
        monkeypatch.setattr(parser, "_cmd", lambda _: pytest.fail("started process"))
        assert parser.parse_sents([]) == []
    else:
        monkeypatch.setattr(OpenNLPTagger, "_cmd", property(lambda _: pytest.fail("started process")))
        assert OpenNLPUniversalTagger().tag_sents([]) == []


def test_malt_batches_open_nlp_and_checks_graph_count(monkeypatch):
    tagger = OpenNLPUniversalTagger()
    sentences = [["A"], ["B"]]
    tags = [[("A", "DET")], [("B", "NOUN")]]
    tagger.tag_sents = Mock(return_value=tags)
    graph = SimpleNamespace(nodes={0: {}, 1: {}})
    engine = Mock()
    engine.parse_sents.return_value = [[graph]]
    engine.parse_tagged_sents.return_value = [[graph]]
    monkeypatch.setattr("text_metrics.tools.dependency.maltparser.NltkMaltParser", lambda **kw: engine)
    parser = MaltParser(tagger)
    with pytest.raises(RuntimeError, match="MaltParser"):
        parser.parse_sents(sentences)
    tagger.tag_sents.assert_called_once_with(sentences)
    engine.parse_tagged_sents.assert_called_once_with(tags)


@pytest.mark.parametrize("terminal", ["\\", "fim\\", "e\\/ou", "-LRB-", "-RRB-"])
def test_lx_reads_literal_backslashes_at_the_end_of_a_ptb_terminal(monkeypatch, terminal):
    parser = LxParser()
    output = "(ROOT (S (P %s) (N fim)))\n" % terminal
    monkeypatch.setattr(parser, "_cmd", lambda _: child(output))
    assert parser.parse_sents([terminal + " fim"])[0].leaves() == [terminal, "fim"]


def test_lx_does_not_hide_truncation_after_a_literal_backslash(monkeypatch):
    parser = LxParser()
    monkeypatch.setattr(parser, "_cmd", lambda _: child("(ROOT (S (P \\) (N fim))\n"))
    with pytest.raises(RuntimeError, match="malformed tree"):
        parser.parse_sents(["\\ fim"])
