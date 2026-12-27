"""Independent, synthetic discourse probes for Manual and ManualPrint."""
import pytest
import text_metrics as tm
from text_metrics.metrics import manual, manual_print as mp


def pool(flat, sentences):
    p = tm.ResourcePool()
    p.register("palavras_flat", lambda _: flat)
    p.register("sentences", lambda _: sentences)
    return p


V = "saiu [sair] <mv> V PS 3S IND VFIN @FS-STA"


@pytest.mark.parametrize("level,text,value", [
    (3, "A matéria saiu.", 0), (4, "Ela veio depois.", 0), (5, "O descaso acabou.", 0),
    (3, "Até, até!", 2), (4, "Não   só eu, pois.", 2), (5, "CASO, caso.", 2),
    (5, "Até então, cerca de vinte.", 2), (5, "Até, então.", 0),
    (4, "Por fim não\nsó.", 0), (4, "anti-pois", 0),
])
def test_marker_boundaries(level, text, value):
    metric = getattr(manual, "DiscourseMarkersLevel%d" % level)()
    assert metric.value_for_text(tm.Text(text), pool(V, [text])) == value


@pytest.mark.parametrize("cls,text,expected", [
    (mp.DiscourseMarkersEasy, "O descaso acabou.", []),
    (mp.DiscourseMarkersEasy, "E ela e ele ou nós.", ["e", "ou"]),
    (mp.DiscourseMarkersMedium, "Desse modo, o descaso.", []),
    (mp.DiscourseMarkersHard, "Desde que haja sol, desde que chova.", ["desde que"]),
    (mp.DiscourseMarkersVeryHard, "Fevereiro é o primeiro.", []),
    (mp.DiscursivesMarks, "A matéria saiu.", []),
])
def test_marker_type_list(cls, text, expected):
    assert cls().value_for_text(tm.Text(text)) == expected


@pytest.mark.parametrize("cls", [manual.SubordinateAdjectives, mp.SubordinateAdjectives])
@pytest.mark.parametrize("flat,expected", [
    ("Se [se] KS @SUB\n" + V, 0),
    ("Ele [ele] PERS M S @SUBJ>\n" + V, 0),
    ("que [que] <rel> SPEC @SUBJ>\n" + V, 1),
    ("que\t[que]\t<rel>\tDET\t@SUBJ>\n" + V, 1),
    ("", 0),
])
def test_relative_markers_on_whole_fields(cls, flat, expected):
    assert cls().value_for_text(tm.Text("controle"), pool(flat, ["controle"])) == expected


@pytest.mark.parametrize("text,lines,expected,n", [
    ("Ela afirma isso.", ["Ela [ela] PERS F 3S", "afirma [afirmar] <mv> V PR 3S",
                          "isso [isso] SPEC M S"], ["afirma"], 3),
    ("Elas afirmam isso.", ["Elas [ela] PERS F 3P", "afirmam [afirmar] <mv> V PR 3P",
                            "isso [isso] SPEC M S"], ["afirmam"], 3),
    ("Afirma e afirma.", ["Afirma [afirmar] <mv> V PR", "e [e] KC", "afirma [afirmar] V PR"],
     ["afirma", "afirma"], 3),
    ("Segundo Ana, saiu.", ["Segundo [segundo] <com> PRP", "Ana [Ana] PROP F S", "$,", V],
     ["segundo"], 3),
    ("O segundo saiu.", ["O [o] DET M S", "segundo [segundo] ADJ M S", V], [], 3),
    ("Ele reafirma.", ["Ele [ele] PERS M S", "reafirma [reafirmar] <mv> V PR"], [], 2),
    ("Uma afirmação.", ["Uma [um] DET F S", "afirmação [afirmação] N F S"], [], 2),
    ("Diz que saiu.", ["Diz [dizer] <mv> V PR", "que [que] KS", V], ["diz que"], 3),
    ("De acordo com Ana.", ["De=acordo [de=acordo] ADV", "com [com] PRP", "Ana [Ana] PROP"],
     ["de acordo"], 3),
    ("", [], [], 0),
])
def test_discourse_attribution_by_position(text, lines, expected, n):
    t = tm.Text(text)
    p = pool("<s>\n" + "\n".join(lines) + "\n$.\n</s>", [text])
    assert manual.DiscourseVoices().value_for_text(t, p) == (len(expected) / n if n else 0)
    assert mp.DiscourseVoices().value_for_text(t, p) == expected


def test_attributions_stop_displaying_only_after_twelve():
    p = pool("\n".join(["afirma [afirmar] <mv> V PR"] * 15), ["controle"])
    t = tm.Text("afirma " * 15)
    assert manual.DiscourseVoices().value_for_text(t, p) == 1
    assert mp.DiscourseVoices().value_for_text(t, p) == ["afirma"] * 12


@pytest.mark.parametrize("level,cue", [(3, "até"), (4, "também"), (5, "até então")])
def test_occurrences_per_sentence_not_per_verb(level, cue):
    metric = getattr(manual, "DiscourseMarkersLevel%d" % level)()
    one = "Ana veio e %s cantou." % cue
    assert metric.value_for_text(tm.Text(one), pool(V + "\n" + V, [one])) == 1
    assert metric.value_for_text(tm.Text(one + " Voltou."), pool(V, [one, "Voltou."])) == .5
    assert metric.value_for_text(tm.Text(""), pool(V, [])) == 0
    # No PALAVRAS analysis is necessary when only the sentence segmenter is available.
    p = tm.ResourcePool()
    p.register("sentences", lambda _: [one])
    assert metric.value_for_text(tm.Text(one), p) == 1


@pytest.mark.parametrize("n_rel,n_verbs,kc,ks,n_aux", [
    (0, 2, 0, 1, 0), (1, 2, 0, 0, 1), (1, 2, 3, 0, 0),
    (1, 0, 0, 0, 0), (2, 3, 1, 3, 0), (6, 13, 1, 2, 3), (3, 11, 3, 1, 1),
])
def test_relative_clauses_are_the_single_source_of_the_auxiliary_ratio(n_rel, n_verbs, kc, ks, n_aux):
    from text_metrics.metrics.aic_palavras import RelativeClauses
    annotations = ([V] * n_verbs + ["que [que] <rel> SPEC @SUBJ>"] * n_rel
                   + ["e [e] KC @CO"] * kc + ["que [que] KS @SUB"] * ks
                   + ["vai [ir] <aux> V PR 3S IND VFIN @FS-STA"] * n_aux)
    p = pool("\n".join(annotations), ["controle"])
    t = tm.Text("controle")
    expected = n_rel / n_verbs if n_verbs else 0
    assert RelativeClauses().value_for_text(t, p) == expected
    for cls in manual.SubordinateAdjectives, mp.SubordinateAdjectives:
        assert cls().column_name == "subordinate-adjectives_predominance"
        assert cls().value_for_text(t, p) == expected


@pytest.mark.parametrize("surface,lemma,tag,expected", [
    ("afirma", "afirmar", "V", ["afirma"]), ("AFIRMAM", "afirmar", "V", ["afirmam"]),
    ("afirmou", "afirmar", "V", []), ("afirmaria", "afirmar", "V", []),
    ("afirma", "afirma", "N", []), ("afirmamos", "afirmar", "V", []),
    ("disseram", "dizer", "V", ["disseram"]), ("redisseram", "redizer", "V", []),
])
def test_attribution_is_limited_to_the_selected_word_forms(surface, lemma, tag, expected):
    t = tm.Text(surface)
    p = pool("%s\t[%s]\t%s\tPR" % (surface, lemma, tag), [surface])
    assert manual.DiscourseVoices().value_for_text(t, p) == len(expected)
    assert mp.DiscourseVoices().value_for_text(t, p) == expected


@pytest.mark.parametrize("middle", ["$,\n", "</s>\n<s>\n"])
def test_attribution_does_not_join_across_boundaries(middle):
    p = pool("disse [dizer] V PS\n" + middle + "que [que] KS", ["disse", "que"])
    t = tm.Text("disse que")
    assert mp.DiscourseVoices().value_for_text(t, p) == []
    assert manual.DiscourseVoices().value_for_text(t, p) == 0


def test_spaced_attribution_and_order():
    t = tm.Text("Afirma de acordo com Ana. Disse que saiu.")
    p = pool("\n".join(["Afirma [afirmar] V PR", "de [de] PRP", "acordo [acordo] N",
                        "com [com] PRP", "Ana [Ana] PROP", "$.", "Disse [dizer] V PS",
                        "que [que] KS", V]), ["controle"])
    assert manual.DiscourseVoices().value_for_text(t, p) == 3 / 8
    assert mp.DiscourseVoices().value_for_text(t, p) == ["afirma", "de acordo", "disse que"]


@pytest.mark.parametrize("category", [manual.Manual, mp.ManualPrint])
def test_reuse_does_not_register_the_primary_metric_in_manual(category):
    # These categories also discover imported classes by introspection.
    columns = [m.column_name for m in category().metrics]
    assert "relative_clauses" not in columns
    assert columns.count("subordinate-adjectives_predominance") == 1


def test_discursives_marks_keeps_the_literal_case_of_its_inventory():
    assert mp.DiscursivesMarks().value_for_text(tm.Text("APÓS")) == []
    assert mp.DiscursivesMarks().value_for_text(tm.Text("após, após")) == ["após"]
