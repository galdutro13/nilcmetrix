"""The projection must not lose a direction through cancellation (#83)."""
from math import sqrt
from types import SimpleNamespace

import numpy as np
import pytest

from text_metrics import Text
from text_metrics.metrics.lsa import LsaSpanMean, LsaSpanStd, compute_lsa_spans


@pytest.mark.parametrize("dtype", [np.float32, np.float64])
@pytest.mark.parametrize("height, expected", [(0, 1.0), (1, sqrt(2 / 3))])
def test_projection_of_almost_dependent_vectors(dtype, height, expected):
    # The two vectors span z=0. The exact projection is (1, -1, 0).
    # Its first coefficient is 2**24 + 1, not representable in float32.
    vectors = {
        "azul": np.array([1, 1, 0], dtype=dtype),
        "verde": np.array([1, 1 + 2**-23, 0], dtype=dtype),
        "rosa": np.array([1, -1, height], dtype=dtype),
    }
    space = SimpleNamespace(num_topics=3, get_vector=lambda s: vectors[s[0]])
    tokens = [["azul"], ["verde"], ["rosa"]]
    pool = SimpleNamespace(lsa_space=lambda: space, tokens=lambda _: tokens)
    text = Text("controle")
    spans = compute_lsa_spans(text, pool)
    assert spans[-1] == pytest.approx(expected, abs=1e-8)
    pool.lsa_spans = lambda _: spans
    # The first projection has cosine 1 to the precision of the public API.
    assert LsaSpanMean().value_for_text(text, pool) == round((1 + expected) / 2, 5)
    assert LsaSpanStd().value_for_text(text, pool) == round((1 - expected) / 2, 5)
    assert all(v.dtype == dtype for v in vectors.values())
