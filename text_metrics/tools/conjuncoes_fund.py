from __future__ import unicode_literals, print_function, division
from text_metrics.conf import config
import codecs
from nltk import ngrams



def _read_inventory(path):
    with codecs.open(path, encoding='utf-8-sig') as fp:
        return list(dict.fromkeys(s.strip().lower() for s in fp if s.strip()))


def conjuncoes_fund1():
    return _read_inventory(config['CONJUNCOES_FUND1'])


def conjuncoes_fund2():
    return _read_inventory(config['CONJUNCOES_FUND2'])


def conjunction_matches(sentences, inventory):
    """Yield each distinct matching tuple at each start within one sentence."""
    groups = {}
    for entry in inventory:
        tokens = tuple(entry.split())
        if tokens:
            groups.setdefault(len(tokens), set()).add(tokens)
    for sentence in sentences:
        words = [word.lower() for word in sentence]
        for size, patterns in groups.items():
            for window in ngrams(words, size):
                if window in patterns:
                    yield window
