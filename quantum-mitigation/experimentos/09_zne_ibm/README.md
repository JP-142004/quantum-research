# Experimento 9 · A extrapolação a ruído zero funciona na IBM, com poucas portas?

**Estado em 6 de dezembro de 2026:** planejado. Pergunta, desenho e critérios foram escritos **antes de qualquer dado**, e **nada foi enviado à IBM**. A Resposta curta, o Resultado e a Conclusão só serão escritos depois das 3 sessões.

**Onde e quando (previsto):** IBM, `ibm_fez`, na conta e instância novas (as mesmas do [experimento 8](../08_leitura_escala/README.md), parte B); 3 sessões em 3 dias diferentes; **2.000 shots por circuito** (o dobro dos outros experimentos, pelo motivo da seção *Poder do critério*).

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

*Ainda não há sessões da IBM. As tabelas abaixo são geradas por `python rodar.py 09 --analisar` quando houver dados, e ficam vazias até lá.*

**ZNE em cada sessão** (ajustado pela leitura em cada fator, e o valor extrapolado):

<!-- TABELA:zne -->
<!-- /TABELA:zne -->

A figura `resultados/zne_ibm.png` (ajustado nos fatores 1, 3 e 5 e a ZNE no fator 0, por sessão, com um erro padrão; o ideal é a linha tracejada em 1) é gerada pelo mesmo comando e entra aqui depois dos dados.

**Ganho da ZNE** (por sessão, e a média das sessões):

<!-- TABELA:ganho -->
<!-- /TABELA:ganho -->

**Controles independentes:**

<!-- TABELA:controles -->
<!-- /TABELA:controles -->

**Sensibilidade, fora do critério:**

<!-- TABELA:sensibilidade -->
<!-- /TABELA:sensibilidade -->

**Critérios, por sessão (na ordem das sessões):**

<!-- TABELA:criterios -->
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
| `dados/AAAA-MM-DD_ibm_fez/` | Uma pasta por sessão: ficha (job, hora, qubits, opções, versões), circuitos e contagens. **Não se edita.** *(ainda não existem)* |
| `resultados/` | `poder.md` já existe; as tabelas e a figura das sessões da IBM são geradas por `python rodar.py 09 --analisar`. |

**Execução:** `python rodar.py 09 --enviar --computador ibm_fez` **envia jobs à IBM**, depois de você digitar a confirmação. Antes, `python rodar.py 09 --verificar --online` confere os circuitos sem enviar nada.

[Experimentos](../README.md)
