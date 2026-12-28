# Auditoria diferencial do NILC-Metrix
28 de dezembro de 2026 · [Original A](https://github.com/galdutro13/nilcmetrix/tree/5416e430747530e0054a45259329a306d37c8b69) → [Corrigida B](https://github.com/galdutro13/nilcmetrix/tree/a0d1f264e12a2d1ae668ac39283bf40702597a84) · [PR 84](https://github.com/galdutro13/nilcmetrix/pull/84)

**Uma das 35 falhas surgiu no comportamento central testado. Outras seis ficaram mais abrangentes ou passaram a produzir uma saída incorreta em vez de interromper a execução.** A regressão mais direta é a #110. As seis ampliações merecem revisão localizada. Nenhuma das quatro mitigações elimina a respectiva falha.

| Classificação principal | Total | Issues |
|---|---:|---|
| Introduzido | 1 | #110 |
| Agravado | 6 | #86, #111, #115, #117, #118, #119 |
| Mitigado | 4 | #96, #100, #114, #116 |
| Preservado | 24 | #85, #87, #88, #89, #90, #91, #92, #93, #94, #95, #97, #98, #99, #101, #102, #103, #104, #105, #106, #107, #108, #109, #112, #113 |


## Consulta

[Relatório](relatorio.md) · [Matriz em CSV](matriz.csv) · [Método e resultados](metodologia.md) · [Limitações](limitacoes.md) · [Reprodução](reproducao/README.md) · [Commits](commits.csv) · [Manifesto](SHA256SUMS)

A classificação principal conta cada issue uma vez. A coluna de efeito misto identifica casos com diferenças entre subcasos. Os graus indicam a base empírica da comparação. Cada tema leva aos controles e resultados. O registro preserva a situação observada antes de eventuais correções futuras.

| Issue | Tema | Classificação | Grau | Misto |
|---|---|---|---|---|
| [#85](https://github.com/galdutro13/nilcmetrix/issues/85) | [Anáfora concorrente](reproducao/controles/85.md) | Preservado | C | Não |
| [#86](https://github.com/galdutro13/nilcmetrix/issues/86) | [Lotes repetidos e vazios](reproducao/controles/86.md) | Agravado | A | Sim |
| [#87](https://github.com/galdutro13/nilcmetrix/issues/87) | [Colisão de chaves JSON](reproducao/controles/87.md) | Preservado | B | Não |
| [#88](https://github.com/galdutro13/nilcmetrix/issues/88) | [Chaves mutáveis no cache](reproducao/controles/88.md) | Preservado | C | Não |
| [#89](https://github.com/galdutro13/nilcmetrix/issues/89) | [Recursos públicos ignorados](reproducao/controles/89.md) | Preservado | C | Sim |
| [#90](https://github.com/galdutro13/nilcmetrix/issues/90) | [Sem sentenças](reproducao/controles/90.md) | Preservado | B | Não |
| [#91](https://github.com/galdutro13/nilcmetrix/issues/91) | [Normalização Unicode](reproducao/controles/91.md) | Preservado | B | Sim |
| [#92](https://github.com/galdutro13/nilcmetrix/issues/92) | [Consulta KenLM](reproducao/controles/92.md) | Preservado | B | Não |
| [#93](https://github.com/galdutro13/nilcmetrix/issues/93) | [Árvore compartilhada](reproducao/controles/93.md) | Preservado | C | Não |
| [#94](https://github.com/galdutro13/nilcmetrix/issues/94) | [Proposições de outro documento](reproducao/controles/94.md) | Preservado | C | Não |
| [#95](https://github.com/galdutro13/nilcmetrix/issues/95) | [Contexto antes do verbo](reproducao/controles/95.md) | Preservado | B | Não |
| [#96](https://github.com/galdutro13/nilcmetrix/issues/96) | [Projeções LSA redundantes](reproducao/controles/96.md) | Mitigado | A | Sim |
| [#97](https://github.com/galdutro13/nilcmetrix/issues/97) | [Gerúndios e particípios](reproducao/controles/97.md) | Preservado | B | Não |
| [#98](https://github.com/galdutro13/nilcmetrix/issues/98) | [Locuções discursivas](reproducao/controles/98.md) | Preservado | B | Não |
| [#99](https://github.com/galdutro13/nilcmetrix/issues/99) | [Janelas de negação](reproducao/controles/99.md) | Preservado | C | Não |
| [#100](https://github.com/galdutro13/nilcmetrix/issues/100) | [Sobreposição de conjunções](reproducao/controles/100.md) | Mitigado | B | Sim |
| [#101](https://github.com/galdutro13/nilcmetrix/issues/101) | [Validação silábica](reproducao/controles/101.md) | Preservado | B | Não |
| [#102](https://github.com/galdutro13/nilcmetrix/issues/102) | [Léxico lógico editável](reproducao/controles/102.md) | Preservado | C | Não |
| [#103](https://github.com/galdutro13/nilcmetrix/issues/103) | [Amostra de adjetivos](reproducao/controles/103.md) | Preservado | B | Não |
| [#104](https://github.com/galdutro13/nilcmetrix/issues/104) | [Frequências com caixa mista](reproducao/controles/104.md) | Preservado | B | Não |
| [#105](https://github.com/galdutro13/nilcmetrix/issues/105) | [Aspas no script mínimo](reproducao/controles/105.md) | Preservado | C | Não |
| [#106](https://github.com/galdutro13/nilcmetrix/issues/106) | [Marcador literal](reproducao/controles/106.md) | Preservado | C | Não |
| [#107](https://github.com/galdutro13/nilcmetrix/issues/107) | [Quebra CR isolada](reproducao/controles/107.md) | Preservado | B | Sim |
| [#108](https://github.com/galdutro13/nilcmetrix/issues/108) | [Expulsão e dependências](reproducao/controles/108.md) | Preservado | C | Sim |
| [#109](https://github.com/galdutro13/nilcmetrix/issues/109) | [Pontuação interna](reproducao/controles/109.md) | Preservado | B | Sim |
| [#110](https://github.com/galdutro13/nilcmetrix/issues/110) | [Ênclise com etiqueta pronominal](reproducao/controles/110.md) | Introduzido | A | Sim |
| [#111](https://github.com/galdutro13/nilcmetrix/issues/111) | [Vetores LSA graváveis](reproducao/controles/111.md) | Agravado | A | Sim |
| [#112](https://github.com/galdutro13/nilcmetrix/issues/112) | [Retenção de prefixos](reproducao/controles/112.md) | Preservado | B | Não |
| [#113](https://github.com/galdutro13/nilcmetrix/issues/113) | [Ponto após anotação XML](reproducao/controles/113.md) | Preservado | B | Sim |
| [#114](https://github.com/galdutro13/nilcmetrix/issues/114) | [Falhas do motor viram zero](reproducao/controles/114.md) | Mitigado | C | Sim |
| [#115](https://github.com/galdutro13/nilcmetrix/issues/115) | [Revisão vazia](reproducao/controles/115.md) | Agravado | A | Sim |
| [#116](https://github.com/galdutro13/nilcmetrix/issues/116) | [Classes ausentes no DELAF](reproducao/controles/116.md) | Mitigado | B | Sim |
| [#117](https://github.com/galdutro13/nilcmetrix/issues/117) | [Colisão de cabeçalhos](reproducao/controles/117.md) | Agravado | A | Sim |
| [#118](https://github.com/galdutro13/nilcmetrix/issues/118) | [Lista de palavras emprestada](reproducao/controles/118.md) | Agravado | A | Sim |
| [#119](https://github.com/galdutro13/nilcmetrix/issues/119) | [Inspeção de hiperônimos](reproducao/controles/119.md) | Agravado | A | Sim |

## Onde revisar primeiro


1. **#110**. Testar o ramo pronominal de 83e03e5 com etiquetas fixas e o analisador OpenNLP. Preservar os ganhos de denominador em V e N.
2. **#86, #117 e #118**. Proteger a cardinalidade, os nomes de coluna e a independência das listas. Há risco de perda silenciosa em consumidores que agora conseguem exportar ou ler resultados.
3. **#115 e #119**. Distinguir revisão ausente de revisão explicitamente vazia e alinhar os exemplos de hiperônimos com os verbos efetivamente pontuados.
4. **#111, #85, #93, #94 e #108**. Separar os riscos de modificação pelo consumidor dos que exigem concorrência. A classificação histórica não reduz a gravidade operacional dos problemas antigos.
