"""Projection and iterator invariants (#15, #47)."""
from types import SimpleNamespace

import numpy as np
import pytest

from text_metrics import DefaultResourcePool, Text
from text_metrics.metrics.lsa import compute_lsa_spans
from text_metrics.tools.lsa import LsaSpace


class Axes(LsaSpace):
    def __init__(self, n):
        self._vector_cache = {}
        self._n = n
        self._lsa_model = dict(zip(("azul", "verde", "zero"),
                                   (np.eye(n)[0], np.eye(n)[1], np.zeros(n))))

    @property
    def num_topics(self):
        return self._n


def test_iterator_as_first_call_cannot_poison_cache():
    model = Axes(3)
    tokens = ["azul", "de", "verde"]
    expected = [.5, .5, 0]
    np.testing.assert_array_equal(model.get_vector(iter(tokens)), expected)
    np.testing.assert_array_equal(model.get_vector(tokens), expected)
    assert model.compute_similarity(model.get_vector(tokens), expected) == pytest.approx(1)
    np.testing.assert_array_equal(model.get_vector(iter(["de"])), np.zeros(3))


@pytest.mark.parametrize("size", [2, 3, 4, 5])
def test_projection_retains_first_direction_at_dimension_boundary(size):
    model = Axes(3)
    tokens = [["azul"]] + [["verde"]] * (size - 1) + [["azul"]]
    p = SimpleNamespace(lsa_space=lambda: model, tokens=lambda _: tokens)
    spans = compute_lsa_spans(Text("controle"), p)
    # Projecting e2 onto e1 gives zero. Every subsequent vector is in the span.
    np.testing.assert_allclose(spans, [0] + [1] * (size - 1), atol=1e-12)


def test_span_for_zero_and_singular_histories():
    p = DefaultResourcePool()
    p.register("tokens", lambda _: [["zero"], ["zero"], ["azul"], ["zero"]])
    p.register("lsa_space", lambda: Axes(3), pinned=True)
    np.testing.assert_array_equal(compute_lsa_spans(Text("controle"), p), [0, 0, 0])
