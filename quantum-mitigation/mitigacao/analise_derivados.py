"""Resultados derivados dos valores ajustados de uma sessão: conectado menos original e extrapolação
a ruído zero. Usados por `analise.analisar`; a explicação das técnicas está em fundamentos/tecnicas/."""
import numpy as np

from mitigacao import indicadores
from mitigacao.tecnicas import zne


def resumo(valor, replicas=None):
    r = dict(valor=float(valor))
    if replicas is not None:
        r['ep'] = float(np.std(replicas, ddof=1))
        r['ic95'] = [float(x) for x in np.quantile(replicas, [0.025, 0.975])]
    return r


def contrastes(itens, ajuste):
    """Conectado menos original, no mesmo n, base e fator."""
    grupos = {}
    for nome, d in itens.items():
        grupos.setdefault((d['n'], d['base'], d['fator'], d['rotulo']), {})[d['variante']] = nome
    saida = []
    ordem = lambda kv: (kv[0][0], kv[0][1] != 'Z', kv[0][2], str(kv[0][3]))  # noqa: E731  (PZ antes de CX)
    for (n, base, fator, rotulo), por in sorted(grupos.items(), key=ordem):
        if not {'original', 'conectado'} <= set(por):
            continue
        o, c = itens[por['original']], itens[por['conectado']]
        linha = dict(n=n, base=base, fator=fator, indicador=c['indicador'], ajustado=None,
                     bruto=dict(valor=c['bruto']['valor'] - o['bruto']['valor'],
                                ep=indicadores.erro_padrao_diferenca(o['bruto']['ep'], c['bruto']['ep'])))
        if ajuste and por['original'] in ajuste['nomes'] and por['conectado'] in ajuste['nomes']:
            io, ic = ajuste['nomes'].index(por['original']), ajuste['nomes'].index(por['conectado'])
            linha['ajustado'] = resumo(ajuste['ajustado'][ic] - ajuste['ajustado'][io],
                                       ajuste['replicas'][:, ic] - ajuste['replicas'][:, io])
        saida.append(linha)
    return saida


def zne_grupos(itens, ajuste):
    """Extrapola a zero os valores ajustados nos fatores de ruído 1, 3 e 5 (um grupo por variante, base e n).

    Além do valor extrapolado, devolve três comparações com as mesmas réplicas do bootstrap:
    `zne_menos_fator1`, `ganho_abs` (|fator 1 − 1| − |ZNE − 1|, positivo é melhora, vale também quando
    a ZNE passa de 1) e `dois_pontos` (a reta só com os fatores 1 e 3, como sensibilidade)."""
    grupos = {}
    for nome, d in itens.items():
        if d['rotulo'] is None and nome in ajuste['nomes']:
            grupos.setdefault((d['variante'], d['base'], d['n']), {})[d['fator']] = nome
    saida = []
    for (variante, base, n), por in sorted(grupos.items()):
        if not set(zne.FATORES) <= set(por):
            continue
        idx = [ajuste['nomes'].index(por[f]) for f in zne.FATORES]
        aj, rep = ajuste['ajustado'][idx], ajuste['replicas'][:, idx]
        valor, replicas = zne.extrapolar(aj), zne.extrapolar(rep)
        dois = (zne.extrapolar(aj[:2], zne.FATORES[:2]), zne.extrapolar(rep[:, :2], zne.FATORES[:2]))
        saida.append(dict(variante=variante, base=base, n=n, indicador=itens[por[1]]['indicador'],
                          nomes=[por[f] for f in zne.FATORES],
                          ajustado_por_fator=[float(v) for v in aj],
                          zne=resumo(valor, replicas),
                          zne_menos_fator1=resumo(valor - aj[0], replicas - rep[:, 0]),
                          ganho_abs=resumo(abs(aj[0] - 1) - abs(valor - 1), np.abs(rep[:, 0] - 1) - np.abs(replicas - 1)),
                          dois_pontos=resumo(*dois)))
    return saida
