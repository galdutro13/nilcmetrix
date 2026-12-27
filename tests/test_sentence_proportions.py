"""Sentence proportions use words in each category and in each denominator."""
from text_metrics import DefaultResourcePool, Text
from text_metrics.metrics.guten import ContentWordsMin, ContentWordsMax, ContentWordsStandardDeviation


def context(*sentences):
    p = DefaultResourcePool()
    p.register("tagged_sentences", lambda _: sentences)
    return p


def test_content_ratio_excludes_punctuation_from_words():
    p = context([("Saiu", "V"), (".", "PU")],
                [("O", "ART"), ("pai", "N"), ("?", "PU"), ("!", "PU")])
    t = Text("Saiu. O pai?!")
    assert p.sentence_lengths(t) == [1, 2]
    ms = [ContentWordsMin(), ContentWordsMax(), ContentWordsStandardDeviation()]
    assert [m.value_for_text(t, p) for m in ms] == [.5, 1, .25]


def test_punctuation_only_sentence_cannot_zero_an_entire_distribution():
    import text_metrics as tm
    metrics = {m.column_name: m for cat in tm.no_palavras_metrics.categories for m in cat.metrics}
    p = context([("Ela", "PROPESS"), ("veio", "V"), (".", "PU")],
                [("!", "PU")],
                [("Pai", "N"), ("feliz", "ADJ"), ("hoje", "ADV"), ("...", "PU")])
    t = Text("controle")
    for cls, a, b in [("pronouns", .5, 0), ("verbs", .5, 0),
                      ("nouns", 0, 1/3), ("adjectives", 0, 1/3), ("adverbs", 0, 1/3),
                      ("content_word", .5, 1)]:
        for name, expected in [("max", max(a, b)), ("min", min(a, b)),
                               ("standard_deviation", abs(a - b) / 2)]:
            m = metrics[cls + "_" + name]
            assert abs(m.value_for_text(t, p) - expected) < 1e-12


def test_empty_statistics_are_zero_even_on_direct_calls():
    import text_metrics as tm
    metrics = {m.column_name: m for cat in tm.no_palavras_metrics.categories for m in cat.metrics}
    for sents in [[], [[("?", "PU")]]]:
        p = context(*sents)
        for cls in ("pronouns", "verbs", "adjectives", "adverbs", "nouns", "content_word"):
            for name in ("min", "max", "standard_deviation"):
                assert metrics[cls + "_" + name].value_for_text(Text("?"), p) == 0
