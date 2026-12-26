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

- **Biderman**. No Dale-Chall, uma ocorrência é familiar se a forma ou o lema consta da lista. O acréscimo de 3,6365 só se aplica acima de 5% de desconhecidas. Em `simple_word_ratio`, apenas o lema das palavras de conteúdo é elegível. Para entradas comuns, admite-se a consulta em minúsculas. Uma entrada com maiúscula exige a grafia da lista. No teste por lema, a própria forma também deve reproduzir esse lema, ignorando a caixa. Assim, “Natal” não torna “terra natal” uma correspondência.
- **LIWC**. Contam-se palavras inteiras, no máximo uma vez por categoria e posição. Numerador e denominador usam todas as palavras sem pontuação, conforme a população descrita por [Leal e colaboradores, seção 3.12](https://arxiv.org/pdf/2201.03445#page=8). A caixa é ignorada. O curinga final admite zero ou mais letras, inclusive acentuadas. A soma de categorias diferentes não precisa ser uma partição.
- **TeP**. A ambiguidade por classe divide o número de sentidos pela quantidade de tokens elegíveis da classe. Uma palavra sem lema ou sem sentido acrescenta zero ao numerador. A média agregada considera somente ocorrências com ao menos um sentido registrado. Em ambas as regras a saída sem denominador é zero.
- **Predições psicolinguísticas**. Antes dos cálculos, valores abaixo de 1 recebem 1 e acima de 7 recebem 7. As quatro classes são [1, 2,5), [2,5, 4), [4, 5,5) e [5,5, 7]. A limitação é uma política desta versão para preservar a escala e a cobertura. [Santos e colaboradores, seção 3.1](https://arxiv.org/pdf/1705.07008#page=4) descrevem a escala de treinamento.
- **Frequências**. No banco, vence o menor identificador para cada chave tanto no lote como na consulta individual. As contagens concorrentes não têm prova de disjunção. Na tabela brWaC, todas as linhas pertencem à massa documentada do corpus. As frequências de uma chave normalizada são somadas antes da transformação logarítmica.

## Pronomes, anáforas e similaridade

- **Oblíquos**. O denominador reúne os pronomes reconhecidos pelo etiquetador e uma ocorrência por clítico ligado com evidência verbal. O numerador reúne esses clíticos e os oblíquos separados com etiqueta PROPESS. Para ele, ela, eles, elas, nós e vós, exige-se PREP imediatamente anterior na mesma sentença. Para os ligados, a etiqueta do token deve ser V, VAUX ou PCP, ou a parte antes do último hífen deve possuir análise V no DELAF. O método é local. Pode perder mesóclises e não resolve as funções de “se”.
- **Anáforas**. O grau indicado pelos prefixos D e A do DELAF não altera gênero e número. “Naquilo” segue “aquilo”. “Tal” e “tais” admitem os dois gêneros com concordância de número. A busca considera as oito combinações flexionadas de artigo definido seguido de “mesmo” ou “próprio” dentro da sentença. Inclui “a mesma rua”, mesmo com uso adjetivo. O valor mede a quantidade média de candidatos por pronome e pode ultrapassar 1.
- **LSA**. A média e o desvio populacional de similaridade entre todas as sentenças usam os mesmos n(n−1)/2 pares não ordenados do documento. A saída vale zero sem pares. As medidas de adjacência mantêm suas populações próprias. No cálculo do espaço gerado pelo histórico, todas as direções são preservadas no limite exato de 300 sentenças anteriores no modelo distribuído.

## Métricas condicionadas ao PALAVRAS

A leitura de FLAT separa forma, lema, classe, morfologia, marcas secundárias e funções. A [tabela do PALAVRAS](https://www.edu.visl.dk/visl/pt/info/portsymbol.html) distingue a classe V, o modo SUBJ e a função de sujeito. O [manual do VISL](https://www.edu.visl.dk/visl/pt/info/symbolset-manual.html) apresenta a notação de verbo principal, auxiliar e função do núcleo. As anotações sintéticas dos testes exercitam um subconjunto dessa notação. O leitor aceita uma marca de fim de sentença adicional sem criar outra observação.

- **Expressões temporais**. Os índices são posições de caracteres no texto analisado. O início é inclusivo e o fim exclusivo. Eliminam-se cópias e intervalos inteiramente contidos em outros. Repetições disjuntas e sobreposições parciais são mantidas. A mudança em relação ao exemplo lexical anterior é intencional.
- **Adjuntos temporais**. O denominador conta núcleos ADVL. Cada núcleo conta uma vez no numerador se sua forma estiver dentro de uma expressão temporal e as buscas sequenciais nos dois sentidos concordarem na posição. Um núcleo sem posição inequívoca permanece no denominador e gera aviso, sem contribuir para o numerador. Sem adjuntos, a saída é zero. Em “antes de ontem”, a identificação isolada de “de ontem” não basta para classificar o núcleo “antes”. Formas contraídas ou divergências na segmentação podem causar perda de cobertura.
- **Ordem**. Um sujeito posposto (`@<SUBJ`) ou objeto direto anteposto (`@ACC>`) identifica o verbo principal mais próximo na direção indicada, dentro da sentença. Cada verbo recebe no máximo uma marca. Apostos e adjuntos antepostos, por si sós, não contam como inversões. A razão de adjuntos antepostos conserva seu próprio critério. Essas aproximações dependem da direção explícita e da identificação dos verbos.
- **Distância até o verbo**. Em declarativas e interrogativas, a contagem para antes do verbo pleno, mesmo quando precedido por auxiliar. A pontuação anterior entra na conta conforme os exemplos da documentação.

Os 20 casos de [anotações sintéticas](../tests/flat_controls.json) contêm 154 valores declarados para 48 métricas. As verificações não substituem validação contra uma versão identificada do analisador.
