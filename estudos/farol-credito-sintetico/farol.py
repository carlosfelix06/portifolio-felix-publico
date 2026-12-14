from math import ceil
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

VARIAVEIS = ["uso_limite", "crescimento_saldo", "quedas_pagamento"]

def gerar_carteira(n_por_safra=400, seed=42):
    rng = np.random.default_rng(seed)
    partes = []
    for safra in ("2026-01", "2026-02", "2026-03"):
        risco = rng.normal(size=n_por_safra)
        uso = np.clip(0.45 + 0.19 * risco + rng.normal(0, 0.12, n_por_safra), 0, 1)
        saldo = 0.06 + 0.16 * risco + rng.normal(0, 0.15, n_por_safra)
        quedas = np.clip(0.20 + 0.11 * risco + rng.normal(0, 0.09, n_por_safra), 0, 1)
        p = 1 / (1 + np.exp(-(-2.1 + 1.3 * risco)))
        partes.append(pd.DataFrame(dict(safra=safra, uso_limite=uso, crescimento_saldo=saldo,
            quedas_pagamento=quedas, atraso_30_em_90=(rng.random(n_por_safra) < p).astype(int))))
    return pd.concat(partes, ignore_index=True).rename_axis("id").reset_index()

def comparar_farol(carteira, safra_teste="2026-03", fracao=0.2, usar_pca=True):
    treino = carteira[carteira.safra < safra_teste].copy()
    teste = carteira[carteira.safra == safra_teste].copy()
    if treino.empty or teste.empty or not 0 < fracao <= 1:
        raise ValueError("Separe safras anteriores e uma safra madura de teste; verifique a fração.")
    etapas = [StandardScaler()]
    if usar_pca:
        etapas.append(PCA(n_components=2))
    etapas.append(KMeans(n_clusters=5, random_state=42, n_init=10))
    segmentador = make_pipeline(*etapas)
    treino["grupo"] = segmentador.fit_predict(treino[VARIAVEIS])
    taxas = treino.groupby("grupo")["atraso_30_em_90"].mean()
    teste["grupo"] = segmentador.predict(teste[VARIAVEIS])
    teste["taxa_historica_grupo"] = teste.grupo.map(taxas)
    capacidade = ceil(len(teste) * fracao)
    total_eventos = int(teste.atraso_30_em_90.sum())
    filas = {
        "farol": teste.sort_values(["taxa_historica_grupo", "uso_limite", "id"], ascending=[False, False, True]),
        "regra_uso_limite": teste.sort_values(["uso_limite", "id"], ascending=[False, True]),
    }
    linhas = []
    for nome, fila in filas.items():
        capturados = int(fila.head(capacidade).atraso_30_em_90.sum())
        linhas.append(dict(fila=nome, vagas=capacidade, atrasos_capturados=capturados,
                           atrasos_na_safra=total_eventos, precisao=capturados/capacidade,
                           captura=capturados/total_eventos if total_eventos else float("nan")))
    return teste, pd.DataFrame(linhas)
