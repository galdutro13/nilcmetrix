#!/usr/bin/env python
#-*- encoding:utf-8 -*-

# WHEN_rules.py : Identify temporal expressions in the text

# This code is available under the MIT License.
# (c)2016 Alessandro Bokan Garay,
#         Deutsches Forschungszentrum für Künstliche Intelligenz (DFKI)

from __future__ import unicode_literals

import re

numbers = [
    'um(a)?', 'dois', 'duas', 'três', 'quatro', 'cinco', 'seis', 'sete',
    'oito', 'nove', 'dez', 'onze', 'doze', 'treze', 'quatorze', 'quinze',
    'dezesseis', 'dezessete', 'dezoito', 'dezenove'
]

cardinals = [
    'vinte', 'trinta', 'quarenta', 'cinquenta', 'sessenta', 'setenta',
    'oitenta', 'noventa', 'cem', 'cento'
]

days = [
    'segunda', 'terça', 'quarta', 'quinta', 'sexta', 'sábado', 'domingo'
]

months = [
    'janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho',
    'agosto', 'setembro', 'outubro', 'novembro', 'dezembro'
]

time = [
    'microssegundo', 'segundo', 'minuto', 'hora', 'dia', 'semana', 'mês',
    'ano', 'década', 'milênio', 'semestre', 'bimestre', 'trimestre',
    'época', 'tempo', 'set', 'etapa',
]

adverbs = [
    'hoje', 'amanhã', 'ontem', 'anteontem', 'tarde', 'madrugada', 'noite',
    'meia-noite', 'manhã',
]

demostratives = [
    r'em(\s(o|a)(s)?)?', 'de', 'na(s)?', 'no(s)?', 'este(s)?', 'esta(s)?',
    'esse(s)?', 'essa(s)?', 'nesse(s)?', 'nessa(s)?', 'neste(s)?',
    'nesta(s)?', 'desse(s)?', 'dessa(s)?', 'deste(s)?', 'desta(s)?',
    'aquele(s)?', 'aquela(s)?', 'naquele(s)?', 'naquela(s)?', 'daquele(s)?',
    'daquela(s)?', 'há', 'depois de', 'no dia', 'aos',
]

referencial_exp = [
    'anteriormente', 'antigamente', 'atualmente', 'correntemente',
    'futuramente', 'imediatamente', 'modernamente', 'posteriormente',
    'postumamente', 'precedentemente', 'presentemente', 'recentemente',
    'subseqüentemente', 'tardiamente', 'ulteriormente', 'ultimamente',
]

duration_exp = [
    'brevemente', 'eternamente', 'momentaneamente', 'provisoriamente',
    'temporariamente', 'instantaneamente', 'durante'
]

frequency_exp = [
    'diariamente', 'semanalmente', 'mensalmente', 'anualmente', 'raramente',
    'constantemente', 'bimestralmente', 'trimestralmente', 'permanentemente',
    'periodicamente', 'quinzenalmente', 'semestralmente',
    '(quo|co)tidianamente', 'eventualmente', 'habitualmente', 'regularmente',
    'reiteradamente', 'rotineiramente', 'usualmente', 'ocasionalmente',
    'freq(u|ü)entemente', 'amiúde', 'todos os dias', 'todas as noites',
    'com freq(u|ü)ência', 'todas as manhãs', 'todas as tardes',
    r'(várias|muitas|algumas|às|por)\svezes'
]

N = '|'.join(numbers)
C = '|'.join(cardinals)
D = '|'.join(days)
T = '|'.join(time)
M = '|'.join(months)
AT = '|'.join(adverbs)
PP = '|'.join(demostratives)
DE = '|'.join(duration_exp)
RE = '|'.join(referencial_exp)
FE = '|'.join(frequency_exp)
S = 'á|é|í|ó|ú|ã|õ|â|ê|ô|à|ü'


def filterTemporalExpressions(TEs):
    """Keep maximal occurrences, preserving repetitions and partial overlaps.

    Sort longer intervals first at a shared start. If the end advances,
    none of the preceding intervals can contain this occurrence.
    """
    retained = []
    rightmost = -1
    for phrase, start, end in sorted(TEs, key=lambda x: (x[1], -x[2], x[0])):
        if end > rightmost:
            retained.append((phrase, start, end))
            rightmost = end
    return retained


def removeWhiteSpaces(TEs):
    """Trim whitespace and return exact half-open offsets into the input."""
    for i, (phrase, start, end) in enumerate(TEs):
        left = len(phrase) - len(phrase.lstrip())
        trimmed = phrase.strip()
        TEs[i] = (trimmed, start + left, start + left + len(trimmed))
    return TEs


# ABSOLUTO (1–2), DURACAO (3–4), ENUNCIADO (5–9), HORA (10–11),
# INTERVALO (12–15), REFERENCIAL (16–18), FREQUENCIA (19).
# Check boundaries *inside* the regex so that longer alternatives can match.
_PATTERNS = (
    r'(^|\s)(de|em|até|desde|para)\s\d{4}',  # r1
    r'(^|\s)(em|até|desde)?(\s\d{1,2}\s(de))?\s(' + M + r')\s(de)\s\d{4}',  # r2
    r'(^|\s)((cerca|mais|menos)\s)?((de|há|durante|em|por)\s)?((((' + C + r')\se\s)?(' + N + r'))|(\d+))\s(' + T + r')(s|es)?(\se\s((((' + C + r')\se\s)?(' + N + r'))|(\d+))\s(' + T + ')(s|es))?',  # r3
    r'(^|\s)(' + DE + ')',  # r4
    r'(^|\s)((' + D + ')(s)?(-feira(s)?)|sábado(s)?|domingo(s)?)',  # r5
    r'(^|\s)(na\s(' + AT + r')\s)?(' + PP + r')\s(' + D + r')(s)?(-feira(s)?)?(\,?\s?\(?\d+\)?)?',  # r6
    r'(^|\s)((até(\sa)?|(a\spartir\s)?de)\s)?(' + AT + ')',  # r7
    r'(^|\s)(' + PP + r')\s((\w|' + S + r')+\s)?((' + T + ')|(' + AT + '))(s|es)?',  # r8
    r'(^|\s)(no\sdia|até|em|(a\spartir\s)?de|desde|(' + PP + r'))(\s\d{1,2}\s(de))?\s(' + M + r')(\s(de)\s\d{4})?',  # r9
    r'(^|\s)(desde\sas|por\svolta\sdas|até|até\sàs|às|aos)\s((\d{1,2}(h|\shoras)(\d{1,2}(m(in)?)?)?)|(\d{1,2}(m(in)?|\sminutos)))',  # r10
    r'(^|\s)\d{1,2}:\d{1,2}(\s(am|pm))?',  # r11
    r'(^|\s)(de|entre|desde)\s(' + M + r')\s(a|e|até)\s(' + M + r')(\sde\s\d{4})?',  # r12
    r'(^|\s)(de|entre|entre\sos\sdias|desde)\s(\d{1,2})\s(a|e|até)\s(\d{1,2})(\sde\s(' + M + '))',  # r13
    r'(^|\s)(entre)\s(as)\s(\d{1,2}(h(\d{1,2}(m)?)?)?)\s(e)\s(as)\s(\d{1,2}(h(\d{1,2}(m)?)?)?)',  # r14
    r'(^|\s)(entre\s)?\d{4}(-|\s(a|e)\s)\d{4}',  # r15
    r'(^|\s)\d{1,2}(/|\.)\d{1,2}(/|\.)(\d{4}|\d{1,2})',  # r16
    r'(^|\s)\d{4}-\d{1,2}-\d{1,2}',  # r17
    r'(^|\s)(' + RE + ')',  # r18
    r'(^|\s)(' + FE + ')',  # r19
)
_RULES = tuple(re.compile(r'(?:' + rule + r')(?!\w)', re.IGNORECASE)
               for rule in _PATTERNS)


def getTemporalExpressions(s):
    """Return (lowercase expression, start, end) with offsets in the original."""
    matches = []
    for number, rule in enumerate(_RULES, start=1):
        for match in rule.finditer(s):
            start, end = match.span()
            if number == 9 and s[start - 4:start].lower() == 'rio ':
                continue
            matches.append((match.group(), start, end))
    candidates = [(phrase.lower(), start, end)
                  for phrase, start, end in removeWhiteSpaces(matches)]
    return filterTemporalExpressions(candidates)
