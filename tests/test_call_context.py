"""The call-specific resources and options must reach every metric (#7)."""
from text_metrics import Category, MetricsSet, ResourcePool, Text, DefaultResourcePool
from text_metrics.metrics.basic_counts import Sentences
from text_metrics.metrics.logic_ops import LogicOperators, IfRatio


def test_direct_category_and_batch_use_identical_resources():
    pool = ResourcePool()
    pool.register("sentences", lambda t: t.raw_content.split("|"))
    t = Text("a|b|c")
    metric = Sentences()
    cat = Category([metric], name="custom")
    group = MetricsSet([cat])
    assert metric.value_for_text(t, pool) == 3
    assert cat.values_for_text(t, pool)["sentences"] == 3
    assert cat.values_for_texts([t], pool)[t]["sentences"] == 3
    assert group.values_for_text(t, pool)["custom"]["sentences"] == 3
    assert group.values_for_texts([t], pool)[t]["custom"]["sentences"] == 3


def test_logic_forwards_pool_and_ignore_pos():
    t = Text("Frase de controle.")
    pool = DefaultResourcePool()
    pool.register("tagged_sentences", lambda _: [[("se", "PROADJ"), ("vai", "V")]])
    category = LogicOperators()
    for option, expected in [(True, .5), (False, 0)]:
        assert IfRatio().value_for_text(t, pool, ignore_pos=option) == expected
        assert category.values_for_text(t, pool, ignore_pos=option)["if_ratio"] == expected
