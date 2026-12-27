"""The CECI APIs must agree without losing the original spelling."""
import pytest

from text_metrics.tools.syllable import CECISyllableSeparator


@pytest.mark.parametrize("word,n", [
    ("àquele", 3), ("Àquele", 3), ("ÀQUELE", 3), ("Àquela", 3),
    ("Àquilo", 3), ("Às", 1), ("Casa", 2), ("casas", 2),
])
def test_crasis_and_count_agree(word, n):
    c = CECISyllableSeparator()
    parts = c.separate(word)
    assert c.no_syllables(word) == len(parts) == n
    assert "".join(parts) == word
