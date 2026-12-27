"""Synthetic PALAVRAS controls. No network calls or mocked metric outputs."""
import pytest

import text_metrics as tm
from text_metrics.metrics import manual, manual_print


COLUMNS = {m.column_name: m for c in tm.nilc_metrics.categories for m in c.metrics}
ANA = "Ana [Ana] PROP F S @SUBJ>"
VERB = "chegou [chegar] <mv> V PS 3S IND VFIN @FS-STA"
INV = "chegaram [chegar] <mv> V PS 3P IND VFIN @FS-STA\nos [o] DET M P @>N\nalunos [aluno] N M P @<SUBJ"
TODAY = "Hoje [hoje] ADV @ADVL>"


def controlled(text, *sentences):
    flat = "".join("<s>\n" + s + "\n$.\n</s>\n" for s in sentences) + "</s>\n"
    p = tm.DefaultResourcePool()
    p.register("palavras_flat", lambda _: flat)
    return tm.Text(text), p


def value(key, args):
    return COLUMNS[key].value_for_text(*args)


@pytest.mark.parametrize("name", ["Vera", "APP", "PRP", "V", "ADVL", "VIND", "SUBJ", "VPRIND"])
def test_subject_spelling_cannot_change_grammar(name):
    args = controlled(name + " chegou.", ANA.replace("Ana", name) + "\n" + VERB)
    for key, expected in [
        ("indicative_preterite_perfect_ratio", 1), ("subjunctive_present_ratio", 0),
        ("verbal_time_moods_diversity", 1), ("prepositions_per_sentence", 0),
        ("prepositions_per_clause", 0), ("apposition_per_clause", 0), ("non_svo_ratio", 0),
    ]:
        assert value(key, args) == expected
    assert manual_print.SubjunctivePresentVerbRatio().value_for_text(*args) == []
    assert manual_print.RatioOfPresentVerbs().value_for_text(*args) == []


def test_subject_is_a_function_not_a_verb_mood():
    subj = INV.replace("chegaram", "cheguem").replace(" PS 3P IND", " PR 3P SUBJ")
    args = controlled("Talvez cheguem os alunos.", "Talvez [talvez] ADV @ADVL>\n" + subj)
    assert value("postponed_subject_ratio", args) == 1
    assert value("subjunctive_present_ratio", args) == 1
    assert manual_print.SubjunctivePresentVerbRatio().value_for_text(*args) == ["chegar"]


def test_secondary_verb_tag_and_nonverbal_lemma_do_not_create_a_tense():
    args = controlled("A Polícia chegou.", "A [a] DET F S @>N\n"
                      "Polícia [Vera] <V> PROP F S @SUBJ>\n" + VERB)
    assert value("subjunctive_present_ratio", args) == 0
    assert value("verbal_time_moods_diversity", args) == 1


def test_real_roles_and_classes_survive():
    args = controlled("Vera, professora, chegou em casa.", ANA.replace("Ana", "Vera") +
                      "\n$,\nprofessora [professor] N F S @APP\n$,\n" + VERB +
                      "\nem [em] PRP @<ADVL\ncasa [casa] N F S @P<")
    assert value("apposition_per_clause", args) == 1
    assert value("prepositions_per_sentence", args) == 1
    assert value("prepositions_per_clause", args) == 1
    assert value("adjunct_per_clause", args) == 1
    assert manual_print.AppositionPerClause().value_for_text(*args) == ["professor"]


def test_tab_separated_annotation_still_identifies_verb():
    args = controlled("Ana chegou.", ANA + "\n" + VERB.replace(" ", "\t"))
    assert value("indicative_preterite_perfect_ratio", args) == 1
    assert args[1].num_clauses(args[0]) == 1
    assert value("sentences_with_one_clause", args) == 1


@pytest.mark.parametrize("prefix", ["", "FUT", "PRP", "SUBJ", "APP"])
def test_empty_tense_denominator_is_zero(prefix):
    args = controlled("Paz.", f"Paz [{prefix or 'paz'}] N F S @NPHR")
    assert value("indicative_present_ratio", args) == 0
    assert value("verbal_time_moods_diversity", args) == 0


@pytest.mark.parametrize("fragment,expected", [
    (INV, 1), (TODAY + "\n" + INV, 1), (TODAY + "\n" + ANA + "\n" + VERB, 0),
    (ANA + "\nprofessora [professor] N F S @APP\n" + VERB, 0),
    ("livro [livro] N M S @ACC>\n" + ANA + "\n" + VERB, 1),
    ("livro [livro] N M S @ACC>\n" + INV, 1),
    (ANA + "\n" + VERB + "\ne [e] KC @CO\n" + INV, .5),
    (INV + "\ne [e] KC @CO\n" + INV, 1),
])
def test_one_inversion_per_directed_main_verb(fragment, expected):
    args = controlled("controle", fragment)
    assert value("non_svo_ratio", args) == expected
    assert manual.NotSVO().value_for_text(*args) == expected
    assert manual_print.NotSVO().value_for_text(*args) == expected


def test_inversion_never_crosses_sentences():
    assert value("non_svo_ratio", controlled("controle", TODAY + "\n" + INV, TODAY + "\n" + INV)) == 1
    assert value("non_svo_ratio", controlled("controle", VERB, "Ana [Ana] PROP F S @<SUBJ")) == 0


@pytest.mark.parametrize("mode", ["STA", "QUE"])
def test_main_verb_in_declarative_and_interrogative(mode):
    args = controlled("Ela vai ler o livro?", "Ela [ela] PERS F 3S NOM @SUBJ>\n"
                      f"vai [ir] <aux> V PR 3S IND VFIN @FS-{mode}\n"
                      "ler [ler] <mv> V INF @ICL-AUX<\no [o] DET M S @>N\nlivro [livro] N M S @<ACC")
    assert value("words_before_main_verb", args) == 2


def test_punctuation_before_main_verb_counts_as_in_documentation():
    args = controlled("Se a ideia for aprovada, os estudantes receberão livros.",
                      "Se [se] KS @SUB\na [a] DET F S @>N\nideia [ideia] N F S @SUBJ>\n"
                      "for [ser] <aux> V FUT 3S SUBJ VFIN @FS-ADVL>\n"
                      "aprovada [aprovar] <mv> V PCP F S @ICL-AUX<\n$,\n"
                      "os [o] DET M P @>N\nestudantes [estudante] N M P @SUBJ>\n"
                      "receberão [receber] <mv> V FUT 3P IND VFIN @FS-STA\n"
                      "livros [livro] N M P @<ACC")
    assert value("words_before_main_verb", args) == 8


@pytest.mark.parametrize("text,annotation,expected", [
    ("O jornal de ontem chegou hoje.",
     "O [o] DET @>N\njornal [jornal] N @SUBJ>\nde [de] PRP @N<\nontem [ontem] ADV @P<\n"
     + VERB + "\nhoje [hoje] ADV @<ADVL", 1),
    ("A viagem de cinco dias terminou aqui.",
     "A [a] DET @>N\nviagem [viagem] N @SUBJ>\nde [de] PRP @N<\ncinco [cinco] NUM @>N\n"
     "dias [dia] N @P<\nterminou [terminar] <mv> V PS 3S IND VFIN @FS-STA\naqui [aqui] ADV @<ADVL", 0),
    ("Chegou antes de ontem.", VERB + "\nantes [antes] ADV @<ADVL\nde [de] PRP @A<\nontem [ontem] ADV @P<", 0),
    ("Ontem chegou aqui.", "Ontem [ontem] ADV @ADVL>\n" + VERB + "\naqui [aqui] ADV @<ADVL", .5),
    ("Chegou ontem.", VERB + "\nontem [ontem] ADV @<ADVL", 1),
    ("Chegou ontem.", VERB, 0),
    ("Chegou na manhã de sábado.", VERB + "\nna [em] PRP @<ADVL\nmanhã [manhã] N @P<\n"
     "de [de] PRP @N<\nsábado [sábado] N @P<", 1),
])
def test_temporal_matches_require_an_aligned_adverbial_head(text, annotation, expected):
    args = controlled(text, annotation)
    assert value("temporal_adjunct_ratio", args) == expected
    assert manual.TemporalAdjunctRatio().value_for_text(*args) == expected
    assert manual_print.TemporalAdjunctRatio().value_for_text(*args) == expected


def test_temporal_alignment_distinguishes_two_identical_forms():
    line = VERB + "\nontem [ontem] ADV @<ADVL"
    args = controlled("Chegou ontem. Chegou ontem.", line, line)
    assert value("temporal_adjunct_ratio", args) == 1
    args[1].register("temporal_expressions", lambda _: [("ontem", 7, 12), ("ontem", 7, 12)])
    assert value("temporal_adjunct_ratio", args) == .5


def test_alignment_uncertainty_is_visible(caplog):
    args = controlled("Chegou ontem.", VERB + "\namanhã [amanhã] ADV @<ADVL")
    assert value("temporal_adjunct_ratio", args) == 0
    assert any("ADVL" in row.message for row in caplog.records)


def test_do_not_align_a_time_by_substring():
    args = controlled("Chegou na manhã.", VERB + "\na [a] PRP @<ADVL\nmanhã [manhã] N @P<")
    assert value("temporal_adjunct_ratio", args) == 0



def test_only_real_verb_tags_contribute_to_forms_and_clauses():
    args = controlled("Vera PRP chegou.",
                      "Vera [Vera] <V> PROP F S @SUBJ>\n"
                      "PRP [PRP] PROP F S @APP\n" + VERB.replace(" ", "\t"))
    for name, expected in [
        ("sentences_with_one_clause", 1), ("clauses_per_sentence", 1),
        ("prepositions_per_clause", 0), ("apposition_per_clause", 1),
        ("inflected_verbs", 1), ("named_entity_ratio_sentence", 2/3),
        ("named_entity_ratio_text", 2/3),
    ]:
        assert value(name, args) == expected


@pytest.mark.parametrize("extra", [False, True])
def test_sentence_separator_is_not_an_extra_observation(extra):
    args = controlled("Ana chegou.", ANA + "\n" + VERB)
    flat = "<s>\n" + ANA + "\n" + VERB + "\n$.\n</s>\n" + "</s>\n" * extra
    args[1].register("palavras_flat", lambda _: flat)
    assert value("sentences_with_one_clause", args) == 1
    assert value("words_before_main_verb", args) == 1
    assert value("named_entity_ratio_sentence", args) == .5
