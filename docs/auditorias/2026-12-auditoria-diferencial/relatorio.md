# Diagnósticos e critérios de aceitação

[Índice](README.md) · [Método](metodologia.md) · [Limitações](limitacoes.md)

Os critérios são propostas para uma rodada futura. As caixas não indicam testes já incorporados.

### [#85 · Anáfora concorrente](https://github.com/galdutro13/nilcmetrix/issues/85)

**Preservado · grau C · Isolamento**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | As quatro razões passam de 1 a 0 no primeiro texto durante a intercalação. |
| Corrigida (`a0d1f26`) | Mesmo desvio nas quatro razões. |

A instância compartilhada já misturava antecedentes. A ordem foi imposta. Nenhum commit de introdução foi atribuído no PR.

A prova depende de uma intervenção controlada ou adaptação da interface. O ensaio não estima a frequência natural.

**Recomendação**

Separar os antecedentes por análise.

**Critérios propostos para o teste de regressão**

- [ ] Intercalar gato e gata nas quatro razões e exigir os mesmos resultados da execução serial.
- [ ] Repetir com instâncias compartilhadas e independentes.

[Controle e saídas](reproducao/controles/85.md)

### [#86 · Lotes repetidos e vazios](https://github.com/galdutro13/nilcmetrix/issues/86)

**Agravado · grau A · Integridade · efeito misto**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | [a,b,a] vira dois registros. Lote vazio gera IndexError. O conjunto ainda funde instâncias distintas com o mesmo título ao exportar. |
| Corrigida (`a0d1f26`) | [a,b,a] continua com dois registros. Lote vazio vira matriz (1,0). Instâncias distintas com mesmo título passam a sobreviver. |

A linha fantasma é nova e silenciosa. Há ganho em outro caminho da exportação. Commit relacionado [`8580fbb`](https://github.com/galdutro13/nilcmetrix/commit/8580fbb6be549cdd20a0bcb9dee06bd2c95c9eae).

A transição foi localizada entre revisões consecutivas para o efeito indicado.

**Recomendação**

Guardar a ordem e a multiplicidade das observações e distinguir o lote vazio.

**Critérios propostos para o teste de regressão**

- [ ] Preservar três linhas para [a,b,a] e para objetos distintos com título repetido.
- [ ] Exigir zero linhas no lote vazio em matriz e CSV nas duas interfaces.

[Controle e saídas](reproducao/controles/86.md)

### [#87 · Colisão de chaves JSON](https://github.com/galdutro13/nilcmetrix/issues/87)

**Preservado · grau B · Integridade**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | Os IDs 1 e “1” geram duas chaves “1”. A leitura retém só uma observação. |
| Corrigida (`a0d1f26`) | Mesma colisão e mesma perda. |

A conversão para chave textual já destruía a distinção. Nenhum commit de introdução foi atribuído no PR.

A comparação identifica o mecanismo no caso testado. A atribuição a uma única alteração não foi isolada para todo o efeito.

**Recomendação**

Detectar colisões após converter identificadores em texto ou usar registros que preservem o tipo.

**Critérios propostos para o teste de regressão**

- [ ] Testar 1 e “1” em uma ida e volta por JSON, sem perda silenciosa.
- [ ] Manter a leitura de identificadores únicos.

[Controle e saídas](reproducao/controles/87.md)

### [#88 · Chaves mutáveis no cache](https://github.com/galdutro13/nilcmetrix/issues/88)

**Preservado · grau C · Isolamento**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | Depois da edição da lista, TTR retorna 1 em vez de 0,5. O filtro mutável também contamina o resultado. |
| Corrigida (`a0d1f26`) | Mesma diferença em relação ao pool novo. |

O cache ainda retém referência ao argumento mutável. Nenhum commit de introdução foi atribuído no PR.

A prova depende de uma intervenção controlada ou adaptação da interface. O ensaio não estima a frequência natural.

**Recomendação**

Estabilizar as chaves do cache quando os argumentos são mutáveis.

**Critérios propostos para o teste de regressão**

- [ ] Após editar a sequência, obter TTR de 0,5 como no pool novo.
- [ ] Repetir a comparação alterando apenas a lista de filtros.

[Controle e saídas](reproducao/controles/88.md)

### [#89 · Recursos públicos ignorados](https://github.com/galdutro13/nilcmetrix/issues/89)

**Preservado · grau C · Compatibilidade · efeito misto**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | Com pools novos, lista vazia e dois tokens ainda dão 1, 1 e 1/3. |
| Corrigida (`a0d1f26`) | Os três resultados continuam iguais apesar da troca de recursos. |

A invalidação serial melhorou. O ensaio com pools novos isola o uso de métodos privados nas métricas. Nenhum commit de introdução foi atribuído no PR.

A prova depende de uma intervenção controlada ou adaptação da interface. O ensaio não estima a frequência natural.

**Recomendação**

Consultar os recursos públicos registrados pelo chamador.

**Critérios propostos para o teste de regressão**

- [ ] Usar pools novos e verificar o efeito de retirar “alguém” e mudar a lista de tokens.
- [ ] Executar com um pool que só ofereça a API pública.

[Controle e saídas](reproducao/controles/89.md)

### [#90 · Sem sentenças](https://github.com/galdutro13/nilcmetrix/issues/90)

**Preservado · grau B · Confiabilidade**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | Extremos lançam ValueError e duas estatísticas devolvem NaN. |
| Corrigida (`a0d1f26`) | Mesma falha do catálogo, com mensagem de erro diferente. |

O controle “Sim.” fecha as 152 chaves distintas nas duas versões. Nenhum commit de introdução foi atribuído no PR.

A comparação identifica o mecanismo no caso testado. A atribuição a uma única alteração não foi isolada para todo o efeito.

**Recomendação**

Definir uma política comum para medidas sem sentenças.

**Critérios propostos para o teste de regressão**

- [ ] Cobrir entrada vazia e título sem corpo sem NaN no JSON nem interrupção imprevista.
- [ ] Conferir o controle “Sim.” nas 152 chaves.

[Controle e saídas](reproducao/controles/90.md)

### [#91 · Normalização Unicode](https://github.com/galdutro13/nilcmetrix/issues/91)

**Preservado · grau B · Reprodutibilidade · efeito misto**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | NFD zera a razão de negação de 0,5. O texto ampliado muda 81 colunas. |
| Corrigida (`a0d1f26`) | Mesmos efeitos no caso mínimo e no ampliado. |

A representação continua interferindo. A tabela de sensibilidade mostra a redistribuição nos 12 textos. Nenhum commit de introdução foi atribuído no PR.

A comparação identifica o mecanismo no caso testado. A atribuição a uma única alteração não foi isolada para todo o efeito.

**Recomendação**

Uniformizar a representação Unicode na entrada de análise e nos recursos lexicais.

**Critérios propostos para o teste de regressão**

- [ ] Comparar NFC e NFD dos 12 textos por coluna e justificar qualquer diferença residual.
- [ ] Verificar negação com etiquetas fixas e preservar o texto bruto.

[Controle e saídas](reproducao/controles/91.md)

### [#92 · Consulta KenLM](https://github.com/galdutro13/nilcmetrix/issues/92)

**Preservado · grau B · Validade linguística**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | “A CASA CAIU.” gera três desconhecidos e 2,294707. Com preparação alinhada, zero e 0,680617. |
| Corrigida (`a0d1f26`) | Mesmas consultas e escores. |

O desalinhamento de caixa e de espaços já existia. Nenhum commit de introdução foi atribuído no PR.

A comparação identifica o mecanismo no caso testado. A atribuição a uma única alteração não foi isolada para todo o efeito.

**Recomendação**

Alinhar a preparação das consultas à usada no corpus do modelo.

**Critérios propostos para o teste de regressão**

- [ ] Comparar sequências e desconhecidos em caixa alta, espaço inseparável e porcentagem.
- [ ] Conferir o escore contra a mesma sequência enviada diretamente ao modelo.

[Controle e saídas](reproducao/controles/92.md)

### [#93 · Árvore compartilhada](https://github.com/galdutro13/nilcmetrix/issues/93)

**Preservado · grau C · Isolamento**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | Yngve e Frazier passam de 1,6 e 5 para 1 e 4 durante a inversão. |
| Corrigida (`a0d1f26`) | Mesmos valores e recuperação posterior. |

A leitura intermediária da árvore invertida é anterior ao PR. Nenhum commit de introdução foi atribuído no PR.

A prova depende de uma intervenção controlada ou adaptação da interface. O ensaio não estima a frequência natural.

**Recomendação**

Calcular Yngve sem alterar a árvore acessível a outros leitores.

**Critérios propostos para o teste de regressão**

- [ ] Conferir a ordem das folhas antes, durante e depois da leitura.
- [ ] Obter 1,6 e 5 no controle intercalado de Yngve e Frazier.

[Controle e saídas](reproducao/controles/93.md)

### [#94 · Proposições de outro documento](https://github.com/galdutro13/nilcmetrix/issues/94)

**Preservado · grau C · Isolamento**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | Com grafos ordenados e motor real, as duas razões triplicam de 0,5 para 1,5. |
| Corrigida (`a0d1f26`) | IdeaDensity vai de 0,5 a 1,5 e TotalIdeaDensity de 5 a 15. |

Mesmo fator de contaminação. A unidade de total_id mudou. Grafos originais sem adaptação falham em A. Por isso o controle pareado usa entradas compatíveis. Commit relacionado [`f1c2422`](https://github.com/galdutro13/nilcmetrix/commit/f1c242266b00bf6b156e34699c77a63365367954).

A prova depende de uma intervenção controlada ou adaptação da interface. O ensaio não estima a frequência natural.

**Recomendação**

Isolar o estado do motor até concluir a leitura das proposições.

**Critérios propostos para o teste de regressão**

- [ ] Repetir o ensaio ordenado com o IDD3 real e preservar 0,5 e 5 para o primeiro texto em B.
- [ ] Conferir o segundo texto e comparar execução serial e concorrente.

[Controle e saídas](reproducao/controles/94.md)

### [#95 · Contexto antes do verbo](https://github.com/galdutro13/nilcmetrix/issues/95)

**Preservado · grau B · Correção algorítmica**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | “Hoje Ana veio” perde Ana. Na repetição de “veio”, resta só o último contexto. |
| Corrigida (`a0d1f26`) | Mesmos dois erros. |

A ordem de visita e a chave pela forma verbal continuam interferindo. Nenhum commit de introdução foi atribuído no PR.

A comparação identifica o mecanismo no caso testado. A atribuição a uma única alteração não foi isolada para todo o efeito.

**Recomendação**

Usar endereços dos nós e distinguir cada ocorrência verbal.

**Critérios propostos para o teste de regressão**

- [ ] Manter Hoje e Ana antes de veio sob permutações de inserção.
- [ ] Preservar os dois contextos de veio nas duas ordens.

[Controle e saídas](reproducao/controles/95.md)

### [#96 · Projeções LSA redundantes](https://github.com/galdutro13/nilcmetrix/issues/96)

**Mitigado · grau A · Estabilidade numérica · efeito misto**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | 2.704 de 4.218 desvios acima de 0,01. Permutar a frase eleva o cosseno para 0,77099. |
| Corrigida (`a0d1f26`) | 2.185 acima do limite. A permutação produz 0,76951 para referência 0,74479. |

Melhora agregada parcial. Com dez repetições, piora de 967 para 988 casos. A média float32 continua criando posto espúrio. O resultado de A foi reproduzido na revisão imediatamente anterior à correção de precisão. Commit relacionado [`a60531f`](https://github.com/galdutro13/nilcmetrix/commit/a60531fa3632b70a21de7496c92b24243386bbd7).

O pai de a60531f reproduziu a grade original. O limiar de 0,01 é descritivo.

**Recomendação**

Controlar precisão e posto da projeção em históricos redundantes.

**Critérios propostos para o teste de regressão**

- [ ] Repetir a grade de 4.218 casos com referência de posto um e tolerância justificada.
- [ ] Testar permutações, direções independentes e a fronteira de 300 sentenças.

[Controle e saídas](reproducao/controles/96.md)

### [#97 · Gerúndios e particípios](https://github.com/galdutro13/nilcmetrix/issues/97)

**Preservado · grau B · Validade linguística**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | As duas listas ficam vazias. Etiquetas forçadas levam a AttributeError. |
| Corrigida (`a0d1f26`) | Mesmas omissões e exceções. |

As etiquetas procuradas e o acesso aos nós permanecem incompatíveis. Nenhum commit de introdução foi atribuído no PR.

A comparação identifica o mecanismo no caso testado. A atribuição a uma única alteração não foi isolada para todo o efeito.

**Recomendação**

Extrair a informação morfológica de um recurso que distinga as formas verbais.

**Critérios propostos para o teste de regressão**

- [ ] Cobrir colando e descoberto, documentando a conduta se a informação faltar.
- [ ] Testar grafos com chaves inteiras sem AttributeError.

[Controle e saídas](reproducao/controles/97.md)

### [#98 · Locuções discursivas](https://github.com/galdutro13/nilcmetrix/issues/98)

**Preservado · grau B · Validade linguística**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | 98 das 150 entradas têm várias palavras. “de fato” e “por exemplo” dão zero nas duas interfaces. |
| Corrigida (`a0d1f26`) | Mesmo inventário e resultados. |

A busca por token continua incapaz de casar essas locuções segmentadas. Nenhum commit de introdução foi atribuído no PR.

A comparação identifica o mecanismo no caso testado. A atribuição a uma única alteração não foi isolada para todo o efeito.

**Recomendação**

Casar sequências de tokens dentro de cada sentença.

**Critérios propostos para o teste de regressão**

- [ ] Reconhecer “de fato” e “por exemplo” nas duas APIs.
- [ ] Testar repetições e fronteiras de sentenças sem perder os marcadores simples.

[Controle e saídas](reproducao/controles/98.md)

### [#99 · Janelas de negação](https://github.com/galdutro13/nilcmetrix/issues/99)

**Preservado · grau C · Correção algorítmica**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | “não” inicial traz “casa .” do fim. “Não” tem escore 0,2 e janela vazia. |
| Corrigida (`a0d1f26`) | Mesmos contextos e escores. |

O índice negativo, a caixa e o filtro gramatical mantêm a divergência. Nenhum commit de introdução foi atribuído no PR.

A prova depende de uma intervenção controlada ou adaptação da interface. O ensaio não estima a frequência natural.

**Recomendação**

Limitar a janela à sentença e usar os mesmos critérios da contagem.

**Critérios propostos para o teste de regressão**

- [ ] Impedir que o início da sentença receba tokens do fim.
- [ ] Conferir “Não” e “não” como advérbio e o controle negativo como substantivo.

[Controle e saídas](reproducao/controles/99.md)

### [#100 · Sobreposição de conjunções](https://github.com/galdutro13/nilcmetrix/issues/100)

**Mitigado · grau B · Correção algorítmica · efeito misto**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | 45 de 155 casos ultrapassam 1. “ao passo que” dá 3. |
| Corrigida (`a0d1f26`) | 40 de 155 ultrapassam 1. “ao passo que” cai para 1. |

Cai a quantidade de razões acima de um. “por isso que” segue em 2, “bem como” em 1,5 e “assim como” piora de 1,5 para 2. Commit relacionado [`9350f4d`](https://github.com/galdutro13/nilcmetrix/commit/9350f4d3075df4b428ecdc67122033cf32ec502d).

A comparação identifica o mecanismo no caso testado. A atribuição a uma única alteração não foi isolada para todo o efeito.

**Recomendação**

Calcular a união das posições cobertas pelas conjunções.

**Critérios propostos para o teste de regressão**

- [ ] Exigir razões entre zero e um nos 155 pares de família e expressão.
- [ ] Testar sobreposição em “por isso que”, “bem como” e ocorrências disjuntas.

[Controle e saídas](reproducao/controles/100.md)

### [#101 · Validação silábica](https://github.com/galdutro13/nilcmetrix/issues/101)

**Preservado · grau B · Confiabilidade**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | Dois itens contra uma ou três referências rendem 100%. Arquivo vazio causa divisão por zero. |
| Corrigida (`a0d1f26`) | Mesmos falsos 100% e exceção. |

A comparação continua aceitando apenas o prefixo comum. Nenhum commit de introdução foi atribuído no PR.

A comparação identifica o mecanismo no caso testado. A atribuição a uma única alteração não foi isolada para todo o efeito.

**Recomendação**

Validar a cardinalidade dos arquivos antes de calcular a acurácia.

**Critérios propostos para o teste de regressão**

- [ ] Rejeitar ou sinalizar explicitamente referências vazias, curtas e longas.
- [ ] Preservar 100% para as duas linhas completas corretas.

[Controle e saídas](reproducao/controles/101.md)

### [#102 · Léxico lógico editável](https://github.com/galdutro13/nilcmetrix/issues/102)

**Preservado · grau C · Isolamento**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | As duas consultas devolvem a mesma lista global. Esvaziá-la reduz 1/3 a zero em outro pool. |
| Corrigida (`a0d1f26`) | Mesmo compartilhamento e recuperação após restaurar a lista. |

Exige mutação pelo consumidor. O ensaio restaura a lista no processo isolado. Nenhum commit de introdução foi atribuído no PR.

A prova depende de uma intervenção controlada ou adaptação da interface. O ensaio não estima a frequência natural.

**Recomendação**

Separar o resultado de inspeção do léxico global.

**Critérios propostos para o teste de regressão**

- [ ] Impedir que editar a lista altere o escore de 1/3 do segundo texto.
- [ ] Conferir o efeito em outro pool e em chamadas sucessivas.

[Controle e saídas](reproducao/controles/102.md)

### [#103 · Amostra de adjetivos](https://github.com/galdutro13/nilcmetrix/issues/103)

**Preservado · grau B · Reprodutibilidade**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | Seis sementes omitem quatro adjetivos diferentes. Razão igual a 1. |
| Corrigida (`a0d1f26`) | Mesmas omissões por semente e mesma razão. |

A seleção de exemplos é instável. O escore ficou estável. Nenhum commit de introdução foi atribuído no PR.

A comparação identifica o mecanismo no caso testado. A atribuição a uma única alteração não foi isolada para todo o efeito.

**Recomendação**

Definir uma ordem determinística para selecionar os exemplos.

**Critérios propostos para o teste de regressão**

- [ ] Comparar os 12 itens e a ordem sob as sementes 1 a 6.
- [ ] Preservar a razão 1 no texto com 13 adjetivos distintos.

[Controle e saídas](reproducao/controles/103.md)

### [#104 · Frequências com caixa mista](https://github.com/galdutro13/nilcmetrix/issues/104)

**Preservado · grau B · Validade linguística**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | iFood perde a frequência 13. eBook recebe 21 em vez de 16. |
| Corrigida (`a0d1f26`) | Os mesmos exemplos falham nas duas listas. |

A conversão unilateral para minúsculas permanece. Nenhum commit de introdução foi atribuído no PR.

A comparação identifica o mecanismo no caso testado. A atribuição a uma única alteração não foi isolada para todo o efeito.

**Recomendação**

Definir precedência entre chave exata e forma normalizada.

**Critérios propostos para o teste de regressão**

- [ ] Testar iFood, eBook, ebook e kWh nos dois cortes de frequência.
- [ ] Conferir a frequência consultada e a lista de inspeção para cada grafia.

[Controle e saídas](reproducao/controles/104.md)

### [#105 · Aspas no script mínimo](https://github.com/galdutro13/nilcmetrix/issues/105)

**Preservado · grau C · Integridade**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | A citação separa “Ele disse bom” de “dia e saiu.” e desloca true. |
| Corrigida (`a0d1f26`) | Mesmos argumentos. |

A prova intercepta o comando localmente e não inicia a aplicação. Nenhum commit de introdução foi atribuído no PR.

A prova depende de uma intervenção controlada ou adaptação da interface. O ensaio não estima a frequência natural.

**Recomendação**

Preservar a citação como um único argumento do processo.

**Critérios propostos para o teste de regressão**

- [ ] Inspecionar os argumentos com e sem aspas, mantendo true na mesma posição.
- [ ] Comparar a cadeia recebida com a entrada completa.

[Controle e saídas](reproducao/controles/105.md)

### [#106 · Marcador literal](https://github.com/galdutro13/nilcmetrix/issues/106)

**Preservado · grau C · Integridade**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | “{{enter}}” passa de um parágrafo e cinco palavras na entrada direta a dois e quatro no script. |
| Corrigida (`a0d1f26`) | Mesma substituição, indistinguível da quebra real. |

O transporte já reinterpretava conteúdo literal. Nenhum commit de introdução foi atribuído no PR.

A prova depende de uma intervenção controlada ou adaptação da interface. O ensaio não estima a frequência natural.

**Recomendação**

Distinguir marcadores literais das quebras transmitidas pela interface.

**Critérios propostos para o teste de regressão**

- [ ] Preservar um parágrafo e cinco palavras no exemplo literal.
- [ ] Manter dois parágrafos e quatro palavras para a quebra real.

[Controle e saídas](reproducao/controles/106.md)

### [#107 · Quebra CR isolada](https://github.com/galdutro13/nilcmetrix/issues/107)

**Preservado · grau B · Reprodutibilidade · efeito misto**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | CR funde dois parágrafos e duas sentenças. Flesch cai de 90,69 para 87,645. |
| Corrigida (`a0d1f26`) | Mesma fusão e escores. |

A segmentação básica continua vulnerável. Os efeitos derivados variam por métrica. Nenhum commit de introdução foi atribuído no PR.

A comparação identifica o mecanismo no caso testado. A atribuição a uma única alteração não foi isolada para todo o efeito.

**Recomendação**

Uniformizar CR, CRLF e LF antes de segmentar o texto.

**Critérios propostos para o teste de regressão**

- [ ] Exigir dois parágrafos e duas sentenças no exemplo com os três separadores.
- [ ] Comparar novamente o painel e registrar diferenças restantes por coluna.

[Controle e saídas](reproducao/controles/107.md)

### [#108 · Expulsão e dependências](https://github.com/galdutro13/nilcmetrix/issues/108)

**Preservado · grau C · Isolamento · efeito misto**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | Dez trocas em dez expulsões, nenhuma sem expulsão. Após novo registro, fonte e métrica ficam em 1, inclusive em série. |
| Corrigida (`a0d1f26`) | Dez trocas em dez expulsões. Em série, fonte e métrica passam a 2. Sob intercalação, fonte 2 e métrica 1. |

A troca entre textos é antiga. O rastreamento de dependências novo pode atribuir a relação ao recurso errado. A desatualização já existia. Commit relacionado [`210ee65`](https://github.com/galdutro13/nilcmetrix/commit/210ee65c4fd43f668f84bbca03576133f34a92a7).

A prova depende de uma intervenção controlada ou adaptação da interface. O ensaio não estima a frequência natural.

**Recomendação**

Proteger a leitura contra expulsão e separar o rastreamento das dependências entre análises.

**Critérios propostos para o teste de regressão**

- [ ] Testar capacidades 2 e 300, com e sem expulsão, sem troca de documento.
- [ ] Após trocar a fonte, exigir fonte e métrica iguais a 2 em série e sob intercalação.

[Controle e saídas](reproducao/controles/108.md)

### [#109 · Pontuação interna](https://github.com/galdutro13/nilcmetrix/issues/109)

**Preservado · grau B · Validade linguística · efeito misto**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | Domínio gera 4/3 e horário isolado gera 2. O número 1.000,00 também gera 2. |
| Corrigida (`a0d1f26`) | Domínio e horário permanecem iguais. O número cai para zero. |

A proteção numérica melhorou, mas não cobre os dois alvos da issue. Commit relacionado [`a94401d`](https://github.com/galdutro13/nilcmetrix/commit/a94401d5ee510a268f8d80b259ef293a08050723).

A comparação identifica o mecanismo no caso testado. A atribuição a uma única alteração não foi isolada para todo o efeito.

**Recomendação**

Distinguir pontuação textual dos separadores internos.

**Critérios propostos para o teste de regressão**

- [ ] Excluir os pontos internos do domínio e os dois-pontos do horário.
- [ ] Manter o ponto final, os dois-pontos textuais e a proteção numérica.

[Controle e saídas](reproducao/controles/109.md)

### [#110 · Ênclise com etiqueta pronominal](https://github.com/galdutro13/nilcmetrix/issues/110)

**Introduzido · grau A · Validade linguística · efeito misto**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | “deixou-lhes” com PROPESS ou PROSUB é contado. Razão 0,5. |
| Corrigida (`a0d1f26`) | Com as mesmas etiquetas a razão é zero. Com V ou N é 0,5. |

O ramo pronominal perde o clítico. O passo anterior e o posterior divergem com etiquetas fixas. O denominador antigo também tinha falhas em outros casos. Commit relacionado [`83e03e5`](https://github.com/galdutro13/nilcmetrix/commit/83e03e56edc34b32c73edbcf025b0bb8c2044243).

A transição foi isolada com etiqueta fixa. A etiqueta espontânea depende do analisador.

**Recomendação**

Reconhecer o clítico ligado ao verbo também no ramo pronominal.

**Critérios propostos para o teste de regressão**

- [ ] Exigir razão 0,5 para V, N, PROPESS e PROSUB em “Ela deixou-lhes ontem um bilhete.”
- [ ] Comparar a contagem e as duas inspeções com etiquetas fixas e com OpenNLP e NLPnet.

[Controle e saídas](reproducao/controles/110.md)

### [#111 · Vetores LSA graváveis](https://github.com/galdutro13/nilcmetrix/issues/111)

**Agravado · grau A · Isolamento · efeito misto**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | Modificar o vetor compartilhado altera nove dos dez escores de outro texto. |
| Corrigida (`a0d1f26`) | Os dez escores mudam, incluindo lsa_all_std. |

A referência gravável é antiga. A décima saída ficou exposta quando o desvio deixou de ser zero neste exemplo. Exige edição pelo consumidor. Commit relacionado [`83e03e5`](https://github.com/galdutro13/nilcmetrix/commit/83e03e56edc34b32c73edbcf025b0bb8c2044243).

O efeito depende de escrita pelo consumidor. A décima mudança foi isolada entre revisões consecutivas.

**Recomendação**

Proteger os vetores do modelo, de substituição e do cache contra escrita externa.

**Critérios propostos para o teste de regressão**

- [ ] Bloquear a mutação ou garantir que ela não altere os dez escores em outro pool.
- [ ] Verificar a reutilização do vetor da sentença no mesmo pool.

[Controle e saídas](reproducao/controles/111.md)

### [#112 · Retenção de prefixos](https://github.com/galdutro13/nilcmetrix/issues/112)

**Preservado · grau B · Desempenho**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | 1.024 sentenças deixam 1.023 chaves e 25.182.168 bytes em tuplas após expulsão. |
| Corrigida (`a0d1f26`) | Mesma contagem e bytes. |

O tamanho mede as tuplas, não toda a memória do processo. O crescimento quadrático persiste. Nenhum commit de introdução foi atribuído no PR.

A comparação identifica o mecanismo no caso testado. A atribuição a uma única alteração não foi isolada para todo o efeito.

**Recomendação**

Evitar reter todas as sequências prefixas depois da análise.

**Critérios propostos para o teste de regressão**

- [ ] Medir bytes das chaves e retenção após expulsão para 64 a 1.024 sentenças.
- [ ] Confirmar a equivalência dos escores e demonstrar que a retenção deixou de ser quadrática.

[Controle e saídas](reproducao/controles/112.md)

### [#113 · Ponto após anotação XML](https://github.com/galdutro13/nilcmetrix/issues/113)

**Preservado · grau B · Correção algorítmica · efeito misto**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | No arquivo XML, mover o ponto para fora de disf eleva de quatro para cinco as palavras e reduz as seis medidas. |
| Corrigida (`a0d1f26`) | Mesma distorção no arquivo e também na construção em memória. |

A incorporação das anotações em memória mudou. O ponto já entrava como palavra em ambas as vias. Nenhum commit de introdução foi atribuído no PR.

A comparação identifica o mecanismo no caso testado. A atribuição a uma única alteração não foi isolada para todo o efeito.

**Recomendação**

Excluir fragmentos formados apenas por pontuação da contagem de palavras da fala.

**Critérios propostos para o teste de regressão**

- [ ] Mover o ponto através da fronteira de disf sem alterar as seis medidas.
- [ ] Repetir por arquivo e em memória com controle sem marcação.

[Controle e saídas](reproducao/controles/113.md)

### [#114 · Falhas do motor viram zero](https://github.com/galdutro13/nilcmetrix/issues/114)

**Mitigado · grau C · Confiabilidade · efeito misto**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | RuntimeError e ZeroDivisionError injetados dão zero nas duas métricas, inclusive diretamente. |
| Corrigida (`a0d1f26`) | RuntimeError propaga. ZeroDivisionError propaga diretamente, mas a categoria, o conjunto e o lote ainda publicam zeros. |

Menos caminhos silenciosos. O caso central continua na agregação. A comparação usa falhas injetadas, sem depender do sucesso do motor antigo. Commit relacionado [`f1c2422`](https://github.com/galdutro13/nilcmetrix/commit/f1c242266b00bf6b156e34699c77a63365367954).

A prova depende de uma intervenção controlada ou adaptação da interface. O ensaio não estima a frequência natural.

**Recomendação**

Distinguir falha aritmética do motor de um zero observado na agregação.

**Critérios propostos para o teste de regressão**

- [ ] Injetar RuntimeError e ZeroDivisionError em ambas as métricas sem produzir zeros silenciosos.
- [ ] Comparar chamada direta, categoria, conjunto e lote com um controle válido.

[Controle e saídas](reproducao/controles/114.md)

### [#115 · Revisão vazia](https://github.com/galdutro13/nilcmetrix/issues/115)

**Agravado · grau A · Integridade · efeito misto**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | Texto simples e XML já recuperavam a fala. Em memória, o trecho integralmente marcado era eliminado. Arquivo falhava. |
| Corrigida (`a0d1f26`) | O trecho marcado reaparece em memória com duas palavras. Por arquivo, zero. XML continua com duas. |

A recuperação indevida alcança também conteúdo marcado em memória. A leitura do arquivo melhorou. Commit relacionado [`1eb5ddd`](https://github.com/galdutro13/nilcmetrix/commit/1eb5ddd3c519f76761658409b02998b69234f421).

A transição foi localizada entre revisões consecutivas para o efeito indicado.

**Recomendação**

Distinguir revisão ausente de revisão explicitamente vazia em todas as entradas.

**Critérios propostos para o teste de regressão**

- [ ] Impedir que a revisão vazia recupere “Ele veio.” em memória, arquivo ou XML.
- [ ] Testar espaços, revisão válida e ausência de revisão separadamente.

[Controle e saídas](reproducao/controles/115.md)

### [#116 · Classes ausentes no DELAF](https://github.com/galdutro13/nilcmetrix/issues/116)

**Mitigado · grau B · Validade linguística · efeito misto**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | 45 divergências em 112 ocorrências com candidato único na classe alvo. “Andes” recupera andes. |
| Corrigida (`a0d1f26`) | 35 divergências nas mesmas ocorrências. “Andes” recupera andar. |

A ordenação reduz divergências no painel, mas cria um erro no exemplo externo. “estado” continua estada. A busca sem ordem em A depende do plano do banco. A melhora no painel não garante a correção linguística dos lemas. Commit relacionado [`2ee5dfc`](https://github.com/galdutro13/nilcmetrix/commit/2ee5dfc1ec70692161fcd2dc5fb907e423074e96).

A ordem de retorno em A depende do banco. O candidato único por classe é um controle indireto.

**Recomendação**

Mapear as classes para o DELAF antes de recorrer à busca geral.

**Critérios propostos para o teste de regressão**

- [ ] Verificar estar em “tinha estado” e o nome próprio Andes, incluindo alternativas de classe.
- [ ] Reavaliar as 112 ocorrências e a cobertura das normas sem tomar o controle por anotação humana.

[Controle e saídas](reproducao/controles/116.md)

### [#117 · Colisão de cabeçalhos](https://github.com/galdutro13/nilcmetrix/issues/117)

**Agravado · grau A · Integridade · efeito misto**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | No conjunto, Category:sentences já colide com metadado homônimo. A categoria isolada falha antes de exportar. |
| Corrigida (`a0d1f26`) | O conjunto mantém a colisão. A categoria exporta title,sentences,sentences e a leitura perde o 2. |

A nova rota transforma erro explícito em perda silenciosa. O defeito geral de nomes não exclusivos é anterior. Commit relacionado [`8580fbb`](https://github.com/galdutro13/nilcmetrix/commit/8580fbb6be549cdd20a0bcb9dee06bd2c95c9eae).

A transição foi localizada entre revisões consecutivas para o efeito indicado.

**Recomendação**

Validar os nomes finais de atributos antes da exportação.

**Critérios propostos para o teste de regressão**

- [ ] Testar colisão com sentences e Category:sentences em CSV e ARFF.
- [ ] Impedir perda da contagem 2 após leitura e preservar metadados sem colisão.

[Controle e saídas](reproducao/controles/117.md)

### [#118 · Lista de palavras emprestada](https://github.com/galdutro13/nilcmetrix/issues/118)

**Agravado · grau A · Isolamento · efeito misto**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | A métrica direta já devolve a lista interna. A categoria interrompe com TypeError. |
| Corrigida (`a0d1f26`) | A categoria também entrega a lista mutável. Remover “Eu” desloca TTR de 0,75 para 1. |

A propagação pela categoria é nova. A edição da lista já contaminava a consulta direta. O ensaio direto é idêntico. A distinção aparece na chamada pela categoria. Commit relacionado [`2d46861`](https://github.com/galdutro13/nilcmetrix/commit/2d4686106c9cbd2a3ebfeedbdb72afaa9fb44365).

A transição foi localizada entre revisões consecutivas para o efeito indicado.

**Recomendação**

Desvincular a lista de inspeção do recurso interno compartilhado.

**Critérios propostos para o teste de regressão**

- [ ] Remover “Eu” da saída sem mudar TTR de 0,75 nem a razão pronominal de 0,5.
- [ ] Repetir pela métrica direta e pela categoria com o mesmo pool.

[Controle e saídas](reproducao/controles/118.md)

### [#119 · Inspeção de hiperônimos](https://github.com/galdutro13/nilcmetrix/issues/119)

**Agravado · grau A · Compatibilidade · efeito misto**

| Versão | Observação |
|---|---|
| Original (`5416e43`) | Com etiquetas fixas, “Dorme” dá zero e lista vazia. “Quero dormir” dá 2 e mostra dormir. Um VAUX já aparece indevidamente na inspeção. |
| Corrigida (`a0d1f26`) | “Dorme” dá 2 com lista vazia. “Quero dormir” dá 1, mas a lista só explica o valor 2. O VAUX continua. |

A cobertura do cálculo melhorou sem atualização equivalente da inspeção. A divergência cresceu. Commit relacionado [`9350f4d`](https://github.com/galdutro13/nilcmetrix/commit/9350f4d3075df4b428ecdc67122033cf32ec502d).

A transição foi localizada entre revisões consecutivas para o efeito indicado.

**Recomendação**

Usar na inspeção a mesma seleção de verbos e valores da métrica.

**Critérios propostos para o teste de regressão**

- [ ] Explicar a média de “Dorme cedo.” e “Quero dormir.” com as ocorrências mostradas.
- [ ] Excluir VAUX da inspeção quando excluído da média e conferir os dois etiquetadores.

[Controle e saídas](reproducao/controles/119.md)
