"""Structural invariants and selected Portuguese divisions for Silva 2011."""
import pytest

from text_metrics.tools.syllable import Silva2011SyllableSeparator


@pytest.mark.parametrize("word,syllables", [
    ("ar", "ar"), ("abacate", "a-ba-ca-te"), ("árvore", "ár-vo-re"),
    ("casa", "ca-sa"), ("universo", "u-ni-ver-so"), ("teste", "tes-te"),
])
def test_case_preserves_original_letters_and_boundaries(word, syllables):
    s = Silva2011SyllableSeparator()
    for transform in [str.lower, str.capitalize, str.upper]:
        assert s.separate(transform(word)) == transform(syllables).split("-")


@pytest.mark.parametrize("word,syllables", [
    ("abaixo", "a-bai-xo"), ("aceitar", "a-cei-tar"), ("abacateiro", "a-ba-ca-tei-ro"),
    ("adequado", "a-de-qua-do"), ("saída", "sa-í-da"), ("sair", "sa-ir"),
    ("pão", "pão"), ("mãe", "mãe"), ("aéreo", "a-é-re-o"), ("pneu", "pneu"),
])
def test_no_reuse_of_vowel_inside_previous_syllable(word, syllables):
    assert Silva2011SyllableSeparator().separate(word) == syllables.split("-")


@pytest.mark.parametrize("word,parts", [
    ("blitz", ["blitz"]), ("design", ["de", "sign"]), ("", []),
    ("a", ["a"]), ("apto", ["ap", "to"]), ("designar", ["de", "sig", "nar"]),
])
def test_last_vowel(word, parts):
    assert Silva2011SyllableSeparator().separate(word) == parts


def test_rule_10_checks_end_of_word_before_lookahead():
    parts = Silva2011SyllableSeparator().separate("maomé")
    assert all(parts) and "".join(parts) == "maomé"


@pytest.mark.parametrize("word", ["DVD", "dvd", "b", "XYZ", "123"])
def test_no_recognized_vowel_has_explicit_status_and_legacy_list(word):
    s = Silva2011SyllableSeparator()
    assert s.separate(word) == [word]
    result = s.separate_with_status(word)
    assert result.syllables == [word]
    assert result.status == "indeterminate"


@pytest.mark.parametrize("word,expected", [
    ("pão", ["pão"]), ("Ar", ["Ar"]), ("blitz", ["blitz"]),
    ("DESIGN", ["DE", "SIGN"]), ("Á", ["Á"]),
])
def test_vowels_do_not_trigger_fallback(word, expected):
    s = Silva2011SyllableSeparator()
    result = s.separate_with_status(word)
    assert result.status == "ok"
    assert result.syllables == expected == s.separate(word)


def test_empty_and_programming_errors_are_distinct(monkeypatch):
    from text_metrics.tools.syllable import silva2011
    s = Silva2011SyllableSeparator()
    assert s.separate_with_status("") == ([], "empty")

    def fail(word):
        raise IndexError("test failure")

    monkeypatch.setattr(silva2011, "tonic_vowel", fail)
    for f in (s.separate, s.separate_with_status):
        with pytest.raises(IndexError, match="test failure"):
            f("casa")


def test_ceci_still_provides_the_default_separator():
    from text_metrics.tools.syllable import CECISyllableSeparator, syllable_separator
    assert isinstance(syllable_separator, CECISyllableSeparator)
    assert syllable_separator.separate("casa") == ["ca", "sa"]
