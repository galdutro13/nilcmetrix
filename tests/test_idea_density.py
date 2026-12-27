"""Controlled graphs and a real Portuguese IDD3 engine, independent of Malt."""
from copy import deepcopy
from types import SimpleNamespace

from nltk.parse import DependencyGraph
import pytest

import text_metrics as tm
from text_metrics.metrics.sem import IdeaDensity
from text_metrics.metrics.disfluencies import TotalIdeaDensity


def graph(*rows):
    data = "\n".join("%d\t%s\t_\t%s\t%s\t_\t%d\t%s\t_\t_" %
                     (i, w, pos, pos, head, rel)
                     for i, (w, pos, head, rel) in enumerate(rows, 1))
    return DependencyGraph(data, top_relation_label="ROOT")


def controls():
    # One predication. Then a predication and two modifications.
    a = graph(("Ele", "PRON", 2, "nsubj"), ("dormiu", "VERB", 0, "ROOT"),
              (".", ".", 2, "p"))
    b = graph(("As", "DET", 3, "det"), ("duas", "NUM", 3, "num"),
              ("meninas", "NOUN", 4, "nsubj"), ("comeram", "VERB", 0, "ROOT"),
              ("a", "DET", 6, "det"), ("maçã", "NOUN", 4, "dobj"),
              ("ontem", "ADV", 4, "advmod"), (".", ".", 4, "p"))
    # A mapping's iteration order is not a dependency address.
    b.nodes = dict(reversed(list(b.nodes.items())))
    return [a, b]


def resources(graphs):
    p = tm.DefaultResourcePool()
    p.register("dep_trees", lambda t: graphs)
    words = [[(node["word"], node["tag"]) for i, node in sorted(g.nodes.items())
              if i and node["rel"] != "p"] for g in graphs]
    p.register("tagged_words_in_sents", lambda t: words)
    return p


def test_engine_extracts_each_sentence_without_mutating_graph():
    a, b = graphs = controls()
    original = deepcopy([g.nodes for g in graphs])
    p = resources(graphs)
    engine = p.idd3_engine()
    doc = tm.Text("Ele dormiu. As duas meninas comeram a maçã ontem.")
    assert IdeaDensity().value_for_text(doc, p) == pytest.approx((1 / 2 + 3 / 7) / 2)
    assert [prop.kind for prop in engine.props] == ["M", "M", "P"]
    assert [g.nodes for g in graphs] == original
    assert IdeaDensity().value_for_text(doc, resources([b, a])) == pytest.approx((1 / 2 + 3 / 7) / 2)


@pytest.mark.parametrize("metric", [IdeaDensity, TotalIdeaDensity])
def test_engine_failure_cannot_return_zero_or_the_previous_sentence(metric):
    p = resources(controls())

    def failed(_):
        raise RuntimeError("analysis failed")

    p.register("idd3_engine", lambda: SimpleNamespace(analyze=failed, props=["old"]))
    with pytest.raises(RuntimeError, match="analysis failed"):
        metric().value_for_text(tm.Text("Ele dormiu."), p)


def test_graph_without_root_is_rejected():
    first, _ = controls()
    del first.nodes[0]
    with pytest.raises(ValueError, match="root|address"):
        IdeaDensity().value_for_text(tm.Text("Ele dormiu."), resources([first]))


def test_idea_density_cannot_mix_sentence_lists():
    p = resources(controls())
    p.register("tagged_words_in_sents", lambda _: [[("Ele", "PRON")]])
    with pytest.raises(ValueError, match="senten"):
        IdeaDensity().value_for_text(tm.Text("Ele dormiu."), p)


@pytest.mark.parametrize("metric", [IdeaDensity, TotalIdeaDensity])
def test_empty_text(metric):
    assert metric().value_for_text(tm.Text(""), resources([])) == 0


def test_total_id_uses_ten_revised_words():
    p = resources(controls())
    raw = "Ele ele ele dormiu. As duas meninas comeram a maçã ontem."
    revised = "Ele dormiu. As duas meninas comeram a maçã ontem."
    text = tm.Text(raw, revised_content=revised)
    assert len(p.raw_words(text)) == 11
    assert TotalIdeaDensity().value_for_text(text, p) == pytest.approx(40 / 9)
    assert TotalIdeaDensity().value_for_text(tm.Text(revised), p) == pytest.approx(40 / 9)
