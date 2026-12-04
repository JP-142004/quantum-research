# Arquivo antigo

Material da primeira fase do projeto (outubro e início de novembro de 2026). Não é mais usado
nas análises, mas fica guardado para o relatório: mostra **como a coleta e a modelagem eram
feitas antes** e **por que foi preciso mudar**.

Nada aqui é apagado nem alterado. Os scripts podem não rodar mais (os caminhos mudaram), e
isso é esperado.

## O que tem aqui

| Item | O que é |
|---|---|
| `scripts/04_ajuste_nivel1.py` | Primeiro ajuste evolutivo do modelo de ruído (5 multiplicadores). Origem: `quantum-modeling/ajuste/ajustar_evolutivo.py`, commit `23633f6` (21/10). |
| `jobs_ghz.json` | Lista dos jobs antigos: um job por tamanho, GHZ-5 a GHZ-50, no `ibm_kingston` (06-07/10). |
| `2026-10-21_nivel0/` | Comparação do modelo padrão da IBM (Nível 0) com esses jobs. |
| `lote01*`, `lote_ghz01*`, `lote_ghz02*` | Primeiros lotes da nova forma de coleta: `lote01` (`ibm_kingston`; `lote01_teste` é a simulação local com o FakeKingston), `lote_ghz01` (`ibm_kingston`) e `lote_ghz02` (`ibm_marrakesh`). |
| `2026-11-1*_analise/` | Análises desses lotes de teste. |

## Antes × depois (para o relatório)

### Coleta de dados

| | Antes (jobs antigos) | Depois (lotes, a partir de 24/11) |
|---|---|---|
| Repetições | 1 job por tamanho de GHZ | 3 repetições de cada circuito, no mesmo Batch |
| Variação do hardware | Não dava para medir | Medida (hardware × hardware) |
| Calibração | A do momento da análise, consultada depois dos jobs | Salva junto com cada job, a do dia da execução |
| Qubits físicos | Cada job transpilado separadamente (os qubits podiam mudar entre tamanhos) | Uma cadeia única para todos os tamanhos do lote |
| O que foi enviado | Reconstruído depois | Circuito exato salvo (`circuitos.qpy`) e registro do envio |
| Reprodutibilidade | Depende da internet e da conta IBM | Tudo salvo em disco; a análise roda offline |

### Modelo e ajuste

| | Antes (`04_ajuste_nivel1.py`) | Depois (`07_analisar_lote.py` + `nucleo/`) |
|---|---|---|
| Multiplicadores | 5 (leitura simétrica) | 6 (leitura 0→1 e 1→0 separadas, como a IBM mede) |
| Porta `rz` | Recebia erro e decoerência (T1/T2) | Sem erro: no hardware ela é virtual, não é executada |
| Média da calibração | Todos os 156 qubits do chip, incluindo os não usados e os defeituosos | Só os qubits usados pelo circuito |
| Seed do simulador | Não fixada (só a do algoritmo evolutivo) | Fixada e registrada; seeds independentes para comparar sorteio |
| Referências | Só a Hellinger | Hellinger, massa GHZ, P(0…0), P(1…1), piso de amostragem e variação do hardware |
| Registro | Resultado sem procedência | Manifesto com versões, commit, calibração usada e configuração |

### Por que o problema do `rz` importa

No hardware da IBM, a porta `rz` (rotação em torno do eixo Z) é virtual: é só uma mudança de
referência no software, com duração e erro zero. O transpilador coloca muitas `rz` nos circuitos.
O modelo antigo aplicava decoerência em cada uma delas, o que gerava **decoerência demais,
principalmente de fase (eixo Z)**. Além disso, incluir as `rz` na média diluía o erro e a duração
das portas de 1 qubit. Com isso, os multiplicadores ajustados compensavam um erro que não existia
no hardware.

A correção está em `quantum-modeling/nucleo/modelos_ruido.py`
(`PORTAS_1Q = ["sx", "x"]`, commit `dd190d5`, 15/11).
