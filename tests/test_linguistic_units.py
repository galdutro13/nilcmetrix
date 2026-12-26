"""Word-based numerators, agreement, operator boundaries and sign identity."""
from types import SimpleNamespace

import pytest

from text_metrics import Text, DefaultResourcePool
from text_metrics.metrics.aic import FirstPersonPronouns, SecondPersonPronouns, ThirdPersonPronouns
from text_metrics.metrics.anaphoras import AdjacentAnaphoricReferences
from text_metrics.metrics.guten import PunctuationDiversity, PunctuationRatio
from text_metrics.metrics.logic_ops import LogicOperatorsRatio
from text_metrics.utils import matches, count_occurrences


def context(*sentences):
    p = DefaultResourcePool()
    p.register("tagged_sentences", lambda _: sentences)
    return p


def test_speech_person_includes_plural_addressee():
    words = "Eu você VOCÊS eles".split()
    p = context([(w, "PROPESS") for w in words])
    persons = [FirstPersonPronouns(), SecondPersonPronouns(), ThirdPersonPronouns()]
    values = [m.value_for_text(Text("pessoas"), p) for m in persons]
    assert values == [.25, .5, .25]
    assert sum(values) == 1


@pytest.mark.parametrize("word,tag,yes", [("nenhum", "PROADJ", True),
                                          ("nenhuma", "PROADJ", True),
                                          ("nenhum", "PROSUB", True),
                                          ("nenhum", "N", False)])
def test_logic_operators_use_macmorpho_tags(word, tag, yes):
    p = context([(word, tag), ("aluno", "N"), ("veio", "V")])
    assert LogicOperatorsRatio().value_for_text(Text("operadores"), p) == int(yes) / 3


@pytest.mark.parametrize("ignore_pos", [False, True])
def test_phrases_must_be_complete(ignore_pos):
    op = [("desde", "KS"), ("que", "KS")]
    assert not matches([], op, ignore_pos)
    assert not matches(op[:1], op, ignore_pos)
    assert not matches(op + op[:1], op, ignore_pos)
    assert count_occurrences(op + op[:1], op, ignore_pos) == 1
    assert LogicOperatorsRatio().value_for_text(Text("desde"), context(op[:1]), ignore_pos) == 0


@pytest.mark.parametrize("sample", ["- Oi - disse.", "- Oi  - disse.", "- Oi\n- disse.", "— Oi — disse."])
def test_dash_identity_excludes_layout_whitespace(sample):
    assert PunctuationDiversity().value_for_text(Text(sample)) == pytest.approx(2 / 3)


@pytest.mark.parametrize("sample", ["1.000", "1.000,50", "1,23", "1.234.567,89"])
def test_numeric_separators_do_not_turn_into_signs(sample):
    t = Text("Custou " + sample + " reais.")
    assert PunctuationRatio().value_for_text(t) == 1 / 4
    assert PunctuationDiversity().value_for_text(t) == 1
    assert PunctuationRatio().value_for_text(Text(sample)) == 0


def test_punctuation_next_to_a_number_still_counts():
    t = Text("Em 2020, acabou.")
    assert PunctuationRatio().value_for_text(t) == 2 / 5


@pytest.mark.parametrize("morf,ref,expected", [
    ("ms", "ele", 1), ("Dms", "ele", 1), ("Ams", "ele", 1),
    ("Dms", "ela", 0), ("Dms", "eles", 0), ("Dfp", "elas", 1),
    ("Afs", "lhe", 1), ("Dmp", "lhes", 1), ("Dmp", "lhe", 0),
    ("Xms", "ele", 0),
])
def test_agreement_uses_gender_and_number_without_degree(morf, ref, expected):
    p = context([("teste", "N")], [(ref, "PROPESS")])
    p.register("db_helper", lambda: SimpleNamespace(
        get_delaf_noun=lambda word: SimpleNamespace(morf=morf)))
    assert AdjacentAnaphoricReferences().value_for_text(Text("controle"), p) == expected
