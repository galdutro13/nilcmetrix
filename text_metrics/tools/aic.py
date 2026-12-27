from __future__ import unicode_literals, print_function, division
from text_metrics.conf import config
import codecs


def simple_words():
    with codecs.open(config['SIMPLE_WORDS'], encoding='utf-8') as fp:
        return [line.split(',')[0].strip() for line in fp.readlines()]


def in_biderman(inventory, form, lemma, accept_form=False):
    """Test lower-case entries normally and preserve capitalized homographs."""
    lower = form.lower()
    if accept_form and (lower in inventory or form in inventory):
        return True
    if not lemma:
        return False
    return lemma.lower() in inventory or (form in inventory and lemma.lower() == lower)


def discourse_markers():
    with codecs.open(config['DISCOURSE_MARKERS'], encoding='utf-8') as fp:
        return [line.strip() for line in fp.readlines()]


def ambiguous_discourse_markers():
    with codecs.open(config['AMBIGUOUS_DISCOURSE_MARKERS'], encoding='utf-8') as fp:
        return[line.strip() for line in fp.readlines()]


def simple_occurrences(text, pool, verbs_only=False):
    """Match one contextual lemma per eligible token in the inspection APIs."""
    from text_metrics.tools.stemmers import contextual_lemma

    tags = pool.pos_tagger().tagset
    inventory, stemmer = set(pool.simple_words()), pool.stemmer()
    selected = []
    total = 0
    for token in pool.tagged_words(text):
        if verbs_only:
            eligible = (tags.is_verb(token) or tags.is_auxiliary_verb(token)
                        or tags.is_participle(token))
        else:
            eligible = tags.is_content_word(token)
        if eligible:
            total += 1
            word, pos = token
            if in_biderman(inventory, word, contextual_lemma(stemmer, word, pos)):
                selected.append(word)
    return selected, total
