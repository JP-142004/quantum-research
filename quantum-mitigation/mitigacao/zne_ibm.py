"""Experimento 9: contas dos critérios da ZNE na IBM, a partir dos resultados de `analise.analisar`.

As regras estão no README do experimento, escritas antes de rodar. Aqui ficam só as contas:
ganho da ZNE com módulo (por sessão e médio), regularidade da curva, razão de erro padrão, controles e a sensibilidade
com a calibração por qubit (valor pontual, sem incerteza).
"""
import numpy as np

from mitigacao import analise, registro
from mitigacao.tecnicas import leitura, zne

SESSOES_PREVISTAS = 3
TAMANHO_FOCO = 5   # os demais tamanhos são sondas


def curva_regular(g):
    """O ajustado cai de forma estrita com o fator de ruído (1 > 3 > 5)."""
    v = g['ajustado_por_fator']
    return all(a > b for a, b in zip(v, v[1:]))


def ajudou(g):
    """Ganho com módulo |fator 1 − 1| − |ZNE − 1| positivo nesta sessão (a ZNE ficou mais perto de 1)."""
    return g['ganho_abs']['valor'] > 0


def piorou(g):
    return g['ganho_abs']['valor'] < 0


def ganho_medio(res, n, indicador):
    """Média do ganho nas sessões e o intervalo de 95% aproximado (normal): as sessões são independentes,
    então o erro padrão da média é a raiz da soma dos quadrados dos erros padrão, dividida por k."""
    gs = [grupo(r, n, indicador)['ganho_abs'] for r in res.values()]
    k = len(gs)
    media, ep = sum(x['valor'] for x in gs) / k, float(np.sqrt(sum(x['ep'] ** 2 for x in gs))) / k
    return dict(valor=media, ep=ep, ic95=[media - 1.96 * ep, media + 1.96 * ep])


def razao_ep(r, g):
    """Erro padrão da ZNE dividido pelo do ajustado no fator 1."""
    return g['zne']['ep'] / r['itens'][g['nomes'][0]]['ajustado']['ep']


def controles(r, n):
    return [d for d in r['itens'].values() if d['rotulo'] == 'controle' and d['n'] == n and d['ajustado']]


def controles_ok(r, n):
    """Cada controle ajustado a no máximo 2 erros padrão de 1."""
    return all(abs(d['ajustado']['valor'] - 1) <= 2 * d['ajustado']['ep'] for d in controles(r, n))


def grupo(r, n, indicador):
    return next(g for g in r['zne'] if g['n'] == n and g['indicador'] == indicador)


def veredito(res, n, indicador):
    """ajudou: ganho positivo em todas as sessões, intervalo da média acima de zero, curva regular e controles
    ok em todas; piorou: ganho negativo em todas e intervalo da média abaixo de zero; inconclusivo: o resto."""
    pares = [(r, grupo(r, n, indicador)) for r in res.values()]
    m = ganho_medio(res, n, indicador)
    if all(ajudou(g) and curva_regular(g) and controles_ok(r, n) for r, g in pares) and m['ic95'][0] > 0:
        return 'ajudou'
    return 'piorou' if all(piorou(g) for _, g in pares) and m['ic95'][1] < 0 else 'inconclusivo'


def zne_pontual(pasta, grupos, modelo='fatorizado'):
    """Sensibilidade: refaz o ajuste de leitura com outro modelo (por qubit) e extrapola, só com o valor
    pontual. Devolve {nome do item no fator 1: dict(por_fator, zne)}."""
    ficha, contagens = registro.ler_sessao(pasta)
    shots = ficha['shots']
    por_nome = {i['nome']: i for i in ficha['itens']}
    saida = {}
    for g in grupos:
        n = g['n']
        cal = [i for i in ficha['itens'] if analise.e_calibracao(i['item']) and i['item']['n'] == n]
        a = leitura.matriz(contagens, n, cal[0]['item']['qubits'], modelo)
        itens = [por_nome[nome] for nome in g['nomes']]
        p = np.array([analise.vetor(contagens[it['nome']], n, shots) for it in itens])
        w = np.array([analise.pesos(analise.indicador_do_item(it['item'])[1], n) for it in itens])
        perms = [leitura.permutacao([tuple(m) for m in it['compilado']['mapa_medidas']], n) for it in itens]
        ajustado = (w * leitura.corrigir_varios(a, p, perms)).sum(1)
        saida[g['nomes'][0]] = dict(por_fator=[float(x) for x in ajustado], zne=float(zne.extrapolar(ajustado)))
    return saida
