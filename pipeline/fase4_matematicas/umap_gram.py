"""
UMAP 2D global sobre la matriz de kernel RBF (Fase 4).

Recibe la Gram global completa de generar_gram_global() — TODOS los papers de
la corrida, unión de columnas con NaN donde falta variable — y genera:

  umap_coords.csv    paper_id, tabla_indice, fila_idx, umap_1, umap_2, cluster
  umap_global.png    scatter UMAP coloreado por cluster (umbral > umbral_cluster)

UMAP (metric="precomputed") no acepta NaN: las distancias sin variables en
común se sustituyen por la distancia máxima finita observada con
gram_global.distancia_sin_nan. El clustering corre sobre 1 - k_global (misma
sustitución de NaN ahí); d queda solo como insumo de UMAP. Ese reemplazo es
solo interno; gram_global.csv conserva sus NaN. El kernel persistido en
gram_global.csv es puro (diag = 1, sin restar 1).
"""

from pathlib import Path
from typing import List

import matplotlib
matplotlib.use("Agg")  # Backend no interactivo
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform

from pipeline.fase4_matematicas.gram_global import distancia_sin_nan


def generar_umap_global(
    k_global: np.ndarray,
    distancias: np.ndarray,
    etiquetas: List[str],
    dir_fase,
    umbral_cluster: float = 0.7,
) -> None:
    """
    k_global, distancias y etiquetas: retorno de generar_gram_global (ya
    reordenados). NaN en distancias (sin variables en común) se sustituye por
    la máxima finita solo para UMAP/clustering.
    """
    dir_fase = Path(dir_fase)
    n = k_global.shape[0]
    if n < 4:
        print(f"  ! UMAP: {n} observaciones (<4); se omite")
        return

    # 1. Distancia sin NaN (máx. finita observada) — insumo de UMAP y clustering
    d = distancia_sin_nan(distancias)

    # 2. UMAP sobre disimilitud precalculada (nunca se persiste 1 - k)
    import umap  # import local: dependencia opcional para el resto de la fase
    reducer = umap.UMAP(metric="precomputed", random_state=42)
    coords = reducer.fit_transform(d)

    # 3. Clusters sobre 1 - k_global (escala de afinidad [0,1], t = 1 - umbral);
    #    NaN en k (sin variables en común) -> máxima disimilitud con el helper
    #    compartido, mismo criterio que el orden de la Gram. d queda solo para UMAP.
    z = linkage(squareform(distancia_sin_nan(1.0 - k_global)), method="average")
    clusters = fcluster(z, t=1.0 - umbral_cluster, criterion="distance")

    # 4. Salidas
    partes = [e.split("#") for e in etiquetas]
    paper_ids = [p[0] for p in partes]
    tabla_idx = [int(p[1]) for p in partes]
    fila_idx = [int(p[2]) for p in partes]

    pd.DataFrame({
        "paper_id": paper_ids,
        "tabla_indice": tabla_idx,
        "fila_idx": fila_idx,
        "umap_1": coords[:, 0],
        "umap_2": coords[:, 1],
        "cluster": clusters,
    }).to_csv(dir_fase / "umap_coords.csv", index=False, encoding="utf-8")

    plt.figure(figsize=(8, 6))
    for c in np.unique(clusters):
        sel = clusters == c
        plt.scatter(coords[sel, 0], coords[sel, 1], s=30,
                    label=f"Cluster {c} (n={int(sel.sum())})")
    plt.title(f"UMAP 2D — coloreado por cluster (umbral > {umbral_cluster})")
    plt.xlabel("UMAP 1")
    plt.ylabel("UMAP 2")
    plt.legend(fontsize=8, frameon=False)
    plt.tight_layout()
    plt.savefig(dir_fase / "umap_global.png", dpi=200)
    plt.close()
    npapers = len(set(paper_ids))
    print(f"  -> UMAP global: {n} observaciones de {npapers} papers, "
          f"{len(np.unique(clusters))} cluster(s)")
