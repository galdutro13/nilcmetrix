"""Resolve the metric *in a catalog*, regardless of same-name package exports."""
import pytest

import text_metrics as tm
from text_metrics import base
from text_metrics.metrics import manual_print


@pytest.mark.parametrize("catalog,n", [(tm.nilc_metrics, 200), (tm.no_palavras_metrics, 152)])
def test_catalog_lookup_returns_the_registered_instance(catalog, n):
    registered = [m for cat in catalog.categories for m in cat.metrics]
    assert len(registered) == n
    for metric in registered:
        assert catalog.metric_by_column(metric.column_name) is metric
    with pytest.raises(KeyError):
        catalog.metric_by_column("nonexistent")
    with pytest.raises(KeyError):
        catalog.metric_by_column("Adjective Ratio")


def test_collisions_keep_the_package_contract_and_offer_explicit_lookup():
    t = tm.Text("O gato preto dorme.")
    p = tm.DefaultResourcePool()
    p.register("tagged_sentences", lambda _: [[("O", "ART"), ("gato", "N"),
                                               ("preto", "ADJ"), ("dorme", "V")]])
    assert tm.AdjectiveRatio is manual_print.AdjectiveRatio
    assert tm.AdjectiveRatio().value_for_text(t, p) == ["preto"]
    resolved = tm.nilc_metrics.metric_by_column("adjective_ratio")
    assert resolved.value_for_text(t, p) == .25
    with pytest.raises(KeyError):
        tm.no_palavras_metrics.metric_by_column("relative_clauses")


def test_custom_duplicate_raises_instead_of_resolving_by_import_order():
    category = tm.nilc_metrics.categories[0]
    catalog = base.MetricsSet([category, category])
    with pytest.raises(ValueError, match="ambiguous"):
        catalog.metric_by_column(category.metrics[0].column_name)
