"""Experimento 9: tabelas e figura da ZNE na IBM (README do experimento 9). Tudo sai dos dados."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

from mitigacao import tabelas  # noqa: E402
from mitigacao.graficos import _salvar  # noqa: E402
from mitigacao.graficos_ibm import MARCADORES, _dia  # noqa: E402
from mitigacao.tecnicas import zne  # noqa: E402
from mitigacao.zne_ibm import (SESSOES_PREVISTAS, TAMANHO_FOCO, ajudou, controles, controles_ok,  # noqa: E402
                               curva_regular, ganho_medio, grupo, razao_ep, veredito)

pm, fmt = tabelas.pm, tabelas.fmt
INDICADORES = ('PZ', 'CX')


def _linhas(res):
    """(sessão, resultado, grupo) para cada sessão, tamanho e indicador, na ordem das sessões."""
    tamanhos = sorted({g['n'] for r in res.values() for g in r['zne']}, key=lambda n: (n != TAMANHO_FOCO, -n))
    return [(s, r, grupo(r, n, i)) for n in tamanhos for i in INDICADORES for s, r in res.items()]


def t_zne(res):
    linhas = []
    for s, r, g in _linhas(res):
        it = [r['itens'][nome] for nome in g['nomes']]
        linhas.append((s, g['n'], g['indicador'], ' / '.join(str(d['portas_2q']) for d in it),
                       *[pm(d['ajustado']) for d in it], pm(g['zne'])))
    return tabelas.tabela(['Sessão', 'n', 'Indicador', 'Portas de 2 qubits (fatores 1 / 3 / 5)', 'Ajustado, fator 1',
                           'Ajustado, fator 3', 'Ajustado, fator 5', 'Após ZNE'], linhas, (1, 4, 5, 6, 7))


def _ic(x):
    return f"{fmt(x['valor'], 3)} [{fmt(x['ic95'][0], 3)}; {fmt(x['ic95'][1], 3)}]"


def t_ganho(res):
    """Ganho por sessão (com o IC 95% do bootstrap) e, ao fim de cada tamanho e indicador, a média das sessões."""
    linhas = []
    for n in sorted({g['n'] for r in res.values() for g in r['zne']}, key=lambda n: (n != TAMANHO_FOCO, -n)):
        for i in INDICADORES:
            for s, r in res.items():
                g = grupo(r, n, i)
                linhas.append((s, n, i, _ic(g['ganho_abs']), fmt(razao_ep(r, g), 2), 'sim' if curva_regular(g) else 'não'))
            linhas.append(('**média das sessões**', n, i, f'**{_ic(ganho_medio(res, n, i))}**', '', ''))
    return tabelas.tabela(['Sessão', 'n', 'Indicador', 'Ganho com módulo [IC 95%]', 'Erro padrão: ZNE / fator 1',
                           'Curva regular'], linhas, (1, 3, 4))


def t_sensibilidade(res):
    linhas = []
    for s, r, g in _linhas(res):
        q = r.get('zne_por_qubit', {}).get(g['nomes'][0])
        d = g['dois_pontos']
        linhas.append((s, g['n'], g['indicador'], pm(g['zne']), f"{pm(d)}",
                       fmt(q['zne']) if q else '—'))
    return tabelas.tabela(['Sessão', 'n', 'Indicador', 'ZNE, reta com 3 pontos', 'ZNE, reta com 2 pontos (1 e 3)',
                           'ZNE com leitura por qubit (valor pontual)'], linhas, (1, 3, 4, 5))


def t_controles(res):
    linhas = []
    for s, r in res.items():
        for n in sorted({d['n'] for d in r['itens'].values()}, key=lambda n: (n != TAMANHO_FOCO, -n)):
            linhas += [(s, n, f"`{d['variante']}` em {d['base']}", pm(d['bruto']), pm(d['ajustado']),
                        fmt((d['ajustado']['valor'] - 1) / d['ajustado']['ep'], 1)) for d in controles(r, n)]
    return tabelas.tabela(['Sessão', 'n', 'Controle', 'Observado', 'Ajustado', '(ajustado − 1) / erro padrão'], linhas, (1, 3, 4, 5))


def t_criterios(res):
    falta = '' if len(res) == SESSOES_PREVISTAS else f' (só {len(res)} de {SESSOES_PREVISTAS} sessões)'
    tamanhos = sorted({g['n'] for r in res.values() for g in r['zne']}, key=lambda n: (n != TAMANHO_FOCO, -n))
    linhas = []
    for n in tamanhos:
        for i in INDICADORES:
            gs = [(r, grupo(r, n, i)) for r in res.values()]
            linhas.append((f"{n}{' (foco)' if n == TAMANHO_FOCO else ' (sonda)'}", i,
                           ' / '.join('sim' if ajudou(g) else 'não' for _, g in gs), _ic(ganho_medio(res, n, i)),
                           ' / '.join('sim' if curva_regular(g) else 'não' for _, g in gs),
                           ' / '.join('sim' if controles_ok(r, n) else 'não' for r, _ in gs) + falta,
                           veredito(res, n, i) + falta))
    return tabelas.tabela(['n', 'Indicador', 'Ganho positivo em cada sessão', 'Ganho médio [IC 95%]', 'Curva regular',
                           'Controles a 2 erros padrão', 'Resultado'], linhas)


def tabelas_zne(res):
    return dict(zne=t_zne(res), ganho=t_ganho(res), sensibilidade=t_sensibilidade(res), controles=t_controles(res),
                criterios=t_criterios(res))


def figura(res, caminho):
    """Uma linha por tamanho e uma coluna por indicador: ajustado nos fatores 1, 3 e 5 e a ZNE no fator 0."""
    tamanhos = sorted({g['n'] for r in res.values() for g in r['zne']}, key=lambda n: (n != TAMANHO_FOCO, -n))
    fig, eixos = plt.subplots(len(tamanhos), 2, figsize=(10, 4 * len(tamanhos)), squeeze=False)
    for linha, n in zip(eixos, tamanhos):
        for ax, ind in zip(linha, INDICADORES):
            for k, (s, r) in enumerate(res.items()):
                g = grupo(r, n, ind)
                d = [r['itens'][nome]['ajustado'] for nome in g['nomes']]
                x = [f + (k - 1) * 0.12 for f in zne.FATORES]
                ax.errorbar(x, [v['valor'] for v in d], yerr=[v['ep'] for v in d], fmt=MARCADORES[k], color='#526b91',
                            capsize=2, ms=5, label=f'ajustado · {_dia(s)}' if (n, ind) == (tamanhos[0], 'PZ') else None)
                ax.errorbar([0 + (k - 1) * 0.12], [g['zne']['valor']], yerr=[g['zne']['ep']], fmt='D', color='#eb6834',
                            capsize=2, ms=6, label=f'ZNE · {_dia(s)}' if (n, ind) == (tamanhos[0], 'PZ') else None)
            ax.axhline(1, color='gray', ls='--', lw=1)
            ax.set(title=f"{ind}, {n} qubits{' (foco)' if n == TAMANHO_FOCO else ' (sonda)'}", xticks=[0, *zne.FATORES],
                   xticklabels=['0 (ZNE)', '1', '3', '5'], xlabel='Fator de ruído', ylabel='Indicador (ideal = 1)')
            ax.grid(axis='y', alpha=0.2)
    eixos[0][0].legend(fontsize=7, ncol=2)
    fig.tight_layout()
    _salvar(fig, caminho)
