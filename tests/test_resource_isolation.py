"""Resource isolation across callers and after replacement (#72–74)."""
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from text_metrics import DefaultResourcePool, ResourcePool, Text
from text_metrics.metrics.basic_counts import NounRatio, WordsPerSentence
from text_metrics.metrics.connectives import ConnectivesRatio, get_add_pos_conn
from text_metrics.metrics.guten import ContentDensity


def make_db(lemma, connective):
    return SimpleNamespace(
        get_delaf_word=Mock(return_value=SimpleNamespace(lemma=lemma)),
        get_all_connectives=Mock(return_value=[
            SimpleNamespace(connective=connective, additive_pos=True)]))


def make_pool(db):
    p = DefaultResourcePool()
    p.register("db_helper", lambda: db, pinned=True)
    p.register("tagged_sentences", lambda _: [[("e", "KC")]])
    return p


def test_interleaved_pools_do_not_share_connective_inventory():
    sources = [make_db("um", "e"), make_db("dois", "mas")]
    a, b = map(make_pool, sources)
    t = Text("e")
    ratio = ConnectivesRatio()
    assert [ratio.value_for_text(t, p) for p in [a, b, a]] == [1, 0, 1]
    assert get_add_pos_conn(b) == [[("mas", "NO_POS")]]
    for source in sources:
        source.get_all_connectives.assert_called_once()
    a.register("db_helper", lambda: sources[1], pinned=True)
    assert ratio.value_for_text(t, a) == 0


def test_local_database_supplies_lemmas_and_replacing_it_resets_stemmer():
    a, b = make_db("um", "e"), make_db("dois", "mas")
    p = make_pool(a)
    assert p.stemmer().get_lemma("A", "ADJ") == "um"
    assert p.stemmer().get_lemma("a", "ADJ") == "um"
    a.get_delaf_word.assert_called_once_with("a", "A")
    p.register("db_helper", lambda: b, pinned=True)
    assert p.stemmer().get_lemma("a", "ADJ") == "dois"


def test_local_tagging_parsing_and_tagset_reach_descendants(monkeypatch):
    p = DefaultResourcePool()
    tagset = SimpleNamespace(is_noun=lambda tok: tok[1] == "TAG",
                             is_punctuation=lambda tok: False,
                             is_content_word=lambda tok: tok[1] == "TAG",
                             is_function_word=lambda tok: tok[1] != "TAG")
    tagger = SimpleNamespace(tag_sents=lambda _: [[("A", "TAG"), ("b", "X")]],
                             tagset=tagset)
    p.register("pos_tagger", lambda: tagger, pinned=True)
    p.register("parser", lambda: SimpleNamespace(parse_sents=lambda ss: ["local"]))
    monkeypatch.setattr("text_metrics.resource_pool.parser",
                        SimpleNamespace(parse_sents=lambda ss: ["global"]), raising=False)
    t = Text("A b")
    assert p.parse_trees(t) == ["local"]
    assert p.tagged_sentences(t) == [[("A", "TAG"), ("b", "X")]]
    assert p.content_words(t) == [["A"]]
    assert p.content_words_with_tags(t) == [["A_TAG"]]
    assert NounRatio().value_for_text(t, p) == .5
    assert ContentDensity().value_for_text(t, p) == 1


def test_dependency_parser_uses_local_universal_tagger():
    p = DefaultResourcePool()
    tagger = object()
    p.register("univ_pos_tagger", lambda: tagger)
    assert p.dep_parser().tagger is tagger


def test_submetrics_also_use_the_selected_pool():
    p = ResourcePool()
    p.register("tagged_words", lambda _: [(w, "N") for w in "abcde"])
    p.register("sentences", lambda _: [1, 2])
    assert WordsPerSentence().value_for_text(Text("Olá"), p) == 5 / 2


@pytest.mark.parametrize("pinned", [True, False])
def test_replace_only_invalidates_dependents_and_changes_pin_status(pinned):
    p = ResourcePool(cache_limit=2)
    fixed = Mock(return_value=object())
    p.register("fixed", fixed, pinned=True)
    token = p.fixed()
    p.register("letter", lambda: "a", pinned=pinned)
    p.register("group", lambda: p.letter() * 2, pinned=True)
    p.register("result", lambda: p.group().upper())
    assert p.result() == "AA"
    p.register("letter", lambda: "b", pinned=not pinned)
    assert p.result() == "BB"
    assert p.letter() == "b"
    assert ("letter" in p._pinned) == (not pinned)
    assert p.fixed() is token
    fixed.assert_called_once()


def test_replacement_after_failed_hook_and_zero_cache():
    p = ResourcePool(cache_limit=0)
    p.register("child", lambda: 1 / 0, pinned=True)
    p.register("parent", lambda: p.child() + 1)
    with pytest.raises(ZeroDivisionError):
        p.parent()
    p.register("child", lambda: 2)
    assert p.parent() == 3
    assert not p._unpinned_cache
