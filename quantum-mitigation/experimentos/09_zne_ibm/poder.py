"""Experimento 9: quanto o critério detecta, com o erro conhecido (simulador, 5 qubits).

Simula 9 sessões do experimento (só o 5 qubits) em dois cenários: leitura e portas (a ZNE deve ajudar) e só
leitura (não deve), com 1.000 e com 2.000 shots. Para cada caso, mede quantas sessões têm o intervalo de 95% do
ganho acima de zero e quantas das 84 combinações de 3 sessões cumprem o critério final (ganho positivo nas 3
e intervalo da média acima de zero). Grava resultados/poder.md. Leva alguns minutos.
Uso, a partir de quantum-mitigation/:   python experimentos/09_zne_ibm/poder.py
"""
import contextlib
import io
import itertools
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

QUANTUM = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(QUANTUM))
sys.path.insert(0, str(QUANTUM / 'tests'))

import rodar  # noqa: E402
from auxiliar import vizinhos_sim  # noqa: E402
from mitigacao import analise, sessao, tabelas, zne_ibm  # noqa: E402
from mitigacao.montagem import montar  # noqa: E402

SESSOES = 9
REPETICOES = 400   # bootstrap menor que o da análise real (5.000), só para esta conta


def sessoes_simuladas(itens, cenario, shots, pasta_tmp):
    res = {}
    for semente in range(SESSOES):
        pasta_exp = Path(pasta_tmp) / f'{cenario}_{shots}'
        pasta = pasta_exp / 'dados' / f'2026-12-{semente + 1:02d}_ibm_fez'
        with contextlib.redirect_stdout(io.StringIO()):
            sessao.enviar_e_gravar(pasta, pasta_exp, SimpleNamespace(pergunta='poder', execucao='simulador', shots=shots),
                                   montar(itens, vizinhos_sim), 'simulador', 900 + semente, dict(cenario=cenario))
        res[pasta.name] = analise.analisar(pasta, ('leitura', 'zne'), repeticoes=REPETICOES)
    return res


def linhas_do_caso(res, cenario, shots):
    linhas = []
    for ind in ('PZ', 'CX'):
        grupos = [zne_ibm.grupo(r, 5, ind) for r in res.values()]
        com_ic = sum(g['ganho_abs']['ic95'][0] > 0 for g in grupos)
        trios = list(itertools.combinations(res, 3))
        passou = regulares = 0
        for trio in trios:
            sub = {k: res[k] for k in trio}
            gs = [zne_ibm.grupo(r, 5, ind) for r in sub.values()]
            passou += all(zne_ibm.ajudou(g) for g in gs) and zne_ibm.ganho_medio(sub, 5, ind)['ic95'][0] > 0
            regulares += all(zne_ibm.curva_regular(g) for g in gs)
        linhas.append((cenario.replace('_', ' '), f'{shots:,}'.replace(',', '.'), ind, f'{com_ic} de {len(res)}',
                       f'{passou} de {len(trios)}', f'{regulares} de {len(trios)}'))
    return linhas


def main():
    pasta = Path(__file__).resolve().parent
    receita = rodar.carregar_receita(pasta)
    itens = [i for i in receita.itens if i['n'] == 5]
    linhas = []
    with tempfile.TemporaryDirectory() as tmp:
        for cenario in ('leitura_e_portas', 'leitura'):
            for shots in (1000, 2000):
                print(f'Simulando {cenario}, {shots} shots...', flush=True)
                linhas += linhas_do_caso(sessoes_simuladas(itens, cenario, shots, tmp), cenario, shots)
    tab = tabelas.tabela(['Cenário', 'Shots', 'Indicador', 'Sessões com o IC 95% do ganho acima de zero',
                          'Combinações de 3 sessões que cumprem o critério final', 'Curva regular nas 3 sessões'], linhas)
    saida = pasta / 'resultados'
    saida.mkdir(exist_ok=True)
    (saida / 'poder.md').write_text('# Poder do critério (simulador; gerado por poder.py, não editar à mão)\n\n' + tab + '\n',
                                    encoding='utf-8')
    print(tab)


if __name__ == '__main__':
    main()
