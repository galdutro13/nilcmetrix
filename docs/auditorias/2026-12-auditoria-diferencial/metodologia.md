# Método e resultados quantitativos


A unidade é a issue. **Introduzido** exige que A passe no controle específico e B falhe. **Agravado** inclui falha antiga exposta por nova via, perda silenciosa no lugar de exceção ou mais saídas contaminadas. **Mitigado** exige redução parcial no controle comparável, inclusive por diminuição das rotas que ocultam erros. **Preservado** indica que o mecanismo e o efeito central permanecem, mesmo havendo ganhos ou perdas laterais. Os casos mistos estão discriminados abaixo. A gravidade no CSV vem da segunda auditoria e independe da classificação diferencial.

A avaliação prioriza a saída descrita na issue. Em #96, #100 e #116 há um critério quantitativo explícito para a grade pareada. Nas #91 e #107, contar células diferentes mede propagação, sem determinar a qualidade das métricas que mudaram. Nas #86, #115, #117 e #118, a classificação sinaliza uma nova manifestação relevante mesmo quando a interface melhorou em outros aspectos. Em #108, o histórico errado de dependências é novo e a leitura desatualizada é anterior. Contando mecanismos ou rotas separadamente, haveria mais de uma novidade. Os totais não são uma taxa de regressão do PR.


## Grau de evidência

- **A** — Contraste pareado e transição isolada entre commits consecutivos para a manifestação indicada.
- **B** — Reprodução pareada com mecanismo identificado, sem isolar todas as alterações responsáveis pelo efeito.
- **C** — O contraste depende de intervenção, como intercalar leituras, substituir recursos ou adaptar a chamada para tornar as interfaces comparáveis.
- **D** — Indício apenas estático ou indireto. Nenhum caso recebeu este grau.

Quando há isolamento entre commits, o grau A tem precedência. Um ajuste mecânico para localizar uma coluna não rebaixa a evidência. O grau é independente da severidade. A marca adicional de efeito misto registra diferenças entre rotas, tipos de entrada ou impactos derivados, inclusive quando o defeito central foi preservado.

## Medidas de alcance


| Controle | A | B | Interpretação |
|---|---:|---:|---|
| NFD contra NFC | 937 | 935 | 928 células comuns, 9 exclusivas de A e 7 de B |
| CR contra LF | 116 | 110 | 110 comuns, 6 exclusivas de A |
| Repetição sem perturbação | 0 | 0 | Controle de estabilidade |
| Erro absoluto do cosseno acima de 0,01 | 2.704 | 2.185 | 4.218 comparações, erro médio absoluto de 0,03524 para 0,03125 |
| Proporções de conjunções acima de 1 | 45 | 40 | 155 combinações de inventário e expressão |
| Lema divergente do candidato único da classe alvo | 45 | 35 | 112 ocorrências pareadas |

**Texto e representação.** São 12 arquivos de tests/inputs, 152 chaves comuns por arquivo e 1.824 posições por controle. Comparamos os valores públicos em cada versão contra sua própria base. Não há ponderação por gênero nem inferência populacional. A lista exata das mudanças exclusivas está em [sensibilidade.csv](resultados/sensibilidade.csv), coluna efeito. Os textos de regressão são os mesmos nos dois commits.

**LSA.** Para 38 palavras distintas tomadas duas a duas, repetimos a primeira 3, 6 e 10 vezes na segunda sentença. Uma repetição não deveria adicionar direção. A referência é o módulo do cosseno dos vetores em precisão dupla. O critério de 0,01 descreve magnitude, sem pretensão de limiar linguístico. Os totais por repetição são 897 → 509, 840 → 688 e 967 → 988. O maior erro cai de 0,56194 para 0,29108. A grade em ae4e2a1, pai de a60531f, coincide integralmente com A. [Comparações](resultados/projecoes.csv).

**Conjunções.** Aplicamos as duas métricas à união dos inventários por família, com segmentação controlada por espaços. As fáceis têm 18 excessos nas duas versões. Nas difíceis, 27 caem para 22. A [tabela](resultados/conjuncoes.csv) usa a ordem da união por família. Os exemplos identificam os casos discutidos. O inventário completo fica no recurso externo.

**DELAF.** Nos 12 textos, 44 → 35 divergências entre 59 particípios com verbo único e 1 → 0 entre 53 nomes próprios com candidato único. Comparamos PCP com V e NPROP com N+Pr. É um controle de compatibilidade de classes, sem anotação humana. “Andes” é um controle adicional fora desse denominador. A consulta em A usa a primeira linha sem ordem garantida. B ordena por lema e classe, mas a busca geral ainda pode ignorar a classe correta. [Ocorrências](resultados/lemas.csv).
