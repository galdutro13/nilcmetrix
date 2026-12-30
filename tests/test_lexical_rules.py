"""Deterministic lexical queries and the approved denominators and scales."""
from types import SimpleNamespace
import math

import pytest
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import Session

import text_metrics as tm
from text_metrics import database as db, DefaultResourcePool, Text
from text_metrics.metrics.aic import SimpleWords
from text_metrics.metrics.ambiguity import NounAmbiguity
from text_metrics.metrics.guten import DaleChall, ContentWordsAmbiguity
from text_metrics.metrics.liwc import PositiveWords, NegativeWords, count_regex_matches
from text_metrics.tools.liwc import _read_liwc_dictionary


@pytest.fixture(params=[False, True])
def data(request):
    engine = create_engine("sqlite://")

    @event.listens_for(engine, "connect")
    def configure(conn, _):
        conn.create_collation("C", lambda a, b: (a > b) - (a < b))

    db.Base.metadata.create_all(engine)
    with Session(engine) as session:
        rows = [
            db.DelafWord(word="jogo", lemma="jogo", pos="N"),
            db.DelafWord(word="jogo", lemma="jogar", pos="V"),
            db.DelafWord(word="canto", lemma="zeta", pos="N"),
            db.DelafWord(word="canto", lemma="alfa", pos="N"),
            db.DelafWord(word="canto", lemma="cantar", pos="V"),
            db.DelafWord(word="natal", lemma="natal", pos="A"),
            db.DelafWord(word="natal", lemma="natal", pos="N+Pr"),
            db.DelafWord(word="para", lemma="parir", pos="V"),
            db.DelafNoun(word="banco", lemma="banco", pos="N", morf="ms"),
            db.DelafNoun(word="banco", lemma="banca", pos="N", morf="fs"),
            db.DelafVerb(word="fui", lemma="ser", pos="V", tense="J", person="1"),
            db.DelafVerb(word="fui", lemma="ir", pos="V", tense="J", person="1"),
            db.Frequency(word="c", id=8, freq=900),
            db.Frequency(word="c", id=5, freq=12),
            db.Frequency(word="ex", id=7, freq=10),
            db.Frequency(word="ex", id=1, freq=500),
            db.Frequency(word="casa", id=3, freq=4),
        ]
        session.add_all(rows[::-1] if request.param else rows)
        session.commit()
        session.execute(text("PRAGMA reverse_unordered_selects=" + ("ON" if request.param else "OFF")))
        yield db.Helper(session)
    engine.dispose()


def controlled(tokens, data=None, vocabulary=()):
    p = DefaultResourcePool()
    p.register("tagged_sentences", lambda _: [tokens])
    p.register("sentences", lambda _: ["x"])
    p.register("simple_words", lambda: list(vocabulary))
    if data is not None:
        p.register("db_helper", lambda: data, pinned=True)
    return p


def test_batch_and_single_agree_by_lowest_id(data):
    assert data.get_frequencies_batch([]) == {}
    for keys in [["C", "ex", "casa", "c", "ausente"], ["casa", "ex", "c"]]:
        values = data.get_frequencies_batch(keys)
        assert {k: v.freq for k, v in values.items()} == {"c": 12, "ex": 500, "casa": 4}
        for k, item in values.items():
            assert item.id == data.get_frequency(k).id
    assert data.get_frequency("ausente") is None


def test_lexical_ties_and_context_do_not_depend_on_row_order(data):
    assert data.get_delaf_word("jogo").lemma == "jogar"
    assert data.get_delaf_word("canto", "N").lemma == "alfa"
    assert data.get_delaf_verb("fui").lemma == "ir"
    assert data.get_delaf_noun("banco").morf == "fs"
    p = controlled([("jogo", "N"), ("jogo", "V"), ("canto", "PCP")], data)
    assert p.stemmed_content_words(Text("x")) == [["jogo", "jogar", "cantar"]]
    assert p.stemmer().get_lemma("jogo", "ADV") == "jogar"
    assert p.stemmer().get_lemma("ausente", "N") is None


def test_dale_accepts_surface_but_simple_ratio_only_accepts_lemma(data):
    vocab = ["de", "para", "jogo"]
    p = controlled([("DE", "PREP"), ("para", "PREP"), ("jogo", "V")], data, vocab)
    assert DaleChall().value_for_text(Text("x"), p) == pytest.approx(.0496 * 3)
    assert SimpleWords().value_for_text(Text("x"), p) == 0
    nouns = controlled([("jogo", "N")], data, vocab)
    assert SimpleWords().value_for_text(Text("x"), nouns) == 1


@pytest.mark.parametrize("count,penalty", [(1, 0), (2, 3.6365)])
def test_strict_five_percent_threshold(data, count, penalty):
    tokens = [("de", "PREP")] * (20 - count) + [("nova", "ADJ")] * count
    p = controlled(tokens, data, ["de"])
    expected = 0.1579 * 5 * count + 0.0496 * 20 + penalty
    assert DaleChall().value_for_text(Text("x"), p) == pytest.approx(expected)


def test_initial_capital_entries_are_protected(data):
    for word, tag, known in [("Natal", "NPROP", 1), ("natal", "ADJ", 0),
                             ("NATAL", "ADJ", 0)]:
        p = controlled([(word, tag)], data, ["Natal"])
        assert SimpleWords().value_for_text(Text("x"), p) == known
        assert DaleChall().value_for_text(Text("x"), p) == pytest.approx(.0496 if known else 19.4761)


@pytest.mark.parametrize("current,original", [
    ("aguentar", "agüentar"), ("assembleia", "assembléia"), ("boia", "bóia"),
    ("centopeia", "centopéia"), ("cinquenta", "cinqüenta"), ("colmeia", "colméia"),
    ("consequência", "conseqüência"), ("diarreia", "diarréia"), ("enjoo", "enjôo"),
    ("frequência", "freqüência"), ("frequentar", "freqüentar"), ("frequente", "freqüente"),
    ("frequentemente", "freqüentemente"), ("geleia", "geléia"), ("ideia", "idéia"),
    ("jiboia", "jibóia"), ("joia", "jóia"), ("pinguim", "pingüim"),
    ("plateia", "platéia"), ("sagui", "sagüi"), ("sequência", "seqüência"),
    ("tranquilo", "tranqüilo"), ("traqueia", "traquéia"), ("voo", "vôo"),
])
def test_dale_v1_o_accepts_both_spellings_with_the_original_entry(current, original):
    p = controlled([(current.upper(), "N"), (original, "N")], vocabulary=[original])
    p.register("stemmer", lambda: SimpleNamespace(get_lemma=lambda w, pos: None))
    assert DaleChall().value_for_text(Text("x"), p) == pytest.approx(.0496 * 2)


def test_dale_v1_o_matches_contextual_lemma_without_changing_other_metrics():
    p = controlled([("frequentavam", "V")])
    inventory = ["freqüentar"]
    p.register("simple_words", lambda: inventory)
    p.register("stemmer", lambda: SimpleNamespace(
        get_lemma=lambda w, pos: "frequentar" if pos == "V" else None))
    t = Text("frequentavam")
    assert DaleChall().value_for_text(t, p) == pytest.approx(.0496)
    assert inventory == ["freqüentar"]
    assert SimpleWords().value_for_text(t, p) == 0


def test_dale_v1_o_requires_exact_entries_and_does_not_decompose_contractions():
    tokens = [("ideia", "N"), ("heroi", "N"),
              ("no", "PREP+ART"), ("pela", "PREP+ART")]
    p = controlled(tokens, vocabulary=["Idéia", "herói", "em", "por", "o"])
    p.register("stemmer", lambda: SimpleNamespace(get_lemma=lambda w, pos: None))
    expected = .1579 * 100 + .0496 * len(tokens) + 3.6365
    assert DaleChall().value_for_text(Text("x"), p) == pytest.approx(expected)


def test_dale_v1_o_counts_each_occurrence_once_at_five_percent():
    tokens = [("ideia", "N")] * 19 + [("outra", "ADJ")]
    p = controlled(tokens, vocabulary=["idéia"])
    p.register("stemmer", lambda: SimpleNamespace(get_lemma=lambda w, pos: w))
    assert DaleChall().value_for_text(Text("x"), p) == pytest.approx(.1579 * 5 + .0496 * 20)


def test_liwc_matches_one_whole_token_per_category():
    assert count_regex_matches(["descobriu", "feliz", "feliz"], ["ri", "riu", "feliz", "feliz.*"]) == 2
    assert count_regex_matches(["Paz", "pAz", "rapaz"], ["paz"]) == 2
    assert count_regex_matches(["paz", "dor"], ["paz.dor"]) == 0


def test_liwc_unicode_wildcard_and_all_words_denominator(tmp_path):
    data = tmp_path / "dictionary"
    data.write_text("feliz\nfeliz*\nemo*\npaz\n", encoding="utf8")
    lex = _read_liwc_dictionary(str(data))
    assert count_regex_matches(["EMOÇÃO", "emoções", "emo2", "emo-se", "emo_"], lex) == 2
    p = controlled([("A", "ART"), ("Paz", "N"), ("!", "PU")])
    p.register("positive_words", lambda: lex)
    p.register("negative_words", lambda: ["a"])
    assert PositiveWords().value_for_text(Text("x"), p) == .5
    assert NegativeWords().value_for_text(Text("x"), p) == .5
    assert PositiveWords().value_for_text(Text("!"), controlled([("!", "PU")])) == 0


@pytest.mark.parametrize("missing", [None, "ausente"])
def test_ambiguity_distinguishes_eligible_words_and_known_senses(missing):
    data = SimpleNamespace(get_tep_words_count=lambda w, pos: 3 if w == "dia" else 0)
    p = controlled([("dia", "N"), ("teste", "N")], data)
    p.register("stemmer", lambda: SimpleNamespace(get_lemma=lambda w, pos: "dia" if w == "dia" else missing))
    assert NounAmbiguity().value_for_text(Text("x"), p) == 1.5
    assert ContentWordsAmbiguity().value_for_text(Text("x"), p) == 3


def test_no_lemma_is_a_defined_zero():
    p = controlled([("zxy", "N")])
    p.register("stemmer", lambda: SimpleNamespace(get_lemma=lambda w, pos: None))
    assert NounAmbiguity().value_for_text(Text("x"), p) == 0
    assert ContentWordsAmbiguity().value_for_text(Text("x"), p) == 0


def test_predictor_bounds_and_closed_last_bin(tmp_path, monkeypatch):
    path = tmp_path / "scores.csv"
    path.write_text("word,pos,pos2,c,f,i,a\n" + "".join(
        f"{w},N,N,{v},{v},{v},{v}\n"
        for w, v in zip("abcdef", [-1, 2.5, 4, 5.5, 7, 10])))
    monkeypatch.setitem(tm.config, "PSICOLINGUISTICO", str(path))
    p = controlled([(w, "N") for w in "abcdef"])
    p.register("stemmer", lambda: SimpleNamespace(get_lemma=lambda w, pos: w))
    t = Text("x")
    metrics = {m.column_name: m for c in tm.no_palavras_metrics.categories for m in c.metrics}
    for field in ["concretude", "imageabilidade", "familiaridade", "idade_aquisicao"]:
        def value(suffix):
            return metrics[field + "_" + suffix].value_for_text(t, p)
        scores = [1, 2.5, 4, 5.5, 7, 7]
        mean = sum(scores) / 6
        assert value("mean") == pytest.approx(mean)
        assert value("std") == pytest.approx(math.sqrt(sum((n - mean) ** 2 for n in scores) / 6))
        ratios = [value(k + "_ratio") for k in ["1_25", "25_4", "4_55", "55_7"]]
        assert ratios == pytest.approx([1/6, 1/6, 1/6, 3/6])
        assert sum(ratios) == pytest.approx(1)
