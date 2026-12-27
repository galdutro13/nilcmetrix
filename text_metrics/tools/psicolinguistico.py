from __future__ import unicode_literals, print_function, division
from text_metrics.conf import config

def _scale(value):
    """Constrain regression predictions to the documented seven-point scale."""
    score = float(value)
    return min(max(score, 1.0), 7.0)


def load_psicolinguistico():
    with open(config['PSICOLINGUISTICO'], 'r', encoding="utf-8") as fp:
        lines = fp.read().splitlines()[1:]
    lines = [i.split(',') for i in lines]
    dic = {}
    for i in lines:
        dic[i[0]] = dict()
        dic[i[0]]['concretude'] = _scale(i[3])
        dic[i[0]]['familiaridade'] = _scale(i[4])
        dic[i[0]]['imageabilidade'] = _scale(i[5])
        dic[i[0]]['idade_aquisicao'] = _scale(i[6])
    return dic
