"""Independent token counts for Manual's adjective and Biderman diagnostics."""
from types import SimpleNamespace

import pytest
import text_metrics as tm
from text_metrics.metrics import aic, basic_counts, manual, manual_print
from text_metrics.tools.tag.macmorpho import MacMorphoTagSet


def resources(tags):
    p = tm.ResourcePool()
    p.register("pos_tagger", lambda: SimpleNamespace(tagset=MacMorphoTagSet()))
    p.register("all_words", lambda _: [w for w, t in tags])
    p.register("tagged_words", lambda _: tags)
    p.register("simple_words", lambda: ["andar", "andar", "viver", "casa", "Natal", "preto"])
    lemmas = {("vivem", "V"): "viver", ("andou", "V"): "andar",
              ("casas", "N"): "casa", ("andando", "V"): "andar"}
    p.register("stemmer", lambda: SimpleNamespace(
        get_lemma=lambda w, pos: lemmas.get((w, pos), w)))
    return p


@pytest.mark.parametrize("tags,n", [
    ([("O", "ART"), ("gato", "N"), ("preto", "ADJ"), ("dorme", "V")], 1),
    ([("claro", "ADJ")] * 15 + [("dia", "N")], 15),
    ([("dia", "N")], 0), ([], 0),
])
def test_adjective_ratio_uses_all_occurrences(tags, n):
    p, text = resources(tags), tm.Text("controle")
    ratio = n / len(tags) if tags else 0
    assert manual.AdjectiveRatio().value_for_text(text, p) == ratio
    assert len(manual_print.AdjectiveRatio().value_for_text(text, p)) == min(n, 12)
    if tags:
        assert basic_counts.AdjectiveRatio().value_for_text(text, p) == ratio


@pytest.mark.parametrize("tags,words,verbs", [
    ([("viver", "V")] * 2, ["viver", "viver"], ["viver", "viver"]),
    ([("andar", "V")], ["andar"], ["andar"]),
    ([("andou", "V"), ("longe", "ADV"), ("vivem", "V"), ("casas", "N")],
     ["andou", "vivem", "casas"], ["andou", "vivem"]),
    ([("andando", "V")] * 14 + [("vir", "V")], ["andando"] * 14, ["andando"] * 14),
    ([("Natal", "NPROP"), ("natal", "N"), ("e", "KC")], ["Natal"], []),
    ([("o", "ART")], [], []),
])
def test_biderman_preserves_occurrences_in_order(tags, words, verbs):
    p, text = resources(tags), tm.Text("controle")
    tagset = p.pos_tagger().tagset
    nwords = sum(tagset.is_content_word(t) for t in tags)
    nverbs = sum(t[1] in {"V", "VAUX", "PCP"} for t in tags)
    for name, n, expected in [("SimpleWords", nwords, words), ("SimpleVerbs", nverbs, verbs)]:
        ratio = len(expected) / n if n else 0
        assert getattr(manual, name)().value_for_text(text, p) == ratio
        assert getattr(manual_print, name)().value_for_text(text, p) == expected[:12]
        if name == "SimpleWords":
            assert aic.SimpleWords().value_for_text(text, p) == ratio
