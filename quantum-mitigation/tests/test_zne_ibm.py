"""Testes do experimento 9: a receita, a compilação dos fatores de ruído, a análise com dois tamanhos e as
contas, tabelas e figura da ZNE na IBM (usando sessões simuladas no lugar dos dados da IBM)."""
import contextlib
import copy
import io
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from qiskit.providers.fake_provider import GenericBackendV2
from qiskit.transpiler import CouplingMap

import rodar
from mitigacao import analise, sessao, tabelas, zne_ibm, zne_ibm_saida
from mitigacao.execucao import ibm, info_compilado
from mitigacao.montagem import montar
from mitigacao.topologia import vizinhos_de
from auxiliar import vizinhos_sim  # noqa: E402


def receita():
    return rodar.carregar_receita(rodar.achar_experimento('09'))


class ReceitaECompilacaoTest(unittest.TestCase):
    def test_receita_tem_60_circuitos_e_ideal_conferido(self):
        r = receita()
        montados = montar(r.itens, vizinhos_sim)
        self.assertEqual(len(montados), 60)    # 2 tamanhos × (6 GHZ + 2ⁿ calibrações + 4 controles)
        self.assertEqual(r.repeticoes, 3)
        self.assertEqual(len(r.itens), 60)
        self.assertEqual(r.shots, 2000)       # o dobro dos demais: poder do critério do ganho (README)

    def test_fatores_multiplicam_as_portas_e_o_compilador_nao_cancela_o_par(self):
        backend = GenericBackendV2(num_qubits=8, coupling_map=CouplingMap.from_line(8), seed=1)
        mapa = vizinhos_de(backend.coupling_map.get_edges())
        for n in (3, 5):
            itens = [dict(circuito='ghz', n=n, variante='conectado', base='Z', fator=f, regiao=list(range(n)))
                     for f in (1, 3, 5)]
            compilados = ibm.compilar(montar(itens, mapa), backend)
            portas = [info_compilado(qc)['portas_2q'] for qc in compilados.values()]
            self.assertEqual(portas, [(n - 1) * f for f in (1, 3, 5)], f'n={n}')   # 2, 6, 10 e 4, 12, 20


class FalsaAnalise:
    """Sessões simuladas do experimento 9 (cenário de leitura e portas), compartilhadas pelos testes."""
    pasta = None
    res = None

    @classmethod
    def preparar(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        r = receita()
        pasta_exp = Path(cls.tmp.name) / 'experimentos' / '99_teste'
        cls.sessoes = []
        for semente in (1, 2):
            pasta = pasta_exp / 'dados' / f'2026-12-0{semente}_ibm_fez'   # nome no formato das sessões da IBM
            montados = montar(r.itens, vizinhos_sim)
            with contextlib.redirect_stdout(io.StringIO()):
                sessao.enviar_e_gravar(pasta, pasta_exp, SimpleNamespace(pergunta='t', execucao='simulador', shots=1000),
                                       montados, 'simulador', 40 + semente, dict(cenario='leitura_e_portas'))
            cls.sessoes.append(pasta)
        cls.res = {p.name: analise.analisar(p, ('leitura', 'zne'), repeticoes=100) for p in cls.sessoes}


class AnaliseComDoisTamanhosTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        FalsaAnalise.preparar()
        cls.res = FalsaAnalise.res
        cls.addClassCleanup(FalsaAnalise.tmp.cleanup)

    def test_cada_tamanho_e_ajustado_com_a_sua_calibracao(self):
        r = next(iter(self.res.values()))
        self.assertEqual(sorted(r['condicionamento_por_n']), [3, 5])
        self.assertEqual(r['condicionamento'], max(r['condicionamento_por_n'].values()))
        self.assertTrue(r['validacao']['aprovado'], r['validacao'])
        for nome, d in r['itens'].items():
            self.assertIsNotNone(d['ajustado'], nome)

    def test_zne_tem_um_grupo_por_tamanho_e_indicador(self):
        r = next(iter(self.res.values()))
        self.assertEqual(sorted((g['n'], g['indicador']) for g in r['zne']), [(3, 'CX'), (3, 'PZ'), (5, 'CX'), (5, 'PZ')])
        for g in r['zne']:
            for chave in ('zne', 'zne_menos_fator1', 'ganho_abs', 'dois_pontos'):
                self.assertGreater(g[chave]['ep'], 0, chave)

    def test_ganho_com_modulo_e_zne_menos_fator1_concordam_quando_o_valor_fica_abaixo_de_1(self):
        for r in self.res.values():
            for g in r['zne']:
                if g['zne']['valor'] < 1 and g['ajustado_por_fator'][0] < 1:
                    self.assertAlmostEqual(g['ganho_abs']['valor'], g['zne_menos_fator1']['valor'], places=9)

    def test_dois_pontos_e_a_reta_de_1_e_3(self):
        g = next(iter(self.res.values()))['zne'][0]
        a, b = g['ajustado_por_fator'][:2]
        self.assertAlmostEqual(g['dois_pontos']['valor'], 1.5 * a - 0.5 * b, places=9)

    def test_zne_pontual_com_leitura_por_qubit(self):
        pasta = FalsaAnalise.sessoes[0]
        r = self.res[pasta.name]
        q = zne_ibm.zne_pontual(pasta, r['zne'])
        self.assertEqual(len(q), 4)
        g = r['zne'][0]
        self.assertAlmostEqual(q[g['nomes'][0]]['zne'], g['zne']['valor'], delta=0.1)   # o simulador lê por qubit

    def test_tabelas_e_figura(self):
        res = copy.deepcopy(self.res)
        for nome, r in res.items():
            r['tipo'] = 'ibm'
            r.pop('validacao', None)            # dados reais da IBM não têm a referência exata do simulador
            for d in r['itens'].values():
                d.pop('referencia', None)
            for g in r['zne']:
                g.pop('referencia', None)
            r['zne_por_qubit'] = zne_ibm.zne_pontual(Path(FalsaAnalise.tmp.name) / 'experimentos' / '99_teste' / 'dados' / nome,
                                                     r['zne'])
        t = tabelas.gerar(res)
        for chave in ('zne', 'ganho', 'sensibilidade', 'controles', 'criterios'):
            self.assertIn(chave, t)
        self.assertIn('só 2 de 3 sessões', t['criterios'])
        self.assertIn('5 (foco)', t['criterios'])
        self.assertIn('3 (sonda)', t['criterios'])
        self.assertEqual(len(t['controles'].splitlines()), 2 + 2 * 8)    # 2 sessões × (4 + 4) controles
        caminho = Path(FalsaAnalise.tmp.name) / 'zne.png'
        zne_ibm_saida.figura(res, caminho)
        self.assertGreater(caminho.stat().st_size, 5000)


class ContasDosCriteriosTest(unittest.TestCase):
    def grupo(self, por_fator, ganho, ep_ganho=0.01, ep_zne=0.03):
        return dict(n=5, indicador='PZ', nomes=['a', 'b', 'c'], ajustado_por_fator=por_fator,
                    zne=dict(valor=0.99, ep=ep_zne), ganho_abs=dict(valor=ganho, ep=ep_ganho))

    def resultado(self, por_fator=(0.95, 0.85, 0.76), ganho=0.04, ajustado_controle=1.0):
        g = self.grupo(list(por_fator), ganho)
        item = dict(rotulo=None, n=5, ajustado=dict(valor=0.95, ep=0.02), bruto=dict(valor=0.9, ep=0.01), variante='x', base='Z')
        ctr = dict(rotulo='controle', n=5, ajustado=dict(valor=ajustado_controle, ep=0.02), bruto=dict(valor=0.9, ep=0.01),
                   variante='00000', base='Z')
        return dict(zne=[g], itens={'a': item, 'b': item, 'c': item, 'ctr': ctr})

    def test_curva_regular(self):
        self.assertTrue(zne_ibm.curva_regular(self.grupo([0.95, 0.85, 0.76], 0)))
        self.assertFalse(zne_ibm.curva_regular(self.grupo([0.95, 0.85, 0.87], 0)))
        self.assertFalse(zne_ibm.curva_regular(self.grupo([0.95, 0.95, 0.76], 0)))

    def test_ajudou_e_piorou_pelo_sinal_do_ganho_na_sessao(self):
        self.assertTrue(zne_ibm.ajudou(self.grupo([1, 1, 1], 0.001)))
        self.assertFalse(zne_ibm.ajudou(self.grupo([1, 1, 1], -0.001)))
        self.assertTrue(zne_ibm.piorou(self.grupo([1, 1, 1], -0.05)))

    def test_ganho_medio_e_seu_intervalo(self):
        res = {'s1': self.resultado(ganho=0.03), 's2': self.resultado(ganho=0.05), 's3': self.resultado(ganho=0.04)}
        m = zne_ibm.ganho_medio(res, 5, 'PZ')
        self.assertAlmostEqual(m['valor'], 0.04)
        self.assertAlmostEqual(m['ep'], 0.01 * 3 ** 0.5 / 3)        # sessões independentes, cada uma com EP 0,01
        self.assertAlmostEqual(m['ic95'][1] - m['ic95'][0], 2 * 1.96 * m['ep'])

    def test_razao_do_erro_padrao(self):
        r = self.resultado()
        self.assertAlmostEqual(zne_ibm.razao_ep(r, r['zne'][0]), 1.5)

    def test_controles_a_dois_erros_padrao(self):
        self.assertTrue(zne_ibm.controles_ok(self.resultado(ajustado_controle=1.03), 5))
        self.assertFalse(zne_ibm.controles_ok(self.resultado(ajustado_controle=1.05), 5))

    def test_veredito(self):
        bom = self.resultado()
        self.assertEqual(zne_ibm.veredito({'s1': bom, 's2': bom, 's3': bom}, 5, 'PZ'), 'ajudou')
        # sinal positivo em todas, mas o intervalo da média cruza zero: inconclusivo
        fraco = self.resultado(ganho=0.001)
        self.assertEqual(zne_ibm.veredito({'s1': fraco, 's2': fraco, 's3': fraco}, 5, 'PZ'), 'inconclusivo')
        # uma sessão com ganho negativo impede "ajudou", mesmo com a média positiva
        neg = self.resultado(ganho=-0.001)
        self.assertEqual(zne_ibm.veredito({'s1': bom, 's2': bom, 's3': neg}, 5, 'PZ'), 'inconclusivo')
        irregular = self.resultado(por_fator=(0.95, 0.85, 0.9))
        self.assertEqual(zne_ibm.veredito({'s1': bom, 's2': bom, 's3': irregular}, 5, 'PZ'), 'inconclusivo')
        ruim = self.resultado(ganho=-0.08)
        self.assertEqual(zne_ibm.veredito({'s1': ruim, 's2': ruim, 's3': ruim}, 5, 'PZ'), 'piorou')
        controle_ruim = self.resultado(ajustado_controle=1.2)
        self.assertEqual(zne_ibm.veredito({'s1': bom, 's2': bom, 's3': controle_ruim}, 5, 'PZ'), 'inconclusivo')


if __name__ == '__main__':
    unittest.main()
