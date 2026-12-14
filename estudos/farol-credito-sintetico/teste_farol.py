import unittest
import pandas as pd
from farol import gerar_carteira, comparar_farol

class TestFarol(unittest.TestCase):
    def test_compara_filas_com_mesma_capacidade(self):
        teste, resumo = comparar_farol(gerar_carteira())
        self.assertEqual(set(teste.safra), {"2026-03"})
        self.assertEqual(list(resumo.vagas), [80, 80])
        self.assertTrue((resumo.atrasos_capturados <= resumo.atrasos_na_safra).all())

    def test_rotulo_futuro_nao_muda_segmentacao_nem_prioridade(self):
        dados = gerar_carteira()
        base, _ = comparar_farol(dados)
        futuro = dados.safra.eq("2026-03")
        dados.loc[futuro, "atraso_30_em_90"] = 1 - dados.loc[futuro, "atraso_30_em_90"]
        alterado, _ = comparar_farol(dados)
        pd.testing.assert_frame_equal(base[["id", "grupo", "taxa_historica_grupo"]],
                                      alterado[["id", "grupo", "taxa_historica_grupo"]])

    def test_permite_comparar_sem_pca(self):
        teste, resumo = comparar_farol(gerar_carteira(), usar_pca=False)
        self.assertEqual(teste.grupo.nunique(), 5)
        self.assertEqual(len(resumo), 2)
