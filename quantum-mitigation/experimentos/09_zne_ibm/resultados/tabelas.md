# Tabelas geradas dos dados (não editar à mão)

## sessoes

| Item | Indicador | 2026-12-06_ibm_fez |
| --- | --- | ---: |
| GHZ conectado, 5 qubits, base Z | PZ | 0,8485 → 0,9558 |
| GHZ conectado, 5 qubits, base Z, fator 3 | PZ | 0,8110 → 0,9147 |
| GHZ conectado, 5 qubits, base Z, fator 5 | PZ | 0,7650 → 0,8643 |
| GHZ conectado, 5 qubits, base X | CX | 0,7840 → 1,0036 |
| GHZ conectado, 5 qubits, base X, fator 3 | CX | 0,5620 → 0,7223 |
| GHZ conectado, 5 qubits, base X, fator 5 | CX | 0,2790 → 0,3621 |
| estado `00000`, 5 qubits (controle) | sucesso | 0,9315 → 0,9938 |
| estado `11111`, 5 qubits (controle) | sucesso | 0,8420 → 1,0104 |
| estado `+++++`, 5 qubits, base X (controle) | sucesso | 0,9330 → 0,9956 |
| estado `++++-`, 5 qubits, base X (controle) | sucesso | 0,9250 → 1,0073 |
| GHZ conectado, 3 qubits, base Z | PZ | 0,9455 → 0,9921 |
| GHZ conectado, 3 qubits, base Z, fator 3 | PZ | 0,8980 → 0,9412 |
| GHZ conectado, 3 qubits, base Z, fator 5 | PZ | 0,8535 → 0,8945 |
| GHZ conectado, 3 qubits, base X | CX | 0,8830 → 0,9699 |
| GHZ conectado, 3 qubits, base X, fator 3 | CX | 0,7310 → 0,8031 |
| GHZ conectado, 3 qubits, base X, fator 5 | CX | 0,5180 → 0,5705 |
| estado `000`, 3 qubits (controle) | sucesso | 0,9620 → 1,0000 |
| estado `111`, 3 qubits (controle) | sucesso | 0,9415 → 0,9975 |
| estado `+++`, 3 qubits, base X (controle) | sucesso | 0,9625 → 1,0006 |
| estado `++-`, 3 qubits, base X (controle) | sucesso | 0,9510 → 1,0064 |

## controles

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

## zne

| Sessão | n | Indicador | Portas de 2 qubits (fatores 1 / 3 / 5) | Ajustado, fator 1 | Ajustado, fator 3 | Ajustado, fator 5 | Após ZNE |
| --- | ---: | --- | --- | ---: | ---: | ---: | ---: |
| 2026-12-06_ibm_fez | 5 | PZ | 4 / 12 / 20 | 0,9558 ± 0,0108 | 0,9147 ± 0,0114 | 0,8643 ± 0,0120 | 0,9802 ± 0,0130 |
| 2026-12-06_ibm_fez | 5 | CX | 4 / 12 / 20 | 1,0036 ± 0,0184 | 0,7223 ± 0,0239 | 0,3621 ± 0,0278 | 1,1771 ± 0,0243 |
| 2026-12-06_ibm_fez | 3 | PZ | 2 / 6 / 10 | 0,9921 ± 0,0064 | 0,9412 ± 0,0080 | 0,8945 ± 0,0088 | 1,0158 ± 0,0079 |
| 2026-12-06_ibm_fez | 3 | CX | 2 / 6 / 10 | 0,9699 ± 0,0125 | 0,8031 ± 0,0174 | 0,5705 ± 0,0214 | 1,0807 ± 0,0171 |

## ganho

| Sessão | n | Indicador | Ganho com módulo [IC 95%] | Erro padrão: ZNE / fator 1 | Curva regular |
| --- | ---: | --- | ---: | ---: | --- |
| 2026-12-06_ibm_fez | 5 | PZ | 0,024 [0,012; 0,035] | 1,20 | sim |
| **média das sessões** | 5 | PZ | **0,024 [0,013; 0,036]** |  |  |
| 2026-12-06_ibm_fez | 5 | CX | -0,174 [-0,199; -0,099] | 1,32 | sim |
| **média das sessões** | 5 | CX | **-0,174 [-0,222; -0,125]** |  |  |
| 2026-12-06_ibm_fez | 3 | PZ | -0,008 [-0,028; 0,017] | 1,24 | sim |
| **média das sessões** | 3 | PZ | **-0,008 [-0,032; 0,016]** |  |  |
| 2026-12-06_ibm_fez | 3 | CX | -0,051 [-0,106; 0,004] | 1,37 | sim |
| **média das sessões** | 3 | CX | **-0,051 [-0,105; 0,004]** |  |  |

## sensibilidade

| Sessão | n | Indicador | ZNE, reta com 3 pontos | ZNE, reta com 2 pontos (1 e 3) | ZNE com leitura por qubit (valor pontual) |
| --- | ---: | --- | ---: | ---: | ---: |
| 2026-12-06_ibm_fez | 5 | PZ | 0,9802 ± 0,0130 | 0,9764 ± 0,0158 | 0,9768 |
| 2026-12-06_ibm_fez | 5 | CX | 1,1771 ± 0,0243 | 1,1442 ± 0,0298 | 1,1740 |
| 2026-12-06_ibm_fez | 3 | PZ | 1,0158 ± 0,0079 | 1,0176 ± 0,0095 | 1,0146 |
| 2026-12-06_ibm_fez | 3 | CX | 1,0807 ± 0,0171 | 1,0533 ± 0,0200 | 1,0824 |

## criterios

| n | Indicador | Ganho positivo em cada sessão | Ganho médio [IC 95%] | Curva regular | Controles a 2 erros padrão | Resultado |
| --- | --- | --- | --- | --- | --- | --- |
| 5 (foco) | PZ | sim | 0,024 [0,013; 0,036] | sim | sim (só 1 de 3 sessões) | ajudou (só 1 de 3 sessões) |
| 5 (foco) | CX | não | -0,174 [-0,222; -0,125] | sim | sim (só 1 de 3 sessões) | piorou (só 1 de 3 sessões) |
| 3 (sonda) | PZ | não | -0,008 [-0,032; 0,016] | sim | sim (só 1 de 3 sessões) | inconclusivo (só 1 de 3 sessões) |
| 3 (sonda) | CX | não | -0,051 [-0,105; 0,004] | sim | sim (só 1 de 3 sessões) | inconclusivo (só 1 de 3 sessões) |
