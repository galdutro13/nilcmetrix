"""Occurrence windows and heterogeneous outputs of the inspection catalog."""
import json
from unittest.mock import Mock

import pytest

import text_metrics as tm
from text_metrics.metrics import manual_print as mp


@pytest.mark.parametrize("combined,palavras,tagger", [
    (mp.AdjectivesList, mp.Adjectives, mp.AdjectivesNlpNet2),
    (mp.AdverbsInTextList, mp.AdverbsInText, mp.AdverbsInTextNlpNet),
])
def test_combiner_uses_both_extractors_with_supplied_pool(combined, palavras, tagger, monkeypatch):
    text, pool = tm.Text("O gato preto corre rapidamente."), tm.ResourcePool()
    a, b = Mock(return_value=["a", "both"]), Mock(return_value=["both", "b"])
    monkeypatch.setattr(palavras, "value_for_text", a)
    monkeypatch.setattr(tagger, "value_for_text", b)
    assert combined().value_for_text(text, pool) == ["a", "both", "b"]
    a.assert_called_once_with(text, pool)
    b.assert_called_once_with(text, pool)


@pytest.mark.parametrize("pos,tagged,expected", [
    ("ADJ", "O livro bonito e o carro preto", ["livro bonito e", "carro preto"]),
    ("ADV", "Ela anda devagar e dorme muito", ["anda devagar e", "dorme muito"]),
    ("ADJ", "O livro bonito novo", ["livro bonito novo"]),
    ("ADJ", "O livro bonito novo .", ["livro bonito novo."]),
    ("ADV", "Ela anda muito devagar", ["anda muito devagar"]),
    ("ADV", "Ela anda muito devagar .", ["anda muito devagar."]),
    ("ADJ", "bonito", ["bonito"]), ("ADV", "devagar", ["devagar"]),
    ("ADJ", "carro preto novo parado", ["carro preto novo parado", "novo parado"]),
])
@pytest.mark.parametrize("source", ["local", "flat"])
def test_occurrence_context(source, pos, tagged, expected):
    pairs = [(w, pos if w in ("bonito", "preto", "novo", "parado", "devagar", "muito")
              else "N") for w in tagged.split()]
    p = tm.ResourcePool()
    if source == "local":
        p.register("tagged_tokens", lambda _: pairs)
        metric = mp.AdjectivesNlpNet2 if pos == "ADJ" else mp.AdverbsInTextNlpNet
    else:
        lines = ["$." if w == "." else "%s\t[%s] %s M S @N<" % (w, w, t) for w, t in pairs]
        p.register("palavras_flat", lambda _: "<s>\n" + "\n".join(lines) + "\n</s>\n</s>")
        metric = mp.Adjectives if pos == "ADJ" else mp.AdverbsInText
    result = metric().value_for_text(tm.Text(tagged), p)
    assert [x.strip() for x in result] == expected


def test_inspection_catalog_keeps_every_extractor_and_python_type(monkeypatch):
    catalog = tm.COMMENTS_METRICS
    cat, = catalog.categories
    data = [["bonita", "bonita"], {("ler", 2), ("andar", 1)}, "texto",
            {"a": [1, 2]}, 1 / 3, 7, [], False]
    expected = {}
    for i, metric in enumerate(cat.metrics):
        v = data[i % len(data)]
        expected[type(metric).__name__] = v
        monkeypatch.setattr(metric, "value_for_text", lambda t, rp, v=v: v)
    result = catalog.values_for_text(tm.Text("A casa bonita."))
    values = result[cat]
    assert len(values) == len(expected) == 71
    for metric, value in values.items():
        assert value is expected[type(metric).__name__]
    assert len(result.as_flat_dict()) == len(result.as_flat_dict(use_names=True)) == 71
    encoded = json.loads(result.as_json(use_names=False))["manual"]
    assert len(encoded) == 71
    assert [["andar", 1], ["ler", 2]] in encoded.values()
    assert ["bonita", "bonita"] in encoded.values()


def test_inspection_keys_are_unique_and_stable():
    catalog = tm.COMMENTS_METRICS
    assert len(catalog.column_names) == len(set(catalog.column_names))
    assert len(catalog.names) == len(set(catalog.names))
    assert "adjective_ratio" in catalog.column_names
    assert "oblique_pronouns_count" in catalog.column_names


def test_export_comments_as_strings_instead_of_numeric_arff(monkeypatch):
    import csv
    import io
    catalog = tm.COMMENTS_METRICS
    cat, = catalog.categories
    for m in cat.metrics:
        monkeypatch.setattr(m, "value_for_text", lambda t, rp: ["ação", "O'Neil", "a,\nb"])
    result = catalog.values_for_text(tm.Text("teste"))
    header, row = list(csv.reader(io.StringIO(result.as_csv())))
    assert len(header) == len(row) == 71
    assert json.loads(row[0]) == ["ação", "O'Neil", "a,\nb"]
    assert result.as_arff().count(" STRING\n") == 71


@pytest.mark.parametrize("metric,lines,expected", [
    (mp.VerbsInText, ["Ela\t[ela] PERS F S", "vai\t[ir] <aux> V PR", "ler\t[ler] <mv> V INF"],
     "Ela vai ler"),
    (mp.AdjacentDemonstrativePronounList,
     ["vi\t[ver] V PS", "este\t[este] <dem> DET M S", "aquele\t[aquele] <dem> DET M S"],
     "vi este aquele"),
])
def test_other_flat_groups_do_not_read_past_final_token(metric, lines, expected):
    p = tm.ResourcePool()
    p.register("palavras_flat", lambda _: "<s>\n" + "\n".join(lines) + "\n</s>\n</s>")
    assert [v.strip() for v in metric().value_for_text(tm.Text("x"), p)] == [expected]


def test_last_flat_adjective_and_last_sentence_are_visible():
    p = tm.ResourcePool()
    p.register("palavras_flat", lambda _: "<s>\nlivro [livro] N M S\nnovo [novo] ADJ M S\n</s>")
    t = tm.Text("livro novo")
    assert mp.AdjectivesPalavras().value_for_text(t, p) == ["novo"]
    assert [v.strip() for v in mp.Adjectives().value_for_text(t, p)] == ["livro novo"]
