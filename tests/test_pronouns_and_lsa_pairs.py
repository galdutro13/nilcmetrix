"""Local evidence for pronouns and the sentence population of LSA."""
from types import SimpleNamespace

import numpy as np
import pytest

from text_metrics import DefaultResourcePool, Text
from text_metrics.metrics.guten import (
    ObliquePronounsRatio,
    AdjacentDemonstrativePronounAnaphoricReferences,
)
from text_metrics.metrics.lsa import LsaSentenceAllMean, LsaSentenceAllStd


def pool(*sentences):
    p = DefaultResourcePool()
    p.register("tagged_sentences", lambda _: sentences)
    forms = {"viu", "chamou", "vê"}
    p.register("db_helper", lambda: SimpleNamespace(
        get_delaf_word=lambda w, pos: (w, pos) if pos == "V" and w in forms else None,
        get_delaf_noun=lambda w: SimpleNamespace(morf=w)))
    return p


@pytest.mark.parametrize("sent,expected", [
    ([("Ela", "PROPESS"), ("viu-o", "V")], 1/2),
    ([("Ela", "PROPESS"), ("viu-o", "N"), ("e", "KC"), ("chamou-o", "V")], 2/3),
    ([("Viu-a", "V")], 1),
    ([("ME", "PROPESS"), ("viu", "V")], 1),
    ([("Ela", "PROPESS"), ("se", "PROPESS"), ("viu", "V")], 1/2),
    ([("Eu", "PROPESS"), ("a", "ART"), ("vi", "V")], 0),
    ([("falou", "V"), ("com", "PREP"), ("ela", "PROPESS")], 1),
    ([("Eles", "PROPESS"), ("tipo-a", "N"), ("aqui", "ADV")], 0),
    ([("se", "KS"), ("ela", "PROPESS"), ("vier", "V")], 0),
    ([("Eu", "PROPESS"), ("vê-lo", "N"), ("hoje", "ADV")], 1/2),
    ([("levanta-se", "V"), ("e", "KC"), ("cala-se", "V")], 1),
    ([("amanhã", "ADV")], 0),
])
def test_oblique_counts_only_local_evidence(sent, expected):
    assert ObliquePronounsRatio().value_for_text(Text("controle"), pool(sent)) == expected


def test_context_does_not_cross_a_sentence_boundary():
    p = pool([("com", "PREP")], [("ela", "PROPESS")])
    assert ObliquePronounsRatio().value_for_text(Text("controle"), p) == 0


@pytest.mark.parametrize("form,expected", [
    ("tal", 2), ("tais", 3), ("naquilo", 1), ("aquilo", 1),
])
def test_demonstratives_agree_in_number(form, expected):
    p = pool([(w, "N") for w in ("ms", "fs", "fp", "fp", "mp")], [(form, "PROADJ")])
    assert AdjacentDemonstrativePronounAnaphoricReferences().value_for_text(Text("x"), p) == expected


@pytest.mark.parametrize("phrase,gender_number", [
    ("O mesmo", "ms"), ("a MESMA", "fs"), ("os mesmos", "mp"), ("as mesmas", "fp"),
    ("O próprio", "ms"), ("a própria", "fs"), ("os próprios", "mp"), ("as próprias", "fp"),
])
def test_literal_compounds_are_one_referent_each(phrase, gender_number):
    article, form = phrase.split()
    m = AdjacentDemonstrativePronounAnaphoricReferences()
    prev = [(gender_number, "N")]
    ref = [(article, "ART"), (form, "PROADJ")]
    assert m.value_for_text(Text("x"), pool(prev, ref + [("rua", "N")])) == 1
    assert m.value_for_text(Text("x"), pool(prev, [ref[0], (",", "PU"), ref[1]])) == 0
    assert m.value_for_text(Text("x"), pool(prev + [ref[0]], [ref[1]])) == 0
    other = "este" if gender_number != "ms" else "esta"
    assert m.value_for_text(Text("x"), pool(prev, ref + [(other, "PROSUB")])) == 1/2


def test_lsa_std_includes_cross_paragraph_pairs():
    p = DefaultResourcePool()
    p.register("tokens", lambda _: [["Azul"], ["AZUL"], ["verde"]])
    p.register("paragraphs", lambda _: ["Azul", "AZUL", "verde"])
    p.register("lsa_space", lambda: SimpleNamespace(
        get_vector=lambda words: np.eye(2)[int(words[0].lower() == "verde")],
        compute_similarity=np.dot))
    t = Text("Azul\nAZUL\nverde")
    mean, std = LsaSentenceAllMean(), LsaSentenceAllStd()
    assert mean.value_for_text(t, p) == round(1/3, 5)
    # Cosines are 1, 0, 0. Variance is E[X²] - E[X]² = 2/9.
    assert std.value_for_text(t, p) == round(2 ** .5 / 3, 5)
    assert list(mean.get_pairs(t, p)) == list(std.get_pairs(t, p))
    for seq in [[], [["azul"]], [["azul"], ["verde"]]]:
        p.register("tokens", lambda _: seq)
        assert std.value_for_text(t, p) == 0


def test_manual_ratios_and_diagnostics_use_the_same_oblique_occurrences():
    from text_metrics.metrics import manual, manual_print
    p = pool([("Ela", "PROPESS"), ("viu-o", "V")], [("ME", "PROPESS"), ("ajudou", "V")])
    t = Text("controle")
    assert manual.ObliquePronounsRatio().value_for_text(t, p) == 2/3
    assert manual_print.ObliquePronounsRatio().value_for_text(t, p) == ["viu-o", "ME"]
    assert [s.strip() for s in manual_print.ObliquePronounsCount().value_for_text(t, p)] == [
        "Ela viu-o", "ME ajudou"]
    p = pool([("viu-o", "V")] * 13)
    assert len(manual_print.ObliquePronounsRatio().value_for_text(t, p)) == 12
    assert len(manual_print.ObliquePronounsCount().value_for_text(t, p)) == 13


@pytest.mark.parametrize("phrase", ["tal", "a mesma"])
def test_manual_demonstrative_parity(phrase):
    from text_metrics.metrics import manual
    p = pool([("fs", "N")], [(w, "PROADJ") for w in phrase.split()])
    assert manual.AdjacentDemonstrativePronounAnaphoricReferences().value_for_text(Text("x"), p) == 1
