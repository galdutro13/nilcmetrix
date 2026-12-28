# Como conferir a auditoria

[Ambiente](ambiente.md) · [Hashes dos recursos](recursos.csv) · [Controles por issue](../README.md) · [Painéis e revisões intermediárias](paineis.md)

## Conferência offline

Na raiz desta auditoria, confira os arquivos com `shasum -a 256 -c SHA256SUMS`. Para recalcular os totais dos quatro painéis, execute o bloco abaixo com Python 3 nessa mesma pasta. Não é necessário carregar modelos.

```python
from pathlib import Path
from csv import DictReader
from collections import Counter

def linhas(nome):
    with (Path('resultados') / (nome + '.csv')).open(encoding='utf8') as f:
        return list(DictReader(f))

r = linhas('sensibilidade')
assert len(r) == 5472
for teste in ('NFD', 'CR', 'repetido'):
    print(teste, Counter(x['efeito'] for x in r if x['controle'] == teste))
for versao in ('A', 'B'):
    print(versao, sum(float(x['erro absoluto ' + versao]) > .01 for x in linhas('projecoes')))
    print(versao, sum(float(x[versao]) > 1 for x in linhas('conjuncoes')))
    print(versao, sum(x[versao] != x['controle'] for x in linhas('lemas')))
```

## Repetição com os recursos externos

1. Extraia cada árvore com `git archive` em uma pasta independente. Use o SHA completo de A ou B indicado no [índice](../README.md). Instale as dependências e os recursos do projeto conforme a documentação de cada revisão. Para os controles pareados, use o mesmo IDD3 português da revisão B. Restaure a base de testes em PostgreSQL local e confira a tabela delaf_words.
2. Guarde o bloco abaixo como `runtime.py` fora da árvore. Adicione a pasta dele e a raiz da árvore ao PYTHONPATH, aponte R para os recursos, NILC_DB_PORT para a porta de teste e NLTK_DATA para o Punkt e os recursos do MaltParser. Configure D como uma pasta externa de resultados, com nomes irmãos `original` e `corrigida`. Use um único fluxo por biblioteca numérica.
3. A partir da raiz da árvore, execute o bloco Python da respectiva versão com `python -B` em um processo novo. Use PYTHONHASHSEED=1 para os exemplos e repita a #103 com 1 a 6. As linhas de pausa em #93, #94 e #108 dependem da revisão. Em #89 e #115 a saída inclui também as linhas identificadas pelo número no controle complementar. Em #100 rode o contraste nas duas árvores antes da união e salve a saída em `D/contraste.txt` de cada uma. A família 1 é a de conjunções fáceis e a 2 a das difíceis. A posição foi numerada a partir de 1, seguindo a união ordenada de cada família. Apenas exemplos discutidos são identificados nominalmente.
4. Compare os resultados com os blocos de saída e as tabelas. Verifique as 152 chaves comuns, os 38 termos em pares ordenados distintos e os lemas com candidato único por classe. Para localizar as transições, use o bloco de revisões intermediárias nos commits listados e a prova da #111 em 2ee5dfc e 83e03e5. Repita a grade da #96 em ae4e2a1. Os tempos e carimbos de data podem variar.

## Ajustes de comparação

Foram 40 execuções iniciais por versão, incluindo cinco sementes adicionais. Todas terminaram em B. Em A, 28 terminaram e 12 exigiram controles adicionais. São as issues 86, 88, 94, 100, 102, 106, 108, 110, 114, 115, 117 e 118. A busca por coluna em A usa o registro M. Para entradas simples foi usado raw_content quando analysis_content não existia. Na #115 foram consultados os parágrafos efetivos. Na #110 foi comparada a saída pública, pois A não tinha occurrences. Em #117 e #118 os erros da categoria estão documentados junto à alternativa comparável. A ausência de uma API não foi tomada como prova de ausência do defeito.

## Adaptador de ambiente

```python
"""Conecta os ensaios à cópia da revisão, a recursos locais e a uma base de testes."""
import os,sys
from pathlib import Path
D=Path(os.environ.get('D',Path(__file__).resolve().parents[1])).resolve()
os.environ['D']=str(D)
E=Path(os.environ.get('E',D)).resolve()
R=Path(os.environ.get('R','/opt/text_metrics/tools')).resolve()
sys.path.insert(0,str(Path.cwd()))
for p in ('registros','logs','temporario','temporario/nl','temporario/arff','temporario/empty'):
    (D/p).mkdir(parents=True,exist_ok=True)
os.environ['NLTK_DATA']=str(D/'temporario/nl')+os.pathsep+os.environ.get('NLTK_DATA','')
import text_metrics as tm
from text_metrics import Text, rp, config, database
for k,v in list(config.items()):
    if isinstance(v,str) and v.startswith('/opt/text_metrics/tools/'):
        config[k]=v.replace('/opt/text_metrics/tools/',str(R)+'/')
database.DEFAULT_OPTIONS.update(host='127.0.0.1',port=os.environ.get('NILC_DB_PORT','5432'))
config.update(CALL_PALAVRAS_TREE='offline:',CALL_PALAVRAS_FLAT='offline:',FLAT_TREES=str(D/'temporario/empty'))
M={m.column_name:m for c in tm.nilc_metrics.categories for m in c.metrics}
```
