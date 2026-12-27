"""Lexical boundaries for the Manual and ManualPrint discourse inventories."""
from collections import Counter
import re

from text_metrics.tools.tokenizers import senter


_UNITS = re.compile(r'\w+(?:-\w+)*|[^\w\s]|[\r\n]')


def _counts(text, inventory, case_sensitive=False):
    """Keep punctuation, line breaks and hyphenated forms as lexical barriers."""
    words = _UNITS.findall(text if case_sensitive else text.lower())
    patterns = {tuple(expression.split()): expression for expression in inventory}
    hits = Counter()
    for size in {len(key) for key in patterns}:
        for start in range(len(words) - size + 1):
            term = patterns.get(tuple(words[start:start + size]))
            if term is not None:
                hits[term] += 1
    return hits


def marker_types(text, inventory, case_sensitive=False):
    """Report each observed type once, in the order of the inventory."""
    hits = _counts(text, inventory, case_sensitive)
    return [term for term in dict.fromkeys(inventory) if term in hits]


def markers_per_sentence(text, pool, inventory):
    """Count occurrences. A pool supplied for FLAT only needs no remote calls."""
    if hasattr(pool, 'sentences'):
        total = len(pool.sentences(text))
    else:
        total = sum(len(senter.tokenize(p)) for p in text.paragraphs)
    if not total:
        return 0
    return sum(_counts(text.analysis_content, inventory).values()) / total
