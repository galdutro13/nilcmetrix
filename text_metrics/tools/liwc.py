from __future__ import unicode_literals, print_function, division
from text_metrics.conf import config
import codecs
import re


LETTER_SUFFIX = r"[^\W\d_]*"


def _read_liwc_dictionary(filename):
    """
    Read a LIWC dictionary, returning the list of patterns.

    This takes care of fixing the `*` wildcards, which should be interpreted as
    zero or more letters, including the accented letters of Portuguese.

    :param filename: LIWC dictionary file name.
    :return: List of regexes to match.
    """
    with codecs.open(filename, encoding='utf-8') as fp:
        return [re.escape(line.strip()).replace(r"\*", LETTER_SUFFIX)
                for line in fp if line.strip()]

def positive_words():
    return _read_liwc_dictionary(config['LIWC_POS'])

def negative_words():
    return _read_liwc_dictionary(config['LIWC_NEG'])
