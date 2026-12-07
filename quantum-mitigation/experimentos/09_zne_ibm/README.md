# Experimento 9 · A extrapolação a ruído zero funciona na IBM, com poucas portas?

**Estado em 6 de dezembro de 2026:** sessão 1 de 3 executada e coletada. Pergunta, desenho e critérios foram escritos **antes de qualquer dado** (commit `67e31b3`). A Resposta curta e a Conclusão só serão escritas depois das 3 sessões.

**Onde e quando:** IBM, `ibm_fez`, na conta e instância novas (as mesmas do [experimento 8](../08_leitura_escala/README.md), parte B); 3 sessões em 3 dias diferentes (a primeira em 6 de dezembro de 2026); **2.000 shots por circuito** (o dobro dos outros experimentos, pelo motivo da seção *Poder do critério*).

## Resposta curta

*A escrever depois da execução.*

## Pergunta

A calibração de leitura corrige o erro de **leitura**, mas não o das **portas**: no [experimento 4](../04_calibracao_leitura/README.md) o PZ ajustado ficou em 0,953 nas três sessões, e os dados não dizem de onde vem esse resto. A extrapolação a ruído zero (ZNE, [explicação](../../fundamentos/tecnicas/zne.md)) aumenta o ruído das portas de propósito e prolonga a tendência até o ruído zero. No [experimento 6](../06_zne_simulado/README.md), no simulador, ela aproximou o PZ de 1 e aumentou o erro padrão. **Ela faz o mesmo no `ibm_fez`, onde o ruído real pode não crescer como o do modelo?** Este é o primeiro teste em computador real, com poucas portas, para saber se ela funciona onde deveria funcionar melhor. Escala e casos reais ficam para depois.

## Como será feito

- **Circuito:** GHZ conectado, nos fatores de ruído 1, 3 e 5 (o bloco de preparação U é repetido como U, U inverso, U), medido em Z (PZ) e em X (CX). **5 qubits** (qubits 0 a 4, os mesmos do experimento 4) é o foco; **3 qubits** (qubits 0 a 2) é uma sonda, o caso mais fácil.
- **Portas de 2 qubits** nos fatores 1, 3 e 5: 4, 12 e 20 em 5 qubits; 2, 6 e 10 em 3 qubits. O ensaio `--verificar --online` precisa mostrar **exatamente esses números** depois de compilar. Se mostrar menos, o compilador cancelou o par U⁻¹·U, o ruído a mais não existe, e o experimento não é enviado.
- **Ordem das técnicas:** primeiro a calibração de leitura, depois a ZNE. O erro de leitura não cresce com o fator de ruído, então a ZNE não o enxerga; cada fator é ajustado pela calibração da própria sessão e só então se ajusta a reta.
- **Calibração de leitura:** a matriz **completa** (32 calibrações em 5 qubits, 8 em 3), medida no mesmo job, como nos experimentos 4 e 6. A calibração **por qubit** entra só como sensibilidade, calculada das mesmas contagens, como valor pontual (sem incerteza).
- **Curva:** a reta de mínimos quadrados com os fatores 1, 3 e 5 é a principal. A reta só com os fatores 1 e 3 é a sensibilidade, declarada antes.
- **Referência:** o fator 1 do mesmo job (ajustado só pela leitura) e o valor ideal, 1. O experimento 4, de outro dia, não entra na comparação.
- **Controles:** 4 por tamanho, com resposta conhecida (zeros e uns em Z; todos em `+` e todos em `+` com o qubit 0 em `−`, em X), medidos no mesmo job e **não** usados na calibração.
- **Erro padrão e intervalo:** do bootstrap de 5.000 réplicas, que refaz a calibração, o ajuste e a extrapolação juntos ([indicadores](../../fundamentos/indicadores.md)). O ajustado e o extrapolado podem passar de 1, e não os recortamos.
- **Custo:** por sessão, 5 qubits: 6 GHZ (3 fatores × Z e X) + 32 calibrações + 4 controles = 42 circuitos; 3 qubits: 6 + 8 + 4 = 18. **60 circuitos × 2.000 shots = 120.000 medidas por sessão, 360.000 nas 3 sessões.** O número de medidas não é o tempo de uso da IBM.
- **Opções fixas** (como nos outros experimentos): desacoplamento dinâmico desligado, twirling desligado, `init_qubits` ligado, compilação nível 1 e semente 42. **Só os shots mudam**, de 1.000 para 2.000.

## Critérios, definidos antes de rodar

Valem para o **5 qubits**. O 3 qubits é sonda: a mesma regra é aplicada e reportada à parte, e **não decide** nada.

O **ganho** de uma sessão é `|ajustado no fator 1 − 1| − |ZNE − 1|`. Positivo é melhora. O módulo entra porque a ZNE pode passar de 1.

A ZNE **ajudou**, em PZ ou em CX (cada indicador é julgado à parte), se **todas** estas condições valem:

1. O **ganho é positivo em cada uma das 3 sessões**.
2. O **intervalo de 95% da média do ganho nas 3 sessões fica acima de zero**. O erro padrão da média é a raiz da soma dos quadrados dos 3 erros padrão, dividida por 3, e o intervalo é a média ± 1,96 erro padrão (aproximação normal).
3. A **curva é regular** em cada sessão: o ajustado cai de forma estrita com o fator (1 > 3 > 5). Se não cair, a extrapolação é marcada como **não confiável**.
4. Os **controles ficam a até 2 erros padrão de 1** depois do ajuste, nas 3 sessões.

A ZNE **piorou** se o ganho é negativo nas 3 sessões e o intervalo da média fica abaixo de zero. Nos demais casos, o resultado é **inconclusivo**.

**Sempre reportados ao lado do ganho:** a razão entre o erro padrão da ZNE e o do fator 1, e os circuitos e medidas. **Sensibilidade, fora do critério:** a reta com 2 pontos e a leitura por qubit. **Qualquer resultado entra no relatório**, inclusive "não ajudou" e "inconclusivo".

## Poder do critério

A primeira versão do critério pedia o intervalo de 95% do ganho acima de zero **em cada sessão**, com 1.000 shots. No simulador, onde o erro é conhecido e a ZNE funciona, isso quase nunca passaria: ela daria "inconclusivo" mesmo com a técnica funcionando. Por isso o critério passou a combinar as sessões, e o experimento usa 2.000 shots.

`poder.py` simula 9 sessões do 5 qubits em dois cenários, com 1.000 e com 2.000 shots, e conta quantas das 84 combinações de 3 sessões cumprem as condições 1 e 2. No cenário de **leitura e portas** a ZNE deve ajudar. No cenário **só de leitura** não há erro de portas, e ela não deve ajudar. A tabela completa está em [resultados/poder.md](resultados/poder.md), gerada pelo programa.

O poder do simulador vale para o modelo de ruído dele, que é sintético. Ele mostra que o critério **consegue** detectar uma melhora do tamanho esperada e que **não** a inventa quando não há erro de portas. Não garante o mesmo no computador real.

## Resultado

*Resultados parciais: **1 de 3 sessões** (2026-12-06, job `dcad8qg6hquc73a7b210`). Sem interpretação até as 3 sessões, como combinado. As tabelas são geradas por `python rodar.py 09 --analisar`, e a coluna "Resultado" da última tabela só vale com as 3 sessões.*

**ZNE em cada sessão** (ajustado pela leitura em cada fator, e o valor extrapolado):

<!-- TABELA:zne -->
| Sessão | n | Indicador | Portas de 2 qubits (fatores 1 / 3 / 5) | Ajustado, fator 1 | Ajustado, fator 3 | Ajustado, fator 5 | Após ZNE |
| --- | ---: | --- | --- | ---: | ---: | ---: | ---: |
| 2026-12-06_ibm_fez | 5 | PZ | 4 / 12 / 20 | 0,9558 ± 0,0108 | 0,9147 ± 0,0114 | 0,8643 ± 0,0120 | 0,9802 ± 0,0130 |
| 2026-12-07_ibm_fez | 5 | PZ | 4 / 12 / 20 | 0,9568 ± 0,0090 | 0,8860 ± 0,0101 | 0,8729 ± 0,0103 | 0,9681 ± 0,0107 |
| 2026-12-06_ibm_fez | 5 | CX | 4 / 12 / 20 | 1,0036 ± 0,0184 | 0,7223 ± 0,0239 | 0,3621 ± 0,0278 | 1,1771 ± 0,0243 |
| 2026-12-07_ibm_fez | 5 | CX | 4 / 12 / 20 | 0,9667 ± 0,0154 | 0,6332 ± 0,0228 | 0,1573 ± 0,0261 | 1,1927 ± 0,0216 |
| 2026-12-06_ibm_fez | 3 | PZ | 2 / 6 / 10 | 0,9921 ± 0,0064 | 0,9412 ± 0,0080 | 0,8945 ± 0,0088 | 1,0158 ± 0,0079 |
| 2026-12-07_ibm_fez | 3 | PZ | 2 / 6 / 10 | 0,9787 ± 0,0069 | 0,9397 ± 0,0080 | 0,9059 ± 0,0089 | 0,9960 ± 0,0084 |
| 2026-12-06_ibm_fez | 3 | CX | 2 / 6 / 10 | 0,9699 ± 0,0125 | 0,8031 ± 0,0174 | 0,5705 ± 0,0214 | 1,0807 ± 0,0171 |
| 2026-12-07_ibm_fez | 3 | CX | 2 / 6 / 10 | 0,9817 ± 0,0125 | 0,7633 ± 0,0189 | 0,4573 ± 0,0228 | 1,1274 ± 0,0178 |
<!-- /TABELA:zne -->

![Ajustado nos fatores 1, 3 e 5 e a ZNE no fator 0, por sessão](resultados/zne_ibm.png)

*Cada ponto é um indicador em uma sessão, com um erro padrão. Círculos azuis: ajustado pela leitura nos fatores 1, 3 e 5. Losangos laranja: o valor extrapolado ao fator 0. Linha tracejada: o ideal, 1.*

**Ganho da ZNE** (por sessão, e a média das sessões):

<!-- TABELA:ganho -->
| Sessão | n | Indicador | Ganho com módulo [IC 95%] | Erro padrão: ZNE / fator 1 | Curva regular |
| --- | ---: | --- | ---: | ---: | --- |
| 2026-12-06_ibm_fez | 5 | PZ | 0,024 [0,012; 0,035] | 1,20 | sim |
| 2026-12-07_ibm_fez | 5 | PZ | 0,011 [0,002; 0,021] | 1,19 | sim |
| **média das sessões** | 5 | PZ | **0,018 [0,010; 0,026]** |  |  |
| 2026-12-06_ibm_fez | 5 | CX | -0,174 [-0,199; -0,099] | 1,32 | sim |
| 2026-12-07_ibm_fez | 5 | CX | -0,159 [-0,227; -0,092] | 1,40 | sim |
| **média das sessões** | 5 | CX | **-0,166 [-0,208; -0,125]** |  |  |
| 2026-12-06_ibm_fez | 3 | PZ | -0,008 [-0,028; 0,017] | 1,24 | sim |
| 2026-12-07_ibm_fez | 3 | PZ | 0,017 [-0,004; 0,023] | 1,22 | sim |
| **média das sessões** | 3 | PZ | **0,005 [-0,009; 0,018]** |  |  |
| 2026-12-06_ibm_fez | 3 | CX | -0,051 [-0,106; 0,004] | 1,37 | sim |
| 2026-12-07_ibm_fez | 3 | CX | -0,109 [-0,157; -0,053] | 1,42 | sim |
| **média das sessões** | 3 | CX | **-0,080 [-0,118; -0,041]** |  |  |
<!-- /TABELA:ganho -->

**Controles independentes:**

<!-- TABELA:controles -->
| Sessão | n | Controle | Observado | Ajustado | (ajustado − 1) / erro padrão |
| --- | ---: | --- | ---: | ---: | ---: |
| 2026-12-06_ibm_fez | 5 | `00000` em Z | 0,9315 ± 0,0056 | 0,9938 ± 0,0086 | -0,7 |
| 2026-12-06_ibm_fez | 5 | `11111` em Z | 0,8420 ± 0,0082 | 1,0104 ± 0,0140 | 0,7 |
| 2026-12-06_ibm_fez | 5 | `+++++` em X | 0,9330 ± 0,0056 | 0,9956 ± 0,0084 | -0,5 |
| 2026-12-06_ibm_fez | 5 | `++++-` em X | 0,9250 ± 0,0059 | 1,0073 ± 0,0096 | 0,8 |
| 2026-12-06_ibm_fez | 3 | `000` em Z | 0,9620 ± 0,0043 | 1,0000 ± 0,0065 | -0,0 |
| 2026-12-06_ibm_fez | 3 | `111` em Z | 0,9415 ± 0,0052 | 0,9975 ± 0,0079 | -0,3 |
| 2026-12-06_ibm_fez | 3 | `+++` em X | 0,9625 ± 0,0042 | 1,0006 ± 0,0064 | 0,1 |
| 2026-12-06_ibm_fez | 3 | `++-` em X | 0,9510 ± 0,0048 | 1,0064 ± 0,0075 | 0,9 |
| 2026-12-07_ibm_fez | 5 | `00000` em Z | 0,9510 ± 0,0048 | 0,9940 ± 0,0072 | -0,8 |
| 2026-12-07_ibm_fez | 5 | `11111` em Z | 0,9060 ± 0,0065 | 1,0079 ± 0,0107 | 0,7 |
| 2026-12-07_ibm_fez | 5 | `+++++` em X | 0,9360 ± 0,0055 | 0,9778 ± 0,0078 | -2,9 |
| 2026-12-07_ibm_fez | 5 | `++++-` em X | 0,9335 ± 0,0056 | 1,0071 ± 0,0089 | 0,8 |
| 2026-12-07_ibm_fez | 3 | `000` em Z | 0,9655 ± 0,0041 | 0,9911 ± 0,0056 | -1,6 |
| 2026-12-07_ibm_fez | 3 | `111` em Z | 0,9340 ± 0,0056 | 1,0005 ± 0,0084 | 0,1 |
| 2026-12-07_ibm_fez | 3 | `+++` em X | 0,9685 ± 0,0039 | 0,9942 ± 0,0056 | -1,0 |
| 2026-12-07_ibm_fez | 3 | `++-` em X | 0,9580 ± 0,0045 | 1,0069 ± 0,0070 | 1,0 |
<!-- /TABELA:controles -->

**Sensibilidade, fora do critério:**

<!-- TABELA:sensibilidade -->
| Sessão | n | Indicador | ZNE, reta com 3 pontos | ZNE, reta com 2 pontos (1 e 3) | ZNE com leitura por qubit (valor pontual) |
| --- | ---: | --- | ---: | ---: | ---: |
| 2026-12-06_ibm_fez | 5 | PZ | 0,9802 ± 0,0130 | 0,9764 ± 0,0158 | 0,9768 |
| 2026-12-07_ibm_fez | 5 | PZ | 0,9681 ± 0,0107 | 0,9922 ± 0,0134 | 0,9741 |
| 2026-12-06_ibm_fez | 5 | CX | 1,1771 ± 0,0243 | 1,1442 ± 0,0298 | 1,1740 |
| 2026-12-07_ibm_fez | 5 | CX | 1,1927 ± 0,0216 | 1,1334 ± 0,0254 | 1,1893 |
| 2026-12-06_ibm_fez | 3 | PZ | 1,0158 ± 0,0079 | 1,0176 ± 0,0095 | 1,0146 |
| 2026-12-07_ibm_fez | 3 | PZ | 0,9960 ± 0,0084 | 0,9982 ± 0,0103 | 0,9984 |
| 2026-12-06_ibm_fez | 3 | CX | 1,0807 ± 0,0171 | 1,0533 ± 0,0200 | 1,0824 |
| 2026-12-07_ibm_fez | 3 | CX | 1,1274 ± 0,0178 | 1,0908 ± 0,0202 | 1,1234 |
<!-- /TABELA:sensibilidade -->

**Critérios, por sessão (na ordem das sessões):**

<!-- TABELA:criterios -->
| n | Indicador | Ganho positivo em cada sessão | Ganho médio [IC 95%] | Curva regular | Controles a 2 erros padrão | Resultado |
| --- | --- | --- | --- | --- | --- | --- |
| 5 (foco) | PZ | sim / sim | 0,018 [0,010; 0,026] | sim / sim | sim / não (só 2 de 3 sessões) | inconclusivo (só 2 de 3 sessões) |
| 5 (foco) | CX | não / não | -0,166 [-0,208; -0,125] | sim / sim | sim / não (só 2 de 3 sessões) | piorou (só 2 de 3 sessões) |
| 3 (sonda) | PZ | não / sim | 0,005 [-0,009; 0,018] | sim / sim | sim / sim (só 2 de 3 sessões) | inconclusivo (só 2 de 3 sessões) |
| 3 (sonda) | CX | não / não | -0,080 [-0,118; -0,041] | sim / sim | sim / sim (só 2 de 3 sessões) | piorou (só 2 de 3 sessões) |
<!-- /TABELA:criterios -->

## Conclusão e Próximo passo

*Depois dos dados.*

## Limites já conhecidos

- A ZNE é uma **extrapolação**: nenhum circuito com zero portas é executado, e o resultado depende da curva escolhida (a reta). Ela deixa um viés mesmo quando funciona, como no [experimento 6](../06_zne_simulado/README.md).
- O ruído real pode não crescer de forma regular com o número de portas. O critério de curva regular só avisa quando isso fica visível.
- O erro padrão da ZNE é maior que o do fator 1 (cerca de 1,2 vez, com 3 pontos).
- Um computador, três dias seguidos, um circuito (o GHZ) e poucas portas. **Nada aqui diz como a ZNE se comporta em circuitos maiores ou em outros problemas.**
- A conta e a instância da IBM são as novas, diferentes das dos experimentos 1 a 4.

## Arquivos

| Arquivo | Para que serve |
| --- | --- |
| `experimento.py` | A receita: circuitos, fatores, calibrações, controles, computador e número de sessões. |
| `poder.py` | Simula o critério no simulador (poder e falsos positivos). Gera `resultados/poder.md`. |
| `dados/AAAA-MM-DD_ibm_fez/` | Uma pasta por sessão: ficha (job, hora, qubits, opções, versões), circuitos e contagens. **Não se edita.** |
| `resultados/` | `poder.md`, e o que `python rodar.py 09 --analisar` gera: `resultados.json`, `tabelas.md` e `zne_ibm.png`. |

**Execução:** `python rodar.py 09 --enviar --computador ibm_fez` **envia jobs à IBM**, depois de você digitar a confirmação. Antes, `python rodar.py 09 --verificar --online` confere os circuitos sem enviar nada.

[Experimentos](../README.md)
