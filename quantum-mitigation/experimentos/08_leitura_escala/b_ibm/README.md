# Experimento 8, parte B · Na IBM, em 10 e 20 qubits, a calibração por qubit leva os indicadores perto do ideal?

**Estado em 26 de novembro de 2026:** executado em 3 sessões, nos dias 23, 24 e 25 de novembro de 2026, no `ibm_fez` (a **conta e a instância da IBM são novas**, diferentes das dos experimentos 1 a 4). Cada circuito foi medido 1.000 vezes por sessão. O job e a hora de cada sessão estão em `dados/*/ficha.json`. Cada envio teve a confirmação do Luiz no chat, depois de ele conferir o saldo de tempo do plano.

## Resposta curta

**Em 10 qubits, a calibração por qubit cumpriu o que definimos antes, com uma ressalva. Em 20 qubits, não.** O GHZ conectado melhorou nos dois tamanhos e nas 3 sessões, e os erros conjuntos entre qubits não foram rejeitados em nenhum caso. Em 10 qubits, os controles ficaram a até 2 erros padrão de 1 nas 3 sessões. Em 20 qubits, passaram em só 1 de 3, e o PZ ajustado ficou em cerca de 0,78, longe de 1. A verificação de dependência do estado dos vizinhos ficou **inconclusiva nas 6 comparações**: nenhuma diferença foi encontrada, mas também não foi mostrada a ausência. Independência **não rejeitada** não é independência confirmada.

## Pergunta

Em 20 qubits a matriz completa de calibração não existe (seriam 2²⁰ calibrações). A calibração por qubit é o que cabe. Com ela, o GHZ conectado de 10 e de 20 qubits fica perto do ideal? E a hipótese de que cada qubit lê sem influência dos vizinhos aguenta?

## Como foi feito (plano e execução)

- **Computador:** `ibm_fez`, como nos experimentos 1 a 4. **3 sessões em dias diferentes**, como no 4.
- **Em cada sessão e para n = 10 e n = 20:** GHZ conectado em Z e em X; **4 calibrações**: `00…0`, `11…1`, `0101…` e `1010…`; 4 controles independentes (zeros e uns em Z; todos em `+` e todos em `+` com o qubit 0 em `−`, em X). 10 circuitos por tamanho, 20 por sessão, 20.000 medidas por sessão.
- **Por que 4 calibrações:** `00…0` e `11…1` dão a tabela 2 × 2 de cada qubit. `0101…` e `1010…` dão a tabela do mesmo qubit com os vizinhos em outro estado: se a tabela mudar entre os dois grupos, a leitura de um qubit depende do estado dos vizinhos.
- **Duas formas de os qubits não serem independentes, duas verificações.** (1) *Dependência do estado dos vizinhos*: compara as tabelas dos dois grupos de calibração. (2) *Erros que acontecem juntos*, mesmo sem depender do estado (como na parte A): compara, em `00…0` e em `11…1`, a variância do número de erros por medida com a soma das variâncias de cada qubit (código em `mitigacao/leitura_independencia.py`). **A verificação (1) não enxerga a (2)**: na parte A, o erro conjunto muda os dois grupos do mesmo jeito. Por isso a (2) existe.
- **Resultados que serão olhados:** (1) a verificação de erros conjuntos; (2) a tabela de cada qubit nos dois grupos de calibração, com a diferença e o intervalo de 95%; (3) PZ e CX do GHZ, observados e ajustados; (4) os controles depois do ajuste.
- **Limite já conhecido:** em 20 qubits não há a matriz completa como referência. A conferência é só pelos controles e pelas verificações de independência, que é mais fraca que a do experimento 7. A verificação (1) ainda não foi testada em simulador: o simulador não tem erro que dependa do estado dos vizinhos.
- **Antes de qualquer envio:** `python rodar.py 08b --verificar --online` para conferir que o GHZ, as calibrações e os controles de cada tamanho usam os **mesmos qubits físicos** e quantas portas de dois qubits cada circuito tem. A verificação local já confere que todos os circuitos dão o resultado ideal declarado.

### Critérios, definidos antes do envio

Propostos em 22/11/2026 e adotados quando o Luiz pediu para seguir. Se ele quiser mudar algum, tem que ser **antes** da primeira sessão.

| O quê | Regra proposta |
| --- | --- |
| Erros conjuntos, por tamanho e sessão | **Não rejeitada** se o p-valor for > 0,01 em `00…0` e em `11…1`; **rejeitada** se for ≤ 0,001 em qualquer um; entre os dois, **inconclusivo** (olhar os pares). Com 12 verificações no total, 1 delas em 100 cai abaixo de 0,01 por acaso. |
| Dependência dos vizinhos | A diferença entre as tabelas dos dois grupos, por qubit, dentro de ±0,02 com 95% de confiança (a margem provisória do experimento 7, ainda sem justificativa). |
| GHZ ajustado | O mesmo critério do experimento 4: nas 3 sessões, mais perto de 1 que o observado, com o intervalo de 95% do ganho acima de zero. |
| Controles | Cada controle ajustado a no máximo 2 erros padrão de 1, como no experimento 4. |

Se a independência for rejeitada, o ajuste por qubit não vale para aquele tamanho e o relatório diz isso, mesmo que o GHZ melhore.

## Teste prévio da verificação de independência (sem IBM)

Tabela gerada por `piloto.py` com dados que já existem: as sessões da parte A (onde sabemos que o cenário `leitura_correlacionada` tem erro conjunto) e as do [experimento 4](../../04_calibracao_leitura/README.md) (IBM, 5 qubits). **T** é o excesso de variância; a coluna seguinte é o T que se esperaria com os qubits embaralhados (sem ligação entre eles); o p-valor vem de 1.000 embaralhamentos (o menor possível é 0,001). A última coluna é o par de qubits com mais erros juntos.

<!-- TABELA:piloto -->
| Origem | Sessão · estado | Taxa de erro por qubit | T | T com qubits embaralhados | p-valor | Par com mais erros juntos |
| --- | --- | ---: | ---: | --- | ---: | --- |
| A · simulador, 10 qubits | leitura_bloco_01 · zeros | 0,029 | 0,015 | 0,000 ± 0,012 | 0,130 | 5–7: 4 (esperado 1,3) |
| A · simulador, 10 qubits | leitura_bloco_01 · uns | 0,040 | -0,009 | 0,000 ± 0,016 | 0,741 | 3–7: 5 (esperado 1,9) |
| A · simulador, 10 qubits | leitura_bloco_02 · zeros | 0,030 | 0,034 | 0,000 ± 0,012 | 0,011 | 2–6: 5 (esperado 1,1) |
| A · simulador, 10 qubits | leitura_bloco_02 · uns | 0,038 | -0,004 | -0,000 ± 0,015 | 0,605 | 3–9: 5 (esperado 2,5) |
| A · simulador, 10 qubits | leitura_bloco_03 · zeros | 0,030 | 0,015 | 0,000 ± 0,012 | 0,134 | 0–6: 5 (esperado 2,3) |
| A · simulador, 10 qubits | leitura_bloco_03 · uns | 0,039 | -0,004 | -0,001 ± 0,016 | 0,608 | 4–9: 8 (esperado 3,4) |
| A · simulador, 10 qubits | leitura_correlacionada_bloco_01 · zeros | 0,058 | 0,294 | 0,001 ± 0,023 | 0,001 | 8–9: 34 (esperado 2,3) |
| A · simulador, 10 qubits | leitura_correlacionada_bloco_01 · uns | 0,064 | 0,209 | 0,001 ± 0,024 | 0,001 | 8–9: 38 (esperado 7,4) |
| A · simulador, 10 qubits | leitura_correlacionada_bloco_02 · zeros | 0,059 | 0,294 | 0,001 ± 0,023 | 0,001 | 8–9: 37 (esperado 2,5) |
| A · simulador, 10 qubits | leitura_correlacionada_bloco_02 · uns | 0,067 | 0,271 | 0,002 ± 0,026 | 0,001 | 6–7: 37 (esperado 5,1) |
| A · simulador, 10 qubits | leitura_correlacionada_bloco_03 · zeros | 0,058 | 0,286 | 0,001 ± 0,024 | 0,001 | 2–3: 37 (esperado 3,8) |
| A · simulador, 10 qubits | leitura_correlacionada_bloco_03 · uns | 0,066 | 0,296 | 0,000 ± 0,026 | 0,001 | 8–9: 35 (esperado 6,9) |
| Experimento 4 · IBM, 5 qubits | 2026-11-08_ibm_fez · zeros | 0,015 | -0,001 | -0,000 ± 0,002 | 0,806 | 1–3: 1 (esperado 0,7) |
| Experimento 4 · IBM, 5 qubits | 2026-11-08_ibm_fez · uns | 0,022 | 0,003 | -0,000 ± 0,004 | 0,289 | 1–3: 3 (esperado 1,0) |
| Experimento 4 · IBM, 5 qubits | 2026-11-09_ibm_fez · zeros | 0,009 | -0,001 | -0,000 ± 0,002 | 0,979 | 0–2: 0 (esperado 0,0) |
| Experimento 4 · IBM, 5 qubits | 2026-11-09_ibm_fez · uns | 0,022 | -0,007 | 0,000 ± 0,004 | 0,947 | 1–3: 1 (esperado 0,7) |
| Experimento 4 · IBM, 5 qubits | 2026-11-10_ibm_fez · zeros | 0,015 | 0,001 | 0,000 ± 0,003 | 0,501 | 0–1: 1 (esperado 0,1) |
| Experimento 4 · IBM, 5 qubits | 2026-11-10_ibm_fez · uns | 0,024 | 0,001 | -0,000 ± 0,004 | 0,352 | 0–2: 1 (esperado 0,1) |
<!-- /TABELA:piloto -->

**O que o teste mostra.** No simulador com erro conjunto, os 6 casos deram p = 0,001 e T de 0,21 a 0,30, com um par vizinho no topo: a verificação detecta uma correlação de 0,03. Sem erro conjunto, os p-valores foram de 0,011 a 0,741 (um valor baixo em 6, o que o acaso explica). Nas 3 sessões reais do experimento 4, de 0,29 a 0,98: **nenhum sinal de erros conjuntos em 5 qubits**. Limite: as taxas de erro reais são pequenas (0,9% a 2,4% por qubit, contra 3% a 7% no simulador), então o teste detecta correlações grandes e não garante a ausência de correlações pequenas.

## Como executar

Na máquina do Luiz, a partir de `quantum-mitigation/` (com a conta IBM salva):

1. `python rodar.py 08b --verificar --online`: consulta o `ibm_fez`, mostra os qubits físicos e as portas de dois qubits de cada circuito. **Não envia nada.** Conferir que, em cada tamanho, os circuitos usam os mesmos qubits.
2. `python rodar.py 08b --enviar --computador ibm_fez`: mostra os 20 circuitos (20.000 medidas) e só envia depois de digitar `ENVIAR`. Cria a pasta `dados/AAAA-MM-DD_ibm_fez/` com a ficha (o job fica registrado).
3. `python rodar.py 08b --coletar --sessao AAAA-MM-DD_ibm_fez`: grava as contagens quando o job terminar.
4. Repetir os passos 1 a 3 **em mais dois dias diferentes** (3 sessões, como no experimento 4).
5. `python experimentos/08_leitura_escala/b_ibm/analisar.py`: gera `resultados/` e preenche as tabelas abaixo. Com menos de 3 sessões, a tabela de critérios avisa.

A análise para se calibrações e circuitos de um tamanho usarem qubits diferentes. Ela foi testada com sessões do simulador de 5 e 10 qubits (o simulador não faz 20), incluindo o cenário com erro conjunto: com erro independente, a verificação 2 não rejeita e o GHZ de 10 qubits chega a 1; com erro conjunto, rejeita e o ajuste passa de 1, como na [parte A](../a_simulador/README.md).

## Resultado

Computador `ibm_fez`; sessões de 23, 24 e 25 de novembro de 2026. **Observado** é a contagem direta; **ajustado** é a estimativa depois da calibração por qubit, e o ajustado "(2 estados)" usa só `00…0` e `11…1`, e o "(4 estados)" usa também `0101…` e `1010…`. As tabelas saem dos dados por `analisar.py`. Antes de cada envio, o ensaio `--verificar --online` mostrou que, em cada tamanho, o GHZ, as calibrações e os controles usam os mesmos qubits físicos, e que esses qubits foram os mesmos nas 3 sessões (10 qubits: 0 a 6, 16, 22 e 23; 20 qubits: 0 a 8, 16, 17, 20 a 26, 36 e 37). O GHZ conectado tem 9 portas de 2 qubits em 10 qubits e 19 em 20.

**Erros conjuntos (verificação 2).**

<!-- TABELA:independencia -->
| Sessão | n | Estado | Taxa de erro | T | p-valor | Pares com mais erros juntos (observado/esperado) |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| 2026-11-23_ibm_fez | 10 | zeros | 0,008 | -0,000 | 0,672 | 6–8: 2/0,6, 0–1: 0/0,0 |
| 2026-11-23_ibm_fez | 10 | uns | 0,021 | -0,006 | 0,795 | 4–6: 2/0,8, 3–4: 3/1,8 |
| 2026-11-23_ibm_fez | 20 | zeros | 0,007 | 0,008 | 0,065 | 9–12: 2/0,0, 12–16: 2/0,2 |
| 2026-11-23_ibm_fez | 20 | uns | 0,018 | -0,031 | 0,981 | 3–13: 6/3,3, 12–14: 2/0,6 |
| 2026-11-24_ibm_fez | 10 | zeros | 0,010 | -0,004 | 0,880 | 0–2: 1/0,1, 0–8: 1/0,4 |
| 2026-11-24_ibm_fez | 10 | uns | 0,016 | 0,008 | 0,114 | 5–6: 3/0,4, 2–4: 2/0,3 |
| 2026-11-24_ibm_fez | 20 | zeros | 0,015 | 0,008 | 0,251 | 3–7: 4/1,8, 7–17: 2/0,5 |
| 2026-11-24_ibm_fez | 20 | uns | 0,024 | -0,021 | 0,879 | 3–12: 5/3,5, 2–7: 2/0,6 |
| 2026-11-25_ibm_fez | 10 | zeros | 0,011 | 0,001 | 0,414 | 0–8: 2/1,0, 6–9: 1/0,2 |
| 2026-11-25_ibm_fez | 10 | uns | 0,017 | 0,001 | 0,375 | 0–6: 4/1,0, 3–6: 2/0,3 |
| 2026-11-25_ibm_fez | 20 | zeros | 0,010 | -0,004 | 0,697 | 5–18: 4/1,3, 9–14: 1/0,0 |
| 2026-11-25_ibm_fez | 20 | uns | 0,016 | 0,011 | 0,246 | 14–19: 4/1,1, 5–16: 3/0,8 |
<!-- /TABELA:independencia -->

**Dependência do estado dos vizinhos (verificação 1).**

<!-- TABELA:contexto -->
| Sessão | n | Maior diferença | Equivalentes | Inconclusivas | Diferentes | Resultado |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 2026-11-23_ibm_fez | 10 | 0,013 | 17 | 3 | 0 | inconclusivo |
| 2026-11-23_ibm_fez | 20 | 0,011 | 35 | 5 | 0 | inconclusivo |
| 2026-11-24_ibm_fez | 10 | 0,009 | 19 | 1 | 0 | inconclusivo |
| 2026-11-24_ibm_fez | 20 | 0,026 | 34 | 6 | 0 | inconclusivo |
| 2026-11-25_ibm_fez | 10 | 0,015 | 16 | 4 | 0 | inconclusivo |
| 2026-11-25_ibm_fez | 20 | 0,018 | 36 | 4 | 0 | inconclusivo |
<!-- /TABELA:contexto -->

**GHZ conectado: observado e ajustado.** Ganho = |observado − 1| − |ajustado − 1| (positivo é melhora).

<!-- TABELA:ghz -->
| Sessão | n | Indicador | Observado | Ajustado (2 estados) | Ganho [IC 95%] | Ajustado (4 estados) |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| 2026-11-23_ibm_fez | 10 | PZ | 0,7820 ± 0,0129 | 0,8986 ± 0,0170 | 0,117 [0,101; 0,134] | 0,8970 ± 0,0160 |
| 2026-11-23_ibm_fez | 10 | CX | 0,6640 ± 0,0235 | 0,8920 ± 0,0351 | 0,228 [0,195; 0,265] | 0,8862 ± 0,0331 |
| 2026-11-23_ibm_fez | 20 | PZ | 0,6160 ± 0,0153 | 0,7894 ± 0,0222 | 0,173 [0,153; 0,195] | 0,7805 ± 0,0208 |
| 2026-11-23_ibm_fez | 20 | CX | 0,5160 ± 0,0269 | 0,8670 ± 0,0491 | 0,351 [0,301; 0,406] | 0,8469 ± 0,0458 |
| 2026-11-24_ibm_fez | 10 | PZ | 0,8050 ± 0,0124 | 0,9155 ± 0,0162 | 0,110 [0,096; 0,127] | 0,9180 ± 0,0153 |
| 2026-11-24_ibm_fez | 10 | CX | 0,7220 ± 0,0221 | 0,9370 ± 0,0326 | 0,215 [0,184; 0,247] | 0,9414 ± 0,0310 |
| 2026-11-24_ibm_fez | 20 | PZ | 0,5250 ± 0,0160 | 0,7834 ± 0,0273 | 0,258 [0,231; 0,290] | 0,7863 ± 0,0262 |
| 2026-11-24_ibm_fez | 20 | CX | 0,4440 ± 0,0283 | 0,9903 ± 0,0699 | 0,546 [0,377; 0,561] | 0,9991 ± 0,0670 |
| 2026-11-25_ibm_fez | 10 | PZ | 0,7960 ± 0,0128 | 0,9204 ± 0,0170 | 0,124 [0,108; 0,141] | 0,9238 ± 0,0161 |
| 2026-11-25_ibm_fez | 10 | CX | 0,7360 ± 0,0214 | 0,9892 ± 0,0334 | 0,253 [0,170; 0,270] | 0,9965 ± 0,0312 |
| 2026-11-25_ibm_fez | 20 | PZ | 0,6020 ± 0,0156 | 0,7796 ± 0,0227 | 0,178 [0,157; 0,200] | 0,7832 ± 0,0219 |
| 2026-11-25_ibm_fez | 20 | CX | 0,4640 ± 0,0280 | 0,7853 ± 0,0506 | 0,321 [0,272; 0,376] | 0,7914 ± 0,0495 |
<!-- /TABELA:ghz -->

![GHZ conectado de 10 e de 20 qubits, observado e ajustado, em cada sessão](resultados/ghz_10_e_20_qubits.png)

*Cada ponto é um indicador em uma sessão, com um erro padrão. Quadrado vazado: observado. Círculo cheio verde: ajustado pela calibração por qubit. Linha tracejada: o ideal, 1.*

**Controles independentes.**

<!-- TABELA:controles -->
| Sessão | n | Controle | Observado | Ajustado (2 estados) | (ajustado − 1) / erro padrão |
| --- | ---: | --- | ---: | ---: | ---: |
| 2026-11-23_ibm_fez | 10 | `0000000000` em Z | 0,9270 ± 0,0081 | 1,0021 ± 0,0129 | 0,2 |
| 2026-11-23_ibm_fez | 10 | `1111111111` em Z | 0,8300 ± 0,0119 | 1,0272 ± 0,0211 | 1,3 |
| 2026-11-23_ibm_fez | 10 | `++++++++++` em X | 0,9200 ± 0,0086 | 0,9942 ± 0,0131 | -0,4 |
| 2026-11-23_ibm_fez | 10 | `+++++++++-` em X | 0,9070 ± 0,0092 | 1,0066 ± 0,0152 | 0,4 |
| 2026-11-23_ibm_fez | 20 | `00000000000000000000` em Z | 0,8710 ± 0,0108 | 1,0044 ± 0,0183 | 0,2 |
| 2026-11-23_ibm_fez | 20 | `11111111111111111111` em Z | 0,7020 ± 0,0143 | 1,0234 ± 0,0287 | 0,8 |
| 2026-11-23_ibm_fez | 20 | `++++++++++++++++++++` em X | 0,8350 ± 0,0116 | 0,9620 ± 0,0185 | -2,1 |
| 2026-11-23_ibm_fez | 20 | `+++++++++++++++++++-` em X | 0,8280 ± 0,0118 | 0,9797 ± 0,0198 | -1,0 |
| 2026-11-24_ibm_fez | 10 | `0000000000` em Z | 0,8960 ± 0,0096 | 0,9890 ± 0,0147 | -0,8 |
| 2026-11-24_ibm_fez | 10 | `1111111111` em Z | 0,8700 ± 0,0107 | 1,0208 ± 0,0184 | 1,1 |
| 2026-11-24_ibm_fez | 10 | `++++++++++` em X | 0,9030 ± 0,0094 | 0,9967 ± 0,0148 | -0,2 |
| 2026-11-24_ibm_fez | 10 | `+++++++++-` em X | 0,8970 ± 0,0095 | 1,0108 ± 0,0157 | 0,7 |
| 2026-11-24_ibm_fez | 20 | `00000000000000000000` em Z | 0,7320 ± 0,0140 | 1,0009 ± 0,0281 | 0,0 |
| 2026-11-24_ibm_fez | 20 | `11111111111111111111` em Z | 0,6140 ± 0,0154 | 1,0048 ± 0,0345 | 0,1 |
| 2026-11-24_ibm_fez | 20 | `++++++++++++++++++++` em X | 0,6990 ± 0,0147 | 0,9538 ± 0,0283 | -1,6 |
| 2026-11-24_ibm_fez | 20 | `+++++++++++++++++++-` em X | 0,7260 ± 0,0140 | 1,0036 ± 0,0283 | 0,1 |
| 2026-11-25_ibm_fez | 10 | `0000000000` em Z | 0,8750 ± 0,0105 | 0,9836 ± 0,0165 | -1,0 |
| 2026-11-25_ibm_fez | 10 | `1111111111` em Z | 0,8530 ± 0,0113 | 1,0148 ± 0,0192 | 0,8 |
| 2026-11-25_ibm_fez | 10 | `++++++++++` em X | 0,8600 ± 0,0109 | 0,9665 ± 0,0169 | -2,0 |
| 2026-11-25_ibm_fez | 10 | `+++++++++-` em X | 0,8760 ± 0,0104 | 1,0074 ± 0,0172 | 0,4 |
| 2026-11-25_ibm_fez | 20 | `00000000000000000000` em Z | 0,8160 ± 0,0123 | 1,0007 ± 0,0214 | 0,0 |
| 2026-11-25_ibm_fez | 20 | `11111111111111111111` em Z | 0,6890 ± 0,0145 | 0,9461 ± 0,0269 | -2,0 |
| 2026-11-25_ibm_fez | 20 | `++++++++++++++++++++` em X | 0,7860 ± 0,0134 | 0,9635 ± 0,0218 | -1,7 |
| 2026-11-25_ibm_fez | 20 | `+++++++++++++++++++-` em X | 0,7750 ± 0,0133 | 0,9709 ± 0,0227 | -1,3 |
<!-- /TABELA:controles -->

**Critérios, por sessão (na ordem das sessões).**

<!-- TABELA:criterios -->
| n | Erros conjuntos | Dependência dos vizinhos | GHZ melhorou (PZ e CX) | Controles a 2 erros padrão |
| --- | --- | --- | --- | --- |
| 10 | não rejeitada / não rejeitada / não rejeitada | inconclusivo / inconclusivo / inconclusivo | sim / sim / sim | sim / sim / sim |
| 20 | não rejeitada / não rejeitada / não rejeitada | inconclusivo / inconclusivo / inconclusivo | sim / sim / sim | não / sim / não |
<!-- /TABELA:criterios -->

## Conclusão

**Contra cada critério definido antes do envio:**

| Critério | 10 qubits | 20 qubits |
| --- | --- | --- |
| Erros conjuntos não rejeitados | **atendido** nas 3 sessões | **atendido** nas 3 sessões |
| Dependência dos vizinhos dentro de ±0,02 | **não atendido**: inconclusivo nas 3 | **não atendido**: inconclusivo nas 3 |
| GHZ ajustado mais perto de 1 (PZ e CX) | **atendido** nas 3 | **atendido** nas 3 |
| Controles a até 2 erros padrão de 1 | **atendido** nas 3 | **não atendido**: só 1 de 3 sessões |

1. **O GHZ melhorou em todos os casos.** O ganho (ajustado menos observado) teve o intervalo de 95% acima de zero nos 12 casos (2 tamanhos × 2 indicadores × 3 sessões). Em 10 qubits, o PZ foi de 0,78 a 0,81 para 0,899 a 0,920 e o CX de 0,66 a 0,74 para 0,892 a 0,989. Em 20 qubits, o PZ foi de 0,53 a 0,62 para 0,780 a 0,789, e o CX de 0,44 a 0,52 para 0,785 a 0,990.
2. **O que sobra depois do ajuste cresce com o tamanho.** O PZ ajustado foi de 0,953 em 5 qubits (experimento 4) para cerca de 0,91 em 10 e cerca de 0,78 em 20, com 4, 9 e 19 portas CX. É coerente com o erro das portas, o mesmo padrão que o [experimento 5](../../05_validacao_simulada/README.md) mostra no simulador, mas estes dados não medem o erro das portas à parte, e a causa não é identificada.
3. **O CX de 20 qubits tem pouca precisão:** 0,867 ± 0,049, 0,990 ± 0,070 e 0,785 ± 0,051 nas três sessões. A diferença entre sessões é do tamanho do erro padrão, então o CX de 20 qubits não permite dizer se o GHZ de 20 qubits chega perto do ideal.
4. **Os controles de 20 qubits.** Reprovaram em duas sessões, por pouco: o `++…+` em X ficou a −2,1 erros padrão de 1 no dia 23, e o `11…1` em Z a cerca de −2,0 no dia 25. Os controles em X de 20 qubits (2 por sessão) ficaram abaixo de 1 em 5 dos 6 casos (de 0,954 a 0,980). Os controles em X têm profundidade 7, contra 1 ou 2 em Z, e a calibração não corrige o erro dessas portas, mas os dados não separam essa explicação de outras.
5. **Erros conjuntos: nenhum sinal.** Em 12 verificações (3 sessões × 2 tamanhos × zeros e uns), o p-valor foi de 0,065 a 0,981, e nenhum ficou abaixo de 0,06. A verificação detecta correlações grandes: no piloto, o simulador com correlação de 0,03 por par deu p = 0,001. Com as taxas de erro reais de 0,7% a 2,4% por qubit, **não rejeitar não prova que não há correlação pequena**.
6. **Dependência dos vizinhos: nenhuma diferença encontrada, mas nada mostrado.** Das 180 comparações (uma por qubit e por estado, em 3 sessões), 157 ficaram equivalentes e 23, inconclusivas. Nenhuma deu "diferente". A maior diferença pontual foi 0,026 (20 qubits, dia 24); as demais, até 0,018. Alguns qubits aparecem como inconclusivos em várias sessões: a posição 3 em 10 qubits nas três sessões, e a 16 em 20 qubits nas três.
7. **As calibrações `0101…` e `1010…` pouco mudaram o resultado.** O ajustado com 4 estados difere do com 2 estados em no máximo 0,020 (CX de 20 qubits, dia 23), e em geral em menos de 0,01.

**Limites.**
- Em 20 qubits não há a matriz completa como referência. A conferência é só pelos controles e pelas verificações de independência, que é mais fraca que a do [experimento 7](../../07_leitura_fatorizada/README.md).
- A margem de ±0,02 continua **sem justificativa científica**, como no experimento 7.
- Um computador e três dias seguidos. A conta e a instância da IBM mudaram em relação aos experimentos 1 a 4.
- A verificação de dependência dos vizinhos não foi testada em simulador: o simulador não tem erro que dependa do estado dos vizinhos.
- Os valores ajustados são estimativas, e podem passar de 1 ou ficar abaixo de 0 em alguma componente (quasiprobabilidades). Não recortamos.

## Próximo passo

- **Justificar a margem de ±0,02 com os orientadores.** Ela decide se "inconclusivo" na dependência dos vizinhos pode virar "equivalente".
- **Ver se a posição 3 de 10 qubits e a 16 de 20 qubits** coincidem com os qubits físicos que já erram mais (o qubit 3 foi o pior leitor nos experimentos 2 e 4).
- **Se a dependência dos vizinhos importar:** mais medidas de calibração dos mesmos estados estreitariam os intervalos. Seria um experimento novo na IBM, só com a aprovação do Luiz.
- **Os controles em X de 20 qubits** pedem uma repetição com mais medidas, para ver se ficar abaixo de 1 é um padrão ou flutuação.

## Arquivos

| Arquivo | Para que serve |
| --- | --- |
| `experimento.py` | A receita. `python rodar.py 08b --verificar` confere os circuitos sem enviar nada. |
| `analisar.py` | Analisa as sessões da IBM (10 e 20 qubits) e gera `resultados/` e as tabelas deste relatório. Código em `mitigacao/leitura_ibm.py` e `leitura_ibm_saida.py`. |
| `dados/AAAA-MM-DD_ibm_fez/` | Uma pasta por sessão (23, 24 e 25 de novembro): ficha, circuitos e contagens. **Não se edita.** |
| `piloto.py` | Teste prévio da verificação de independência com dados que já existem. Gera `resultados/piloto_independencia.md` e `.json`. |
| `resultados/` | `resultados_ibm.json` (todos os números), `tabelas_ibm.md`, `ghz_10_e_20_qubits.png`, e a saída do `piloto.py`. Refeitos com `analisar.py`. |

**Execução:** IBM (`ibm_fez`). **Nada é enviado sem `--enviar` e sem a confirmação do Luiz.**

[Experimento 8](../README.md) · [Experimentos](../../README.md)
