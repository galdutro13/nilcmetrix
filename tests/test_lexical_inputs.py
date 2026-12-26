"""Invariance to spelling variants and lexical inventory layout (#16, #17, #21, #44, #61)."""
from itertools import permutations
import math
from types import SimpleNamespace

import pytest

from text_metrics import DefaultResourcePool, Text, config
from text_metrics.metrics.guten import AbstractNouns, EasyConjunctions, HardConjunctions
from text_metrics.metrics.hypernyms import HypernymsVerbs
from text_metrics.tools.conjuncoes_fund import conjuncoes_fund1, conjuncoes_fund2
from text_metrics.tools.freq_corpora import brwac_frequencies, brwac_size


def tagged(sentences):
    p = DefaultResourcePool()
    p.register("tagged_sentences", lambda _: sentences)
    return p


def test_uppercase_verb_retains_zero_and_excludes_nonverbs():
    def lookup(form):
        roots = {"procuro": "procurar", "dormir": "dormir", "chegou": "chegar"}
        return SimpleNamespace(lemma=roots[form]) if form in roots else None

    def levels(root):
        if root == "chegar":
            return None
        return SimpleNamespace(hyper_levels={"procurar": 0, "dormir": 2}[root])

    db = SimpleNamespace(get_delaf_verb=lookup, get_hypernyms=levels)
    for form in ["PROCURO", "Procuro", "procuro"]:
        p = tagged([[(form, "V"), ("dormir", "V"), ("chegou", "V"), ("dormir", "N")]])
        p.register("db_helper", lambda: db)
        assert HypernymsVerbs().value_for_text(Text("controle"), p) == (0 + 2) / 2


@pytest.mark.parametrize("noun", ["CRIAÇÃO", "PENSAMENTO", "ALEGRIA", "alegria"])
def test_suffix_lowercase_only_after_noun_selection(noun):
    p = tagged([[(noun, "N"), (noun, "V")]])
    assert AbstractNouns().value_for_text(Text("controle"), p) == .5


@pytest.mark.parametrize("level,reader", [(1, conjuncoes_fund1), (2, conjuncoes_fund2)])
def test_conjunctions_are_a_stable_inventory(tmp_path, monkeypatch, level, reader):
    path = tmp_path / "list.txt"
    path.write_text("como\nsem que\ncomo\n\nsem que\n", encoding="utf-8-sig")
    monkeypatch.setitem(config, "CONJUNCOES_FUND%d" % level, str(path))
    assert reader() == ["como", "sem que"]


@pytest.mark.parametrize("level,metric", [(1, EasyConjunctions), (2, HardConjunctions)])
@pytest.mark.parametrize("sentences,count", [
    ([["mas", "mas"]], 2),
    ([["antes"], ["que", "sim"]], 0),
    ([["MaS", "antes", "que", "antes", "que"]], 3),
    ([["demais", "mascarar"]], 0),
    ([], 0),
])
def test_count_distinct_starts_within_sentences(tmp_path, monkeypatch, level, metric, sentences, count):
    path = tmp_path / "list.txt"
    path.write_text("mas\nantes que\n", encoding="utf8")
    monkeypatch.setitem(config, "CONJUNCOES_FUND%d" % level, str(path))
    p = tagged([[(word, "N") for word in sentence] for sentence in sentences])
    n = sum(map(len, sentences))
    assert metric().value_for_text(Text("controle"), p) == (count / n if n else 0)


def test_brwac_add_count_before_log_and_keep_classes_separate(tmp_path, monkeypatch):
    path = tmp_path / "data.tsv"
    monkeypatch.setitem(config, "FREQUENCIES_BRWAC", str(path))
    rows = ["Ação\t2\tN", "AÇÃO\t5\tN", "ação\t7\tN", "ação\t10\tNPROP"]
    expected = {key: round(math.log10(n * 1e9 / brwac_size), 3)
                for key, n in [("ação_n", 14), ("ação_nprop", 10)]}
    for order in permutations(rows):
        path.write_text("\n".join(order), encoding="utf8")
        assert brwac_frequencies() == expected


@pytest.mark.parametrize("level", [1, 2])
def test_manual_counts_words_in_matched_phrases_without_crossing_sentences(tmp_path, monkeypatch, level):
    from text_metrics.metrics import manual

    metric = manual.EasyConjunctions() if level == 1 else manual.HardConjunctions()
    path = tmp_path / "list.txt"
    path.write_text("mas\nantes que\n", encoding="utf8")
    monkeypatch.setitem(config, "CONJUNCOES_FUND%d" % level, str(path))
    p = tagged([[("mas", "KC"), ("mas", "KC"), ("antes", "ADV")],
                [("que", "KS"), ("antes", "ADV"), ("que", "KS")]])
    assert metric.value_for_text(Text("controle"), p) == 4 / 6
