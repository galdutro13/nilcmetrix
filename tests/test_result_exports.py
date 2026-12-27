"""Contracts for keyed, textual and positional results (#3, #4, #10, #37, #67, #69, #77)."""
import csv
import io
import json

import numpy as np
import pytest

import text_metrics as tm
from text_metrics.base import Category, Metric, MetricsSet, ResultSet, Text
from text_metrics.metrics.freq import Frequencies


class Length(Metric):
    name = "Text length"
    column_name = "length"

    def value_for_text(self, text, rp=None):
        return len(text.raw_content)


class Count(Metric):
    name = "Number of items"
    column_name = "items"

    def value_for_text(self, text, rp=None):
        return len(text.raw_content.split())


def inputs():
    return [Text(s, title=name, uid=str(i), **{"class": "C" + str(i)})
            for i, (s, name) in enumerate([("a", "A"), ("b c", "A"), ("d e f", "B")])]


def csv_rows(results, **kwargs):
    return list(csv.reader(io.StringIO(results.as_csv(**kwargs), newline="")))


def test_repeated_title_preserves_each_observation_and_its_class():
    group = MetricsSet([Category([Count()], name="test")])
    batch = group.values_for_texts(inputs())
    assert csv_rows(batch) == [
        ["title", "test:items", "class"], ["A", "1", "C0"],
        ["A", "2", "C1"], ["B", "3", "C2"]]
    assert len(batch.as_arff().split("@DATA")[1].strip().splitlines()) == 3
    np.testing.assert_array_equal(batch.as_array(), [[1], [2], [3]])
    for export in [batch.as_dict, batch.as_json, batch.as_flat_dict]:
        with pytest.raises(ValueError, match="title"):
            export()
    assert list(batch.as_flat_dict(text_key="uid")) == ["0", "1", "2"]
    assert list(json.loads(batch.as_json(text_key="uid"))) == ["0", "1", "2"]


@pytest.mark.parametrize("nested", [False, True])
@pytest.mark.parametrize("width", [1, 2])
def test_arrays_keep_first_value_and_align_with_csv(nested, width):
    group = Category([Length(), Count()][:width], name="test")
    if nested:
        group = MetricsSet([group])
    doc = inputs()[1]
    one = group.values_for_text(doc)
    batch = group.values_for_texts([doc])
    expected = [[3, 2][:width]]
    np.testing.assert_array_equal(one.as_array(), expected)
    np.testing.assert_array_equal(batch.as_array(), expected)
    assert csv_rows(one)[1] == list(map(str, expected[0]))
    assert csv_rows(batch)[1][1:-1] == csv_rows(one)[1]
    assert one.as_arff().count("@ATTRIBUTE") == width
    assert batch.as_arff().count("@ATTRIBUTE") == width + 2


@pytest.mark.parametrize("nested", [False, True])
def test_flat_dict_preserves_documents_and_honors_requested_names(nested):
    group = Category([Count()], name="test")
    if nested:
        group = MetricsSet([group])
    docs = inputs()[1:]
    single = group.values_for_text(docs[0])
    assert single.as_flat_dict() == {"items": 2}
    assert single.as_flat_dict(use_names=True) == {"Number of items": 2}
    assert group.values_for_texts(docs).as_flat_dict() == {"A": {"items": 2}, "B": {"items": 3}}


def test_titles_and_labels_round_trip():
    title = 'Título "A", parte 1\r\nfim'
    label = "notícia, d'água"
    res = MetricsSet([Category([Count()], name="test")]).values_for_texts(
        [Text("dois termos", title=title, **{"class": label})])
    assert csv_rows(res)[1] == [title, "2", label]
    arff = res.as_arff("série 1")
    assert r"\r\n" in arff
    assert r"'notícia, d\'água'" in arff
    assert arff.split("@DATA")[1].strip().count("\n") == 0


def test_all_frequency_names_are_distinct_in_both_dictionaries():
    group = Frequencies()
    sentinel = ResultSet((metric, i) for i, metric in enumerate(group.metrics))
    expected = list(range(10))
    assert list(sentinel.as_dict(use_names=False).values()) == expected
    assert list(json.loads(sentinel.as_json()).values()) == expected


@pytest.mark.parametrize("catalog,expected", [
    (tm.nilc_metrics, 200), (tm.no_palavras_metrics, 152),
    (tm.all_metrics, 199), (tm.sentence_metrics, 167),
])
def test_catalog_and_positional_outputs_are_bijective(catalog, expected):
    assert len(catalog.column_names) == len(set(catalog.column_names)) == expected
    sentinel = iter(range(expected))
    data = ResultSet((c, ResultSet((metric, next(sentinel)) for metric in c.metrics))
                     for c in catalog.categories)
    assert list(data.as_flat_dict()) == catalog.column_names
    np.testing.assert_array_equal(data.as_array(), np.arange(expected)[None, :])
    header, body = csv_rows(data)
    assert [x.split(":")[-1] for x in header] == catalog.column_names
    assert list(map(int, body)) == list(range(expected))


def test_display_uses_metadata_title():
    result = Category([Count()], name="test").values_for_texts([Text("x", title="Relato dois")])
    assert "RELATO DOIS" in result.as_table()


def test_migration_maps_every_old_column_to_its_identifier():
    from pathlib import Path

    migration = Path(__file__).resolve().parents[1] / "docs" / "migracao-colunas.csv"
    with migration.open(encoding="utf8", newline="") as f:
        mapping = list(csv.DictReader(f))
    for name in {r["conjunto"] for r in mapping}:
        catalog = getattr(tm, name)
        old = [row for row in mapping if row["conjunto"] == name]
        assert [int(row["posicao_5416e43"]) for row in old] == list(range(1, len(old) + 1))
        assert list(dict.fromkeys(row["identificador"] for row in old)) == catalog.column_names
        for row in old:
            pos = int(row["posicao_nova"]) - 1
            assert catalog.column_names[pos] == row["identificador"]
            assert catalog.names[pos] == row["nome_novo"]
