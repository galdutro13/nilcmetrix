"""Intervals, lexicon and order independence of the temporal recognizer."""
from itertools import permutations

import pytest

from text_metrics.tools.when import (
    filterTemporalExpressions, getTemporalExpressions, removeWhiteSpaces,
)


@pytest.mark.parametrize("sentence", [
    "um diagrama", "uma diagramação", "no setor", "hojeiras", "em marçoantes",
    "de 2019abc", "permanentementeX", "um diafragma", "na madrugadaa", "em 12345",
])
def test_temporal_matches_end_at_word_boundaries(sentence):
    assert getTemporalExpressions(sentence) == []


@pytest.mark.parametrize("sentence", [
    "um dia", "doze anos", "dois dias", "ontem", "todos os dias", "aos 10h",
    "em março", "15/06/2026", "segunda-feira",
])
def test_valid_boundaries_and_flexion(sentence):
    assert getTemporalExpressions(sentence + ".") == [(sentence, 0, len(sentence))]


def test_portuguese_spelling():
    for phrase in ["onze dias", "onze anos", "permanentemente"]:
        assert getTemporalExpressions(phrase) == [(phrase, 0, len(phrase))]
    for phrase in ["once anos", "permanetemente"]:
        assert getTemporalExpressions(phrase) == []


@pytest.mark.parametrize("sentence,phrase", [
    ("10:30 é a hora.", "10:30"), ("Saí 10:30.", "10:30"),
    ("Saí 10:30 PM.", "10:30 PM"), ("Saí 10:30 am.", "10:30 am"),
    ("Saí às 10h30.", "às 10h30"), ("Voltei em janeiro de 2020.", "em janeiro de 2020"),
    ("Voltei\tem janeiro de 2020.", "em janeiro de 2020"), ("Ele\nchegou\nontem.", "ontem"),
])
def test_hours_and_dates_have_exact_offsets(sentence, phrase):
    start = sentence.index(phrase)
    assert getTemporalExpressions(sentence) == [(phrase.lower(), start, start + len(phrase))]


def test_both_ends_are_adjusted_by_all_removed_whitespace():
    assert removeWhiteSpaces([("  ontem\n ", 7, 16)]) == [("ontem", 9, 14)]


def test_order_independent_filtering_of_nested_duplicates():
    full = ("na manhã de sábado", 0, 18)
    for order in permutations([("na manhã", 0, 8), ("sábado", 12, 18), full]):
        assert filterTemporalExpressions(list(order)) == [full]
    for order in permutations([full, ("sábado", 12, 18), ("de sábado", 9, 18), full]):
        assert filterTemporalExpressions(list(order)) == [full]
    assert getTemporalExpressions("na manhã de sábado") == [full]


def test_disjoint_occurrences_survive_lexical_containment():
    assert getTemporalExpressions("Cheguei ontem. Saí ontem.") == [
        ("ontem", 8, 13), ("ontem", 19, 24)]
    first = ("em 28 de fevereiro de 2002", 0, 26)
    second = ("em 28 de fevereiro", 65, 83)
    for order in permutations([first, second, ("em 28 de fevereiro", 0, 18)]):
        assert filterTemporalExpressions(list(order)) == [first, second]


def test_partial_overlaps_survive_and_result_is_sorted():
    first, second = ("de sábado", 0, 9), ("sábado de manhã", 3, 18)
    assert filterTemporalExpressions([second, first, second]) == [first, second]


def test_offsets_are_indices_in_the_original_text():
    sample = "İ chegou ontem."
    assert getTemporalExpressions(sample) == [("ontem", 9, 14)]
