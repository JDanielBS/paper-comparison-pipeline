"""
Verificación del UMAP global sobre la Gram RBF (asserts):

Se alimenta de la Gram filtrada con _tablas_relacionadas (mismo fixture que
test_gram_global.py): P3 no comparte variables con nadie y NO debe aparecer
ni en k_global/etiquetas ni en umap_coords.csv.

Uso:  python tests/test_umap_gram.py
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
from pipeline.fase4_matematicas.umap_gram import generar_umap_global


def _tabla(indice, columnas, datos):
    return TablaNumerica(indice, f"tabla{indice}",
                         pd.DataFrame(datos, columns=columnas), [])


def test_umap_gram():
    from pipeline.fase4_matematicas.fase import _tablas_relacionadas

    # P1: [A, B] | P2: tabla1 [A, B] + tabla2 [C] | P3: [C] — solo (P1, P2) es alineable
    tablas = {
        "P1": [_tabla(1, ["A", "B"], [[1.0, 2.0], [3.0, 4.0]])],
        "P2": [_tabla(1, ["A", "B"], [[5.0, 6.0], [7.0, 8.0]]),
               _tabla(2, ["C"], [[10.0], [20.0]])],
        "P3": [_tabla(1, ["C"], [[30.0], [40.0]])],
    }
    escala = ({"A": 0.0, "B": 0.0, "C": 0.0}, {"A": 1.0, "B": 1.0, "C": 1.0})
    alineaciones = {
        ("P1", "P2"): Alineacion(tablas["P1"][0].df.copy(), tablas["P2"][0].df.copy(),
                                 ["A", "B"], tablas["P1"][0], tablas["P2"][0], []),
    }

    with tempfile.TemporaryDirectory() as d:
        filtrado = _tablas_relacionadas(alineaciones)
        k_global, distancias, etiquetas, sigma = generar_gram_global(filtrado, {}, escala, d)
        assert not any(str(e).startswith("P3#") for e in etiquetas), etiquetas
        generar_umap_global(k_global, distancias, etiquetas, d)
        assert os.path.exists(os.path.join(d, "umap_global.png"))
        coords = pd.read_csv(os.path.join(d, "umap_coords.csv"))

    filas_esperadas = len(tablas["P1"][0].df) + len(tablas["P2"][0].df)  # P1 + P2t1
    assert len(coords) == filas_esperadas, (len(coords), filas_esperadas)
    assert set(coords["paper_id"]) == {"P1", "P2"}, sorted(set(coords["paper_id"]))
    assert not (coords["paper_id"] == "P3").any(), "P3 aparece en umap_coords.csv"
    assert coords[["umap_1", "umap_2"]].to_numpy().shape == (filas_esperadas, 2)
    n_clusters = coords["cluster"].nunique()
    assert 1 <= n_clusters <= filas_esperadas, n_clusters

    print(f"[OK] umap filtrado: {len(coords)} filas (P1+P2, sin P3), "
          f"coords ({filas_esperadas}, 2), {n_clusters} cluster(s)")


if __name__ == "__main__":
    test_umap_gram()
    print("OK: todos los asserts del UMAP global pasan")
