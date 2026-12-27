"""Read the fields of PALAVRAS FLAT (one analysis per line).

See https://www.edu.visl.dk/visl/pt/info/portsymbol.html for word classes,
morphology, secondary tags, and directed syntactic roles.
"""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from functools import lru_cache
import logging
import re
from typing import NamedTuple


_log = logging.getLogger(__name__)
_WORD = re.compile(r'(\S+)\s+\[([^\]]*)\]\s+(.*)')
_FIELD = re.compile(r'<[^<>]*>|\S+')
_SPLIT = re.compile(r'</?s>')
_UNITS = re.compile(r'\w+|[^\w\s]')
_TENSES = (
    ('PR', 'IND'), ('IMPF', 'IND'), ('PS', 'IND'), ('MQP', 'IND'),
    ('FUT', 'IND'), ('COND',), ('PR', 'SUBJ'), ('IMPF', 'SUBJ'),
    ('FUT', 'SUBJ'), ('IMP',),
)


class Token(NamedTuple):
    form: str
    lemma: str
    pos: str
    features: frozenset
    secondary: frozenset
    roles: frozenset

    @property
    def is_clause(self):
        return self.pos == 'V' and 'aux' not in self.secondary

    @property
    def is_adjunct(self):
        return bool(self.roles.intersection(('ADVL>', '<ADVL', 'ADVL')))

    @property
    def nonfinite_clause(self):
        return (self.pos == 'V' and 'mv' in self.secondary
                and bool(self.features.intersection(('INF', 'PCP', 'GER')))
                and not any('ICL-AUX' in role for role in self.roles))

    def has_form(self, *tags):
        return self.pos == 'V' and self.features.issuperset(tags)


def _token(line):
    if line.startswith('$'):
        return Token(line[1:].split()[0] if line[1:].strip() else '$', '', '',
                     frozenset(), frozenset(), frozenset())
    match = _WORD.fullmatch(line)
    if not match:
        return None
    form, lemma, analysis = match.groups()
    fields, secondary, roles = [], set(), set()
    for part in _FIELD.findall(analysis):
        if part.startswith('@'):
            roles.add(part[1:].lstrip('#'))
        elif part.startswith('<') and part.endswith('>'):
            secondary.add(' '.join(part[1:-1].split()))
        else:
            fields.append(part)
    if fields:
        return Token(form, lemma, fields[0], frozenset(fields[1:]),
                     frozenset(secondary), frozenset(roles))


class Analysis(NamedTuple):
    sentences: tuple
    words: tuple
    verbs: tuple
    clauses: int

    def sentence_sizes(self):
        return [sum(token.is_clause for token in sentence) for sentence in self.sentences]

    def participles_after_auxiliary(self, lemma=None):
        for sentence in self.sentences:
            for left, right in zip(sentence, sentence[1:]):
                if (left.pos == 'V' and 'aux' in left.secondary and right.has_form('PCP')
                        and (lemma is None or left.lemma == lemma)):
                    yield left, right

    def possessive_ratio(self, person):
        labels = [label for w in self.words for label in w.secondary
                  if re.fullmatch(r'poss [123][SP]', label)]
        return ratio(sum(label[5] == str(person) for label in labels), len(labels))

    def tenses(self):
        return [sum(v.has_form(*tags) for v in self.verbs) for tags in _TENSES]

    def tense_ratio(self, index):
        counts = self.tenses()
        return ratio(counts[index], sum(counts))

    def directed_clauses(self, before, after):
        """Count a directed role once per nearest main verb in its sentence."""
        total = 0
        for sentence in self.sentences:
            heads = [i for i, word in enumerate(sentence) if word.is_clause]
            selected = set()
            for i, word in enumerate(sentence):
                if before in word.roles:
                    right = bisect_right(heads, i)
                    if right < len(heads):
                        selected.add(heads[right])
                if after in word.roles:
                    left = bisect_left(heads, i) - 1
                    if left >= 0:
                        selected.add(heads[left])
            total += len(selected)
        return total


@lru_cache(maxsize=1)
def read(flat):
    """Parse the last FLAT response once across metrics, retaining no history."""
    sentences, words = [], []
    for fragment in _SPLIT.split(flat):
        sentence = tuple(filter(None, (_token(line.strip()) for line in fragment.splitlines())))
        if sentence:
            sentences.append(sentence)
            words.extend(word for word in sentence if word.pos)
    verbs = tuple(word for word in words if word.pos == 'V')
    return Analysis(tuple(sentences), tuple(words), verbs, sum(word.is_clause for word in verbs))


def ratio(count, total):
    return count / total if total else 0


def _alignment(text, words):
    """Use only positions shared by left-to-right and right-to-left alignments."""
    # Align whole words, including the components of forms joined by "=".
    units = list(_UNITS.finditer(text))
    keys = [x.group().lower() for x in units]
    index = defaultdict(list)
    for i, key in enumerate(keys):
        index[key].append(i)
    forms = [_UNITS.findall(w.form.replace('=', ' ').lower()) for w in words]

    def align(reverse):
        bound = len(keys) if reverse else 0
        for k in (reversed(range(len(forms))) if reverse else range(len(forms))):
            form = forms[k]
            if not form:
                continue
            options = index[form[0]]
            if reverse:
                stop = bisect_right(options, bound - len(form))
                indices = range(stop - 1, -1, -1)
            else:
                indices = range(bisect_left(options, bound), len(options))
            for i in indices:
                start = options[i]
                end = start + len(form)
                if keys[start:end] == form:
                    bound = start if reverse else end
                    yield k, (units[start].start(), units[end - 1].end())
                    break

    left, right = dict(align(False)), dict(align(True))
    return {k: span for k, span in left.items() if right.get(k) == span}


def temporal_ratio(text, flat, expressions):
    """Count only ADVL heads whose surface lies inside a temporal occurrence."""
    words = read(flat).words
    heads = [k for k, token in enumerate(words) if token.is_adjunct]
    if not heads:
        return 0
    aligned = _alignment(text, words)
    spans = set()
    for item in expressions:
        if isinstance(item, str):
            # Older custom pools may supply names without offsets. Require uniqueness.
            matches = list(re.finditer(r'(?<!\w)' + re.escape(item) + r'(?!\w)', text, re.I))
            if len(matches) == 1:
                spans.add(matches[0].span())
            else:
                _log.warning('ADVL: temporal form has no unique position')
        else:
            expression, start, end = item
            if text[start:end].lower() == expression.lower():
                spans.add((start, end))
            else:
                _log.warning('ADVL: invalid temporal offset')
    unknown = sum(k not in aligned for k in heads)
    if unknown:
        _log.warning('ADVL: %d head(s) without unambiguous alignment', unknown)
    hits = set()
    linked = set()
    for k in heads:
        if k in aligned:
            a, b = aligned[k]
            for start, end in spans:
                if start <= a and b <= end:
                    hits.add(k)
                    linked.add((start, end))
    if len(linked) != len(spans):
        _log.info('ADVL: %d temporal occurrence(s) without an aligned head', len(spans - linked))
    return len(hits) / len(heads)



def discourse_voices(data):
    """Yield at most one attribution per position, in FLAT order."""
    for sentence in data.sentences:
        for i, word in enumerate(sentence):
            if not word.pos:
                continue
            form = word.form.lower()
            following = sentence[i + 1] if i + 1 < len(sentence) else None
            next_form = following.form.lower() if following and following.pos else ''
            if word.lemma.lower() == 'segundo' and 'com' in word.secondary:
                yield 'segundo'
            elif form == 'de=acordo' or (form == 'de' and next_form == 'acordo'):
                yield 'de acordo'
            elif word.pos == 'V' and form in ('afirma', 'afirmam', 'disseram'):
                yield form
            elif word.pos == 'V' and form in ('diz', 'disse') and next_form == 'que':
                yield form + ' que'
