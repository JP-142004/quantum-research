"""Experimento 9: a extrapolação a ruído zero (ZNE) funciona na IBM, com poucas portas?

GHZ conectado de 5 qubits (foco) e de 3 qubits (sonda), nos fatores de ruído 1, 3 e 5, em Z e em X;
as calibrações de leitura (todas as sequências de cada tamanho) e 4 controles independentes de cada
tamanho. 3 sessões em dias diferentes. Veja o README (critérios definidos antes de rodar).
"""
from mitigacao.tecnicas import leitura, zne

pergunta = 'A extrapolação a ruído zero aproxima o GHZ do ideal na IBM, com poucas portas?'
execucao = 'ibm'
computador = 'ibm_fez'
shots = 2000   # o dobro dos outros experimentos: com 1.000, o critério do ganho teria poder baixo (README)
repeticoes = 3   # sessões, em dias diferentes
tecnicas = ['leitura', 'zne']   # o que a análise aplica


def _controles(n, qubits):
    """Zeros e uns em Z; todos em + e todos em + com o qubit 0 em −, em X (as respostas são conhecidas)."""
    return [dict(circuito='simples', n=n, variante=v, base=b, qubits=qubits, rotulo='controle')
            for v, b in (('0' * n, 'Z'), ('1' * n, 'Z'), ('+' * n, 'X'), ('+' * (n - 1) + '-', 'X'))]


itens = []
for n in (5, 3):
    qubits = list(range(n))
    ghz = [dict(circuito='ghz', n=n, variante='conectado', base=b, regiao=qubits) for b in ('Z', 'X')]
    itens += zne.expandir(ghz) + leitura.itens_calibracao(n, qubits=qubits) + _controles(n, qubits)
