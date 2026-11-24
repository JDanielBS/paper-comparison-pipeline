"""
Verificación Fase 4 (asserts):
1. Kernel RBF puro: diag(K) == 1 y valores en (0, 1] con 3 puntos.
2. Matriz MMD N x N: cuadrada, simétrica, diagonal 0, etiquetada por id de paper
   y NaN (no 0) en los pares sin variables compartidas.

Uso:  python tests/test_fase4_mmd.py
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import os
import tempfile

import numpy as np
import pandas as pd

from pipeline.fase4_matematicas.mmd import calcular_mmd, generar_heatmap_global


def test_kernel_rbf_puro():
    rng = np.random.default_rng(0)
    df1 = pd.DataFrame(rng.normal(size=(2, 2)), columns=["a", "b"])
    df2 = pd.DataFrame(rng.normal(size=(1, 2)), columns=["a", "b"])

    res, k, sigma = calcular_mmd(df1, df2, "p1", "p2")

    assert k.shape == (3, 3), k.shape
    assert np.allclose(np.diag(k), 1.0), f"diag(K) = {np.diag(k)}"
    assert np.all(k > 0) and np.all(k <= 1), (k.min(), k.max())
    assert res["mmd"] >= 0
    print(f"[OK] kernel puro: diag(K) = {np.diag(k)}, sigma = {sigma}, MMD = {res['mmd']}")


def test_matriz_mmd_nxn():
    ids = ["paper_A", "paper_B", "paper_C"]
    # Solo A-B tiene variables compartidas; A-C y B-C quedan sin calcular
    pares = {("paper_A", "paper_B"): 0.8558}

    with tempfile.TemporaryDirectory() as d:
        ruta_csv = os.path.join(d, "matriz_mmd.csv")
        generar_heatmap_global(ruta_csv, os.path.join(d, "heatmap_global.png"), ids, pares)
        m = pd.read_csv(ruta_csv, index_col=0)

    assert m.shape == (3, 3), m.shape
    assert list(m.index) == ids and list(m.columns) == ids, (list(m.index), list(m.columns))
    assert np.all(np.diag(m) == 0), f"diagonal = {np.diag(m)}"
    assert np.allclose(m.values, m.values.T, equal_nan=True), "no simétrica"
    assert m.loc["paper_A", "paper_B"] == 0.8558
    assert m.loc["paper_B", "paper_A"] == 0.8558
    for a, b in [("paper_A", "paper_C"), ("paper_B", "paper_C")]:
        assert np.isnan(m.loc[a, b]) and np.isnan(m.loc[b, a]), f"{a}-{b} no es NaN"
        assert m.loc[a, b] != 0, f"{a}-{b} quedó en 0 (parecería idénticos)"
    print("[OK] matriz MMD 3x3: simétrica, diagonal 0, pares sin variables en NaN")


if __name__ == "__main__":
    test_kernel_rbf_puro()
    test_matriz_mmd_nxn()
    print("OK: todos los asserts de Fase 4 pasan")
