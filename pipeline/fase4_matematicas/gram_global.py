"""
Matriz de kernel RBF GLOBAL de la Fase 4 (independiente del número de papers).

Todas las filas de todas las tablas extraídas en la corrida, apiladas en una sola
matriz cuadrada sobre la unión de columnas canónicas (donde a una fila le falta una
variable, NaN; nada se descarta). Z-score corpus-wide; distancia euclidiana por par
de filas solo sobre las columnas válidas en ambas; kernel puro con diagonal = 1
(sin restar 1). Se reordena por bloques de similitud (linkage + dendrograma).

Salidas en fase4_matematicas/:
  gram_global.csv            matriz reordenada, labels paper_id#tabla#fila
  heatmap_gram_global.png    heatmap (mask NaN, coolwarm, vmin=0, vmax=1)
"""

from pathlib import Path
from typing import Dict, List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")  # Backend no interactivo
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.cluster.hierarchy import dendrogram, linkage
from scipy.spatial.distance import squareform

from pipeline.fase4_matematicas.extraer_numerico import TablaNumerica, canonizar
from pipeline.fase4_matematicas.mmd import rbf_gram


def _distancia_euclidiana_nan(x: np.ndarray) -> np.ndarray:
    """
    Distancia euclidiana por par de filas usando SOLO las columnas con valor en
    ambas filas, dividida por el número de columnas usadas en ese par (equivale a
    la distancia euclidiana sobre las variables en común). Si dos filas no
    comparten ninguna variable, su distancia es NaN (ni 0 ni infinito).
    """
    n = x.shape[0]
    valido = ~np.isnan(x)                       # (n, cols)
    d = np.empty((n, n), dtype=np.float64)
    for i in range(n):
        comun = valido[i] & valido              # columnas válidas en i y en cada j
        cnt = comun.sum(axis=1)
        sq = np.where(comun, (x[i] - x) ** 2, 0.0).sum(axis=1)
        con_datos = cnt > 0
        d[i, con_datos] = np.sqrt(sq[con_datos] / cnt[con_datos])
        d[i, ~con_datos] = np.nan
    np.fill_diagonal(d, 0.0)  # una fila consigo misma siempre comparte sus variables
    return d


def distancia_sin_nan(d: np.ndarray) -> np.ndarray:
    """NaN -> distancia máxima observada. Solo para clustering/UMAP (que no
    toleran NaN); los valores guardados en la matriz final no se tocan."""
    finitas = d[~np.isnan(d)]
    dmax = float(finitas.max()) if finitas.size else 0.0
    return np.where(np.isnan(d), dmax, d)


def _ordenar_por_similitud(d: np.ndarray) -> List[int]:
    """Orden de hojas del dendrograma. NaN -> distancia máxima observada, solo para
    decidir el orden; los valores guardados en la matriz final no se tocan."""
    z = linkage(squareform(distancia_sin_nan(d)), method="average")
    return dendrogram(z, no_plot=True)["leaves"]


def generar_gram_global(
    tablas: Dict[str, List[TablaNumerica]],
    mapeo: Dict[str, str],
    escala: Optional[Tuple[Dict[str, float], Dict[str, float]]],
    dir_fase,
) -> Tuple[np.ndarray, np.ndarray, List[str], float]:
    """
    Genera gram_global.csv + heatmap_gram_global.png con el kernel RBF de TODAS las
    observaciones de TODOS los papers de la corrida (cada tabla cuenta una sola vez).
    Devuelve (k_ord, distancias_ord, etiquetas_ord, sigma) como insumo del UMAP global.

    escala: (medias, stds) por columna del corpus, como en calcular_mmd. Las columnas
    que no estén en escala (papeles de papers sin par calculado) se estandarizan con
    media/std NaN-safe del propio pool.
    """
    dir_fase = Path(dir_fase)

    # 1. Pool de observaciones: cada tabla una vez, columnas canónicas
    bloques: List[pd.DataFrame] = []
    etiquetas: List[str] = []
    for pid in sorted(tablas):
        for t in sorted(tablas[pid], key=lambda t: t.indice):
            df = canonizar(t, mapeo)
            if df.empty:
                continue
            bloques.append(df)
            etiquetas.extend(f"{pid}#{t.indice}#{r}" for r in range(len(df)))
    if not bloques:
        print("  -> Sin tablas numéricas: no se genera gram global")
        return

    # 2. Unión de columnas: donde falta una variable, NaN (no se inventa valor)
    columnas = sorted({c for df in bloques for c in df.columns})
    x = np.vstack([df.reindex(columns=columnas).to_numpy(dtype=np.float64) for df in bloques])

    # 3. Z-score corpus-wide; columnas sin estadístico usan media/std NaN-safe del pool
    datos = pd.DataFrame(x, columns=columnas)
    if escala is None:
        medias = pd.Series(np.nan, index=columnas, dtype=np.float64)
        stds = pd.Series(np.nan, index=columnas, dtype=np.float64)
    else:
        medias = pd.Series({c: escala[0].get(c, np.nan) for c in columnas}, dtype=np.float64)
        stds = pd.Series({c: escala[1].get(c, np.nan) for c in columnas}, dtype=np.float64)
    faltan = ~(np.isfinite(medias) & np.isfinite(stds))
    if faltan.any():
        cols = list(medias.index[faltan])
        medias[cols] = datos[cols].mean()   # skipna=True, sin avisos por NaN
        stds[cols] = datos[cols].std(ddof=0)
    stds_safe = stds.replace(0.0, 1.0)
    x = (x - medias.to_numpy()) / stds_safe.to_numpy()

    # 4. Distancias NaN-aware + kernel RBF puro (diag = 1; NaN donde no hay variables en común)
    distancias = _distancia_euclidiana_nan(x)
    k_global, sigma = rbf_gram(x, distancias=distancias)

    # 5. Reordenar por bloques de similitud (efecto "cuadros en la diagonal")
    orden = _ordenar_por_similitud(distancias)
    k_ord = k_global[np.ix_(orden, orden)]
    distancias_ord = distancias[np.ix_(orden, orden)]
    etiquetas_ord = [etiquetas[i] for i in orden]

    # 6. Salidas
    pd.DataFrame(k_ord, index=etiquetas_ord, columns=etiquetas_ord).to_csv(
        dir_fase / "gram_global.csv", encoding="utf-8")

    n = len(etiquetas_ord)
    plt.figure(figsize=(max(8, n * 0.35), max(6, n * 0.3)))
    sns.heatmap(
        k_ord,
        mask=np.isnan(k_ord),
        cmap="coolwarm_r",  # 0 (distintos) en rojo, 1 (idénticos, diagonal) en azul
        vmin=0.0,
        vmax=1.0,
        annot=n <= 40,
        fmt=".3f",
        xticklabels=etiquetas_ord,
        yticklabels=etiquetas_ord,
        cbar_kws={"label": "Kernel RBF"},
    )
    plt.title(f"Gram global RBF ({n} observaciones, sigma = {sigma:.4f})")
    plt.tight_layout()
    plt.savefig(dir_fase / "heatmap_gram_global.png", dpi=200)
    plt.close()
    print(f"  -> Gram global: {n} observaciones de {len({e.split('#')[0] for e in etiquetas})} papers")
    return k_ord, distancias_ord, etiquetas_ord, sigma
