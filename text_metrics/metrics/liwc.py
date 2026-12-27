# -*- coding: utf-8 -*-
# Coh-Metrix-Dementia - Automatic text analysis and classification for dementia.
# Copyright (C) 2014  Andre Luiz Verucci da Cunha
#
# This program is free software: you can redistribute it and/or modify it
# under the terms of the GNU General Public License as published by the Free
# Software Foundation, either version 3 of the License, or (at your option)
# any later version.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or
# FITNESS FOR A PARTICULAR PURPOSE.  See the GNU General Public License for
# more details.
#
# You should have received a copy of the GNU General Public License along with
# this program.  If not, see <http://www.gnu.org/licenses/>.

from __future__ import unicode_literals, print_function, division
from text_metrics import base
from text_metrics.resource_pool import rp as default_rp
from functools import lru_cache
import re

from text_metrics.tools.liwc import LETTER_SUFFIX


@lru_cache(maxsize=8)
def _dictionary_index(patterns):
    """Index dictionary literals and prefixes. Keep other regexes for custom lists."""
    exact, prefixes, other = set(), set(), []
    for pattern in patterns:
        wildcard = pattern.endswith(LETTER_SUFFIX)
        stem = pattern[:-len(LETTER_SUFFIX)] if wildcard else pattern
        stem = stem.replace(r"\-", "-")
        if re.fullmatch(r"[\w-]+", stem):
            (prefixes if wildcard else exact).add(stem.lower())
        else:
            other.append(re.compile(pattern, re.IGNORECASE))
    return exact, prefixes, sorted({len(p) for p in prefixes}), other


def count_regex_matches(strings, regexes):
    """Count each token at most once per category, always as a whole word."""
    exact, prefixes, lengths, other = _dictionary_index(tuple(regexes))

    def matches(token):
        word = token.lower()
        if word in exact:
            return True
        for size in lengths:
            if size > len(word):
                break
            if word[:size] in prefixes and (size == len(word) or word[size:].isalpha()):
                return True
        return any(pattern.fullmatch(token) for pattern in other)

    return sum(matches(word) for word in strings)


class PositiveWords(base.Metric):
    """
        **Nome da Métrica**: positive_words

        **Interpretação**: não está clara a relação entre a métrica e a complexidade textual

        **Descrição da métrica**: Proporção de palavras com polaridade positiva em relação a todas as palavras do texto

        **Definição dos termos que aparecem na descrição da métrica**: polaridade positiva é uma característica
        psicolinguística das palavras de conteúdo

        **Forma de cálculo da métrica**: identificam-se todas as palavras do texto que estão na lista de palavras com
        polaridade positiva no dicionário do LIWC; calcula-se a quantidade dessas palavras e divide-se o resultado pela
        quantidade de palavras do texto.

        **Recursos de PLN utilizados durante o cálculo**: lista de palavras positivas do dicionário LIWC

        **Limitações da métrica**: a consulta ignora a caixa e conta uma ocorrência por palavra e
        categoria. O curinga cobre letras, incluindo as acentuadas. A pontuação fica fora do cálculo.

        **Crítica**: como apenas palavras de conteúdo possuem polaridade, deveria haver uma pré-seleção das palavras
        de conteúdo antes de consultar a lista de palavras positivas. A divisão do resultado deveria ser pela quantidade
        de palavras de conteúdo.

        **Projeto**: Coh-Metrix-Dementia

        **Teste**: Embora o celular seja lento, sua bateria é muito boa.

        **Contagens**: 10 palavras, 2 palavras de polaridade positiva (muito e boa),

        **Resultado Esperado**: 0,20

        **Resultado Obtido**: 0,20

        **Status**: correto
    """

    name = 'Ratio of Positive Words of LIWC Dictionary'
    column_name = 'positive_words'

    def value_for_text(self, t, rp=default_rp):
        pos = rp.positive_words()
        words = rp.all_words(t)
        return count_regex_matches(words, pos) / len(words) if words else 0


class NegativeWords(base.Metric):
    """
        **Nome da Métrica**: negative_words

        **Interpretação**: não está clara a relação entre a métrica e a complexidade textual

        **Descrição da métrica**: Proporção de palavras com polaridade negativa em relação a todas as palavras do texto

        **Definição dos termos que aparecem na descrição da métrica**: polaridade negativa é uma característica
        psicolinguística das palavras de conteúdo

        **Forma de cálculo da métrica**: identificam-se todas as palavras do texto que estão na lista de palavras com
        polaridade negativa do dicionário do LIWC; calcula-se a quantidade dessas palavras e divide-se o resultado pela
        quantidade de palavras do texto.

        **Recursos de PLN utilizados durante o cálculo**: lista de palavras negativas do dicionário LIWC

        **Limitações da métrica**: a consulta ignora a caixa e conta uma ocorrência por palavra e
        categoria. O curinga cobre letras, incluindo as acentuadas. A pontuação fica fora do cálculo.

        **Crítica**: como apenas palavras de conteúdo possuem polaridade, deveria haver uma pré-seleção das palavras de
        conteúdo antes de consultar a lista de palavras negativas. A divisão do resultado deveria ser pela quantidade
        de palavras de conteúdo.

        **Projeto**: Coh-Metrix-Dementia

        **Teste**: Embora o celular seja lento, sua bateria é muito boa.

        **Contagens**: 10 palavras, 1 palavra de polaridade negativa (lento),

        **Resultado Esperado**: 0,10

        **Resultado Obtido**: 0,10

        **Status**: correto
    """

    name = 'Ratio of Negative Words of LIWC Dictionary'
    column_name = 'negative_words'

    def value_for_text(self, t, rp=default_rp):
        neg = rp.negative_words()
        words = rp.all_words(t)
        return count_regex_matches(words, neg) / len(words) if words else 0


class LIWC(base.Category):
    name = 'LIWC'
    table_name = 'liwc'

    def __init__(self):
        super(LIWC, self).__init__()
        self._set_metrics_from_module(__name__)
        self.metrics.sort(key=lambda m: m.name)
