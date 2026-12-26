"""Declared counts for the 48 columns requiring PALAVRAS. All input is synthetic."""
import json
from pathlib import Path

import pytest

import text_metrics as tm


CASES = json.loads(Path(__file__).with_name("flat_controls.json").read_text(encoding="utf8"))
METRICS = {m.column_name: m for c in tm.nilc_metrics.categories for m in c.metrics}


def test_all_flat_columns_are_covered():
    local = {m.column_name for c in tm.no_palavras_metrics.categories for m in c.metrics}
    keys = {name for case in CASES for name in case["expected"]}
    assert len(keys) == 48
    assert keys == METRICS.keys() - local


@pytest.mark.parametrize("case", CASES, ids=lambda case: case["name"])
@pytest.mark.parametrize("separator", [" ", "\t", "\u00a0"])
@pytest.mark.parametrize("extra_end", [True, False])
def test_flat_grammar_examples(case, separator, extra_end):
    annotated = "".join("<s>\n" + s + "\n$.\n</s>\n" for s in case["sentences"])
    flat = annotated.replace(" ", separator) + "</s>\n" * extra_end
    forms = (" ".join(line.split()[0] for line in s.splitlines()) for s in case["sentences"])
    t = tm.Text(". ".join(forms) + ".")
    pool = tm.DefaultResourcePool()
    pool.register("palavras_flat", lambda _: flat)
    if "tags" in case:
        pool.register("tagged_words", lambda _: case["tags"])
    for name, expected in case["expected"].items():
        result = METRICS[name].value_for_text(t, pool)
        assert result == pytest.approx(expected, abs=1e-10), name
