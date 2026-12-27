"""Approved choices about literals, revisions and sentence boundaries (#28, #70, #82)."""
from urllib.parse import parse_qs
from unittest.mock import patch

import pytest

from text_metrics import DefaultResourcePool, Text
from text_metrics.metrics.guten import PunctuationRatio, PunctuationDiversity
from text_metrics.metrics.lsa import all_tokens
from text_metrics.tools.palavras_flat import palavras_flat


@pytest.mark.parametrize("sample", [
    "Leia [ONU], [USP] e [12a].",
    "5 < 6 e 7 > 3.",
    "x<y e z>1.",
    "A <em>casa</em> azul.",
])
def test_plain_text_preserves_literal_characters(sample):
    t = Text(sample)
    assert t.raw_content == sample
    assert t.paragraphs == [sample]


def test_explicit_metadata_and_literal_omission_remain_excluded():
    t = Text("<title>A</title><subtitle>B</subtitle><url>C</url>Parte[...]final.")
    assert t.title == "<title>A</title>"
    assert t.subtitles == 1
    assert t.url == "<url>C</url>"
    assert t.raw_content == "Partefinal."


def test_all_general_counts_refer_to_the_revision():
    p = DefaultResourcePool()
    raw, revision = "Ah... ah... ah... eu voltei!", "Eu voltei."
    both, revised = Text(raw, revised_content=revision), Text(revision)
    assert p.raw_words(both) == ["Ah", "ah", "ah", "eu", "voltei!"]
    assert p.raw_content(both) == raw
    assert PunctuationRatio().value_for_text(both, p) == 1 / 3
    assert PunctuationDiversity().value_for_text(both, p) == PunctuationDiversity().value_for_text(revised, p)
    assert PunctuationRatio().value_for_text(Text(raw), p) == 4 / 9


def test_flat_and_temporal_requests_use_the_same_version_as_local_tokens():
    p = DefaultResourcePool()
    both = Text("Chegou ontem.", revised_content="Saiu amanhã.")
    assert p.sentences(both) == ["Saiu amanhã."]
    with patch("text_metrics.tools.palavras_flat.urlopen") as local:
        local.return_value.read.return_value = b""
        palavras_flat(both)
        assert parse_qs(local.call_args.args[1].decode())["sentence"] == p.sentences(both)
    # The baseline has no cache-key helper. Check the request itself first.
    from text_metrics.tools.palavras_flat import flat_filename
    assert flat_filename(both) == flat_filename(Text("Saiu amanhã."))
    with patch("text_metrics.resource_pool.getTemporalExpressions", side_effect=lambda s: s):
        assert p.temporal_expressions(both) == "Saiu amanhã."


@pytest.mark.parametrize("sample, tokens", [
    ("Veja a pág. 26.", ["Veja", "a", "pág.", "26", "."]),
    ("Veja o valor 2,50.", ["Veja", "o", "valor", "2,50", "."]),
    ("Oi!", ["Oi", "!"]),
])
def test_tokenize_each_portuguese_sentence_once_including_lsa(sample, tokens):
    p = DefaultResourcePool()
    t = Text(sample)
    assert p.sentences(t) == [sample]
    assert p.tokens(t) == [tokens]
    assert all_tokens(sample) == tokens
