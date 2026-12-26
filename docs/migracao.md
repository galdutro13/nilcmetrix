# Migração das colunas do NILC-Metrix

A [tabela completa](migracao-colunas.csv) relaciona as colunas numéricas do commit `5416e43` às novas posições. Os índices começam em 1 e excluem título e classe. A coluna `identificador` corresponde a `Metric.column_name`.

| Conjunto | Colunas antigas | Colunas atuais | Posições antigas de `content_density` | Posição atual |
| --- | ---: | ---: | --- | ---: |
| `nilc_metrics` | 201 | 200 | 52 e 121 | 52 |
| `no_palavras_metrics` | 153 | 152 | 52 e 93 | 52 |
| `all_metrics` | 200 | 199 | 51 e 120 | 51 |

A categoria `semantic_density` conserva a primeira ocorrência. Em `sentence_metrics` a única ocorrência continua em `guten`. As duas frequências mínimas gerais receberam nomes distintos das de conteúdo. Os identificadores numéricos das métricas permanecem estáveis.

Confira se as duas colunas antigas de densidade têm valores iguais antes de migrar uma matriz histórica. Se houver divergência, investigue a origem do arquivo. Selecione os identificadores únicos na ordem da tabela e confira o comprimento de cada linha. Modelos ajustados com as duas colunas exigem avaliação própria antes do uso com a nova matriz. Para reproduzir o esquema anterior, use o commit de referência.

## Resultados por texto

- `as_flat_dict()` usa os identificadores. Passe `use_names=True` para os nomes descritivos.
- Em lotes, os dicionários mantêm uma chave externa por texto. Se títulos se repetirem, informe um campo único em `text_key`. Uma chave ambígua produz `ValueError`.
- CSV, ARFF e matrizes preservam a ordem dos textos e admitem títulos repetidos. Para CSV e ARFF em lote, forneça o título e a classe, ou indique os nomes dos campos em `text_key` e `class_attr`.
- `as_array()` inclui todas as colunas numéricas, inclusive a primeira, ao analisar um texto ou um lote.
