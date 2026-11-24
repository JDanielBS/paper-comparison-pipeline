"""
Verificación de la matriz de kernel/Gram GLOBAL (asserts):

Escenario filtrado (como la fase real): solo las tablas que participan en
alineaciones entran al pool — P3 no comparte variables con nadie y queda
FUERA (antes entraba con NaN contra todo).

Escenario pool completo: generar_gram_global con el dict entero sigue siendo
NaN-aware (P1 <-> P3 en NaN).

Uso:  python tests/test_gram_global.py
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import os
import tempfile

import numpy as np
import pandas as pd

from pipeline.fase4_matematicas.extraer_numerico import Alineacion, TablaNumerica
from pipeline.fase4_matematicas.gram_global import generar_gram_global


def _tabla(indice, columnas, datos):
    return TablaNumerica(indice, f"tabla{indice}",
                         pd.DataFrame(datos, columns=columnas), [])


def _fixture():
    # P1: [A, B] | P2: tabla1 [A, B] + tabla2 [C] | P3: [C] (P1/P2 vs P3: nada en común)
    tablas = {
        "P1": [_tabla(1, ["A", "B"], [[1.0, 2.0], [3.0, 4.0]])],
        "P2": [_tabla(1, ["A", "B"], [[5.0, 6.0], [7.0, 8.0]]),
               _tabla(2, ["C"], [[10.0], [20.0]])],
        "P3": [_tabla(1, ["C"], [[30.0], [40.0]])],
    }
    escala = ({"A": 0.0, "B": 0.0, "C": 0.0}, {"A": 1.0, "B": 1.0, "C": 1.0})
    # Único par alineable comparte [A, B]: ni P3 ni la tabla [C] de P2 participan
    alineaciones = {
        ("P1", "P2"): Alineacion(tablas["P1"][0].df.copy(), tablas["P2"][0].df.copy(),
                                 ["A", "B"], tablas["P1"][0], tablas["P2"][0], []),
    }
    return tablas, escala, alineaciones


def test_gram_global_filtrado():
    """_tablas_relacionadas excluye a P3 (sin ningún par con variables comunes)."""
    from pipeline.fase4_matematicas.fase import _tablas_relacionadas

    tablas, escala, alineaciones = _fixture()
    filtrado = _tablas_relacionadas(alineaciones)
    assert not any(pid == "P3" for pid in filtrado), list(filtrado)

    with tempfile.TemporaryDirectory() as d:
        k, distancias, etiquetas, sigma = generar_gram_global(filtrado, {}, escala, d)
        assert os.path.exists(os.path.join(d, "heatmap_gram_global.png"))
        k_csv = pd.read_csv(os.path.join(d, "gram_global.csv"), index_col=0)

    assert not any(str(e).startswith("P3#") for e in etiquetas), etiquetas
    assert not any(str(e).startswith("P3#") for e in k_csv.index), list(k_csv.index)

    filas_esperadas = len(tablas["P1"][0].df) + len(tablas["P2"][0].df)  # solo las alineadas
    assert k.shape == (filas_esperadas, filas_esperadas), (k.shape, filas_esperadas)
    assert np.allclose(np.diag(k), 1.0), np.diag(k)
    assert np.allclose(k, k.T), "no simétrica"
    print(f"[OK] gram filtrada {k.shape}: sin filas de P3, diag=1, simétrica")


def test_gram_global_pool_completo():
    """Pool sin filtrar (dict entero) — P3 entra con NaN contra P1 (lógica viva)."""
    tablas, escala, _ = _fixture()

    with tempfile.TemporaryDirectory() as d:
        generar_gram_global(tablas, {}, escala, d)
        k = pd.read_csv(os.path.join(d, "gram_global.csv"), index_col=0)

    total_filas = sum(len(t.df) for ts in tablas.values() for t in ts)
    assert k.shape == (total_filas, total_filas), (k.shape, total_filas)
    assert np.allclose(np.diag(k.values), 1.0), np.diag(k.values)

    v = k.values
    ambos = ~np.isnan(v) & ~np.isnan(v.T)
    assert np.allclose(v[ambos], v.T[ambos]), "no simétrica"

    filas_p1 = [i for i, e in enumerate(k.index) if e.startswith("P1#")]
    filas_p3 = [i for i, e in enumerate(k.index) if e.startswith("P3#")]
    assert filas_p1 and filas_p3
    bloque = v[np.ix_(filas_p1, filas_p3)]
    assert np.isnan(bloque).all(), "P1 vs P3 no compartía variables y no quedó NaN"
    print(f"[OK] gram pool completo {k.shape}: diag=1, simétrica (NaN ok), P1<->P3 en NaN")


if __name__ == "__main__":
    test_gram_global_filtrado()
    test_gram_global_pool_completo()
    print("OK: todos los asserts de gram global pasan")
