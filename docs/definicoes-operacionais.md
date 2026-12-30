# Definições operacionais para comparação com 5416e43

Os resultados dependem da versão do código, dos léxicos, das etiquetas emitidas e do texto de entrada. Para reproduzir a série histórica, use a revisão que a produziu. As regras abaixo identificam as decisões adotadas para esta série. A [migração de colunas](migracao.md) trata da leitura de arquivos antigos.

## Entrada e unidade de observação

Em texto simples, a limpeza de marcações remove os campos de metadados `title`, `subtitle` e `url` e o marcador literal `[...]`. Siglas entre colchetes e sinais relacionais integram o texto. O tratamento do XML de fala é explícito. Quando existe revisão, as medidas gerais usam essa versão. As medidas de fala que requerem a transcrição bruta usam a entrada bruta.

O sentenciador português estabelece as fronteiras. O tokenizador recebe uma sentença por chamada, com `preserve_line=True`. Em proporções por sentença de conteúdo, substantivos, verbos, adjetivos, advérbios e pronomes, o denominador é o número de palavras da sentença, excluída a pontuação. Uma sentença com palavras e sem itens da classe contribui com zero. Uma sentença sem palavras fica de fora. Mínimo, máximo e desvio populacional valem zero se nenhuma sentença puder ser usada.

## Consultas lexicais

O desempate no DELAF segue a ordem binária de lema e classe, seguida de morfologia quando disponível ou de tempo e pessoa na tabela de verbos. A consulta por classe tenta primeiro a classe pedida. O lematizador recorre à busca geral quando ela não produz análise. O retorno continua ausente se a forma não estiver no léxico.

| Etiqueta contextual | Classe preferida nas buscas antes sem filtro |
| --- | --- |
| N | N |
| NPROP | N+Pr |
| V, VAUX, PCP | V |
| ADJ | A |
| ADV, PREP+ADV | ADV |
| Outras | Busca geral |

A preferência se aplica a Dale-Chall, à proporção de palavras simples e à sobreposição de radicais. As métricas que já pediam uma classe específica continuam a fazê-lo. A classe não resolve toda homografia e o desempate lexical assegura reprodutibilidade, sem garantir a leitura correta em contexto.

- **Biderman**. O [Dale-Chall V1-O](#dale-chall-v1-o) consulta a forma e o lema contextual com equivalências ortográficas locais. Em `simple_word_ratio`, apenas o lema das palavras de conteúdo é elegível. Para entradas comuns, admite-se a consulta em minúsculas. Uma entrada com maiúscula exige a grafia da lista. No teste por lema, a própria forma também deve reproduzir esse lema, ignorando a caixa. Assim, “Natal” não torna “terra natal” uma correspondência.
- **LIWC**. Contam-se palavras inteiras, no máximo uma vez por categoria e posição. Numerador e denominador usam todas as palavras sem pontuação, conforme a população descrita por [Leal e colaboradores, seção 3.12](https://arxiv.org/pdf/2201.03445#page=8). A caixa é ignorada. O curinga final admite zero ou mais letras, inclusive acentuadas. A soma de categorias diferentes não precisa ser uma partição.
- **TeP**. A ambiguidade por classe divide o número de sentidos pela quantidade de tokens elegíveis da classe. Uma palavra sem lema ou sem sentido acrescenta zero ao numerador. A média agregada considera somente ocorrências com ao menos um sentido registrado. Em ambas as regras a saída sem denominador é zero.
- **Predições psicolinguísticas**. Antes dos cálculos, valores abaixo de 1 recebem 1 e acima de 7 recebem 7. As quatro classes são [1, 2,5), [2,5, 4), [4, 5,5) e [5,5, 7]. A limitação é uma política desta versão para preservar a escala e a cobertura. [Santos e colaboradores, seção 3.1](https://arxiv.org/pdf/1705.07008#page=4) descrevem a escala de treinamento.
- **Frequências**. No banco, vence o menor identificador para cada chave tanto no lote como na consulta individual. As contagens concorrentes não têm prova de disjunção. Na tabela brWaC, todas as linhas pertencem à massa documentada do corpus. As frequências de uma chave normalizada são somadas antes da transformação logarítmica.

### Dale-Chall V1-O

A coluna `dalechall_adapted` conserva o nome, o tipo e a fórmula. A [V1](https://github.com/galdutro13/nilcmetrix/blob/784e77d56389a15a6d0a7e3a4c9af395feaf4b8b/text_metrics/metrics/guten.py#L5052-L5069) reconhece uma palavra se a forma ou o lema contextual consta da lista de Biderman. A **V1-O** aceita também as grafias atuais de [24 entradas históricas](../text_metrics/metrics/guten.py) definidas em `DaleChall._SPELLING_ALIASES`. Cada equivalência exige que a entrada histórica esteja presente, com a grafia exata, no inventário carregado.

Por exemplo, “idéia” permite reconhecer “ideia” pela forma. Se o lema de “frequentavam” for “frequentar”, a entrada “freqüentar” permite reconhecer a ocorrência pelo lema. As grafias antigas continuam válidas. A regra preserva acentos fora da tabela e mantém as contrações inteiras, sem consultar “em” e “o” para reconhecer “no”. A lista compartilhada e as métricas de palavras e verbos simples continuam com a consulta anterior.

Para N palavras sem pontuação, U desconhecidas e S sentenças, cada ocorrência contribui no máximo uma vez para U. O índice é `0,1579 × P + 0,0496 × N / S`, com `P = 100 × U / N`. Somam-se 3,6365 pontos somente quando P ultrapassa 5%. Sem palavras, o resultado é zero. Uma única equivalência pode retirar o acréscimo se P cair para 5% ou menos.

A [validação computacional da #122](https://github.com/galdutro13/nilcmetrix/issues/122#issuecomment-8165159750) encontrou 765 reconhecimentos adicionais em 808.702 ocorrências escolares. A correlação com a escolaridade caiu de 0,5238 para 0,5208, dentro da margem de não inferioridade. A familiaridade dos leitores não foi medida diretamente. Para comparar séries, registre a variante, a revisão e o inventário usado. Recalcule os textos com uma única variante antes de agrupar resultados de V1 e V1-O.

## Pronomes, anáforas e similaridade

- **Oblíquos**. O denominador reúne os pronomes reconhecidos pelo etiquetador e uma ocorrência por clítico ligado com evidência verbal. O numerador reúne esses clíticos e os oblíquos separados com etiqueta PROPESS. Para ele, ela, eles, elas, nós e vós, exige-se PREP imediatamente anterior na mesma sentença. Para os ligados, a etiqueta do token deve ser V, VAUX ou PCP, ou a parte antes do último hífen deve possuir análise V no DELAF. O método é local. Pode perder mesóclises e não resolve as funções de “se”.
- **Anáforas**. O grau indicado pelos prefixos D e A do DELAF não altera gênero e número. “Naquilo” segue “aquilo”. “Tal” e “tais” admitem os dois gêneros com concordância de número. A busca considera as oito combinações flexionadas de artigo definido seguido de “mesmo” ou “próprio” dentro da sentença. Inclui “a mesma rua”, mesmo com uso adjetivo. O valor mede a quantidade média de candidatos por pronome e pode ultrapassar 1.
- **LSA**. A média e o desvio populacional de similaridade entre todas as sentenças usam os mesmos n(n−1)/2 pares não ordenados do documento. A saída vale zero sem pares. As medidas de adjacência mantêm suas populações próprias. No cálculo do espaço gerado pelo histórico, todas as direções são preservadas no limite exato de 300 sentenças anteriores no modelo distribuído. A solução de mínimos quadrados, a recomposição da projeção e o cosseno do *span* usam precisão dupla para reduzir o erro de cancelamento em históricos quase linearmente dependentes. Os vetores armazenados no modelo permanecem inalterados.

## Métricas condicionadas ao PALAVRAS

A leitura de FLAT separa forma, lema, classe, morfologia, marcas secundárias e funções. A [tabela do PALAVRAS](https://www.edu.visl.dk/visl/pt/info/portsymbol.html) distingue a classe V, o modo SUBJ e a função de sujeito. O [manual do VISL](https://www.edu.visl.dk/visl/pt/info/symbolset-manual.html) apresenta a notação de verbo principal, auxiliar e função do núcleo. As anotações sintéticas dos testes exercitam um subconjunto dessa notação. O leitor aceita uma marca de fim de sentença adicional sem criar outra observação.

- **Expressões temporais**. Os índices são posições de caracteres no texto analisado. O início é inclusivo e o fim exclusivo. Eliminam-se cópias e intervalos inteiramente contidos em outros. Repetições disjuntas e sobreposições parciais são mantidas. A mudança em relação ao exemplo lexical anterior é intencional.
- **Adjuntos temporais**. O denominador conta núcleos ADVL. Cada núcleo conta uma vez no numerador se sua forma estiver dentro de uma expressão temporal e as buscas sequenciais nos dois sentidos concordarem na posição. Um núcleo sem posição inequívoca permanece no denominador e gera aviso, sem contribuir para o numerador. Sem adjuntos, a saída é zero. Em “antes de ontem”, a identificação isolada de “de ontem” não basta para classificar o núcleo “antes”. Formas contraídas ou divergências na segmentação podem causar perda de cobertura.
- **Ordem**. Um sujeito posposto (`@<SUBJ`) ou objeto direto anteposto (`@ACC>`) identifica o verbo principal mais próximo na direção indicada, dentro da sentença. Cada verbo recebe no máximo uma marca. Apostos e adjuntos antepostos, por si sós, não contam como inversões. A razão de adjuntos antepostos conserva seu próprio critério. Essas aproximações dependem da direção explícita e da identificação dos verbos.
- **Distância até o verbo**. Em declarativas e interrogativas, a contagem para antes do verbo pleno, mesmo quando precedido por auxiliar. A pontuação anterior entra na conta conforme os exemplos da documentação.

Os 20 casos de [anotações sintéticas](../tests/flat_controls.json) contêm 154 valores declarados para 48 métricas. As verificações não substituem validação contra uma versão identificada do analisador.

## Consulta ao separador Silva

A API legada `separate(palavra)` devolve uma lista e preserva a caixa das letras. Quando não há vogal reconhecida, o único item contém a grafia fornecida. O tamanho dessa lista isoladamente não comprova que se trata de um monossílabo.

Para distinguir as situações, use a consulta de estado.

~~~python
from text_metrics.tools.syllable import Silva2011SyllableSeparator

s = Silva2011SyllableSeparator()
assert s.separate("DVD") == ["DVD"]
assert s.separate_with_status("DVD").status == "indeterminate"
assert s.separate_with_status("pão").status == "ok"
assert s.separate_with_status("design").syllables == ["de", "sign"]
~~~

| Estado | Interpretação |
| --- | --- |
| `ok` | Houve vogal reconhecida e a regra retornou uma divisão. A qualidade linguística depende das regras do separador. |
| `indeterminate` | A entrada não contém vogais do inventário. O item devolvido preserva a grafia. Não se infere pronúncia nem se contam nomes de letras. |
| `empty` | A cadeia vazia produz uma lista vazia. |

Uma falha durante a execução das regras continua a lançar exceção. As fronteiras avançam além das vogais já consumidas e deixam as consoantes finais na última sílaba. O separador padrão do catálogo continua sendo CECI.

Os programas auxiliares aceitam uma palavra ou dois arquivos de linhas alinhadas. Por exemplo, use `python -m text_metrics.tools.syllable.ceci casa` ou `python -m text_metrics.tools.syllable.silva2011 palavras.txt divisoes.txt`. O segundo arquivo contém sílabas separadas por hífen, uma palavra por linha.

## Densidade de ideias

O catálogo de 200 métricas não inclui `total_id` nem `idea_density`. A primeira faz parte dos conjuntos adicionais em maiúsculas `ALL_METRICS` e `NEW_METRICS`. As duas usam as regras portuguesas do [IDD3 na revisão d83d4d7](https://github.com/andrecunha/idd3/tree/d83d4d7b0cd9121968c3d02afe7c9a7bbb2c166d). Para instalação local, após as dependências do projeto, execute `python3 patches/install_idd3.py` no ambiente virtual. A imagem Docker usa o mesmo procedimento. O instalador confere o SHA-256 do pacote e adapta a declaração de dependências opcionais. O rótulo de versão 0.1.0 também identifica o pacote antigo sem regras de português.

A análise ordena os nós do NLTK por endereço, reconstrói os filhos numa cópia e distingue a raiz artificial `TOP` da relação `ROOT`. Uma falha do motor interrompe o cálculo. O código não reutiliza a contagem da sentença anterior. A qualidade depende da árvore e da cobertura das regras portuguesas do IDD3.

- `total_id` é dez vezes a razão entre proposições e palavras sem pontuação do texto revisado, ou do original se não houver revisão. A unidade segue [Cunha, nota 10](https://teses.usp.br/teses/disponiveis/55/55134/tde-31082016-095132/publico/AndreLuizVeruccidaCunha_revisada.pdf#page=73). Para expressar o resultado por palavra, como na descrição de [Leal et al.](https://arxiv.org/pdf/2201.03445#page=22), divida-o por dez.
- `idea_density` permanece a média das razões por sentença, com peso unitário por sentença e contribuição zero quando não há palavras. Um documento vazio retorna zero nas duas métricas.

Com uma e duas proposições em sentenças de duas e cinco palavras, respectivamente, `total_id` vale 30/7 e `idea_density` vale (1/2 + 2/5)/2 = 0,45.

## Contagens no Manual

A proporção de adjetivos usa todas as ocorrências, inclusive as que excedem o limite de exibição. Nas consultas a Biderman, `SimpleWords` considera palavras de conteúdo e `SimpleVerbs` considera verbos, auxiliares e particípios. Cada posição contribui no máximo uma vez, mesmo se o léxico repetir uma entrada. Ambas procuram o lema contextual com a mesma regra de caixa do catálogo. Uma população vazia retorna zero. As listas de `ManualPrint` mostram as 12 primeiras formas correspondentes na ordem do texto.

## Discurso e orações relativas nas interfaces auxiliares

`Manual` divide as ocorrências de marcadores de níveis 3, 4 e 5 pelo número de **sentenças**. Dez marcadores numa sentença dão 10. Sem sentenças, devolve zero. O cálculo não requer PALAVRAS. Espaços horizontais repetidos são admitidos dentro de uma expressão. Pontuação e quebras de linha interrompem a expressão. Um termo hifenizado continua sendo uma unidade. Assim, “até” não ocorre em “matéria”.

`ManualPrint` lista cada tipo presente uma vez na ordem do inventário. As quatro listas de dificuldade e os três níveis numéricos ignoram a caixa. `DiscursivesMarks` mantém a consulta sensível à caixa. As listas e os níveis têm inventários próprios.

Em `DiscourseVoices`, a unidade é a posição na análise FLAT. O denominador é o número de palavras anotadas, excluída a pontuação. Contam-se o lema “segundo” com a etiqueta `<com>`, “de acordo” (também como `de=acordo`), “diz que”, “disse que”, “disseram”, “afirma” e “afirmam”. As formas verbais exigem classe `V`. “Afirmou”, “afirmaria” e “reafirma” ficam fora. A saída de inspeção mostra até 12 ocorrências na ordem do texto. A interpretação ainda depende dos rótulos do PALAVRAS e do inventário de expressões.

### SubordinateAdjectives

`Manual` e `ManualPrint` mantêm a chave histórica `subordinate-adjectives_predominance`. As duas classes herdam o cálculo numérico de [RelativeClauses](../text_metrics/metrics/aic_palavras.py). O valor é a **razão** entre palavras com a etiqueta `<rel>` e verbos de classe `V` sem `<aux>`. Sem orações identificadas, o resultado é zero. Para obter um indicador de maioria estrita, use `int(razao > 0.5)` sobre o valor sem arredondamento. Uma razão de 1/2 indica empate.

A [nota dos desenvolvedores em RelativeSubordinateClauses](https://github.com/galdutro13/nilcmetrix/blob/5416e430747530e0054a45259329a306d37c8b69/text_metrics/metrics/guten_palavras.py#L1395-L1443) explica a retirada da métrica redundante. Conjunções coordenam também sintagmas e as subordinativas deixam de fora várias orações. A contagem anterior de `KC`, `KS` e relativos no denominador não é comparável ao novo resultado. Em “Disse que saiu”, com `[que] KS`, o valor é 0/2. Em “O livro que li sumiu”, com `[que] <rel>`, é 1/2. O exemplo da classe desativada dá 6/13, aproximadamente 0,462.

Uma etiqueta de relativo pode ocorrer fora de uma oração relativa. A estimativa preserva essa limitação do catálogo e pode superestimar a quantidade de orações. Use somente uma das duas colunas equivalentes em um modelo.
