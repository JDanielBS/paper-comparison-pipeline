"""
Cálculo de Distancias, Kernel RBF y Maximum Mean Discrepancy (MMD).

Parte 2 de la Fase 4:
Basado en la sección 3.2 de Estrategia_Leche_Entera.md:
1. Matriz de distancias euclidianas entre todas las filas combinadas (cdist).
2. Kernel RBF con sigma = mediana de las distancias (heurística de la mediana):
   K(x,y) = exp(-d(x,y)^2 / (2 * sigma^2)).
3. MMD² = mean(K_11) + mean(K_22) - 2 * mean(K_12).
4. Genera visualización heatmap (rojo = mayor diferencia/más distintos, azul = menor diferencia/más parecidos).
5. Guarda MMD y heatmap en metricas_matematicas/salida/.
"""

import json
import os
from typing import Any, Dict, List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")  # Backend no interactivo
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.spatial.distance import cdist


def rbf_gram(x: np.ndarray, distancias: Optional[np.ndarray] = None) -> Tuple[np.ndarray, float]:
    """
    x ya estandarizado. Devuelve (k_matriz, sigma) vía heurística de la mediana.

    distancias: opcional, matriz de distancias precalculada (p. ej. euclidiana con
    NaN, como en la gram global); por defecto cdist(x, x).
    Si d tiene NaN: sigma se calcula solo sobre d > 0 (NaN queda fuera) y K queda
    NaN donde d es NaN. Kernel puro: K = exp(-d^2 / (2*sigma^2)), diag = 1, sin restar 1.
    """
    if distancias is None:
        distancias = cdist(x, x, metric="euclidean")
    # Distancias estrictamente positivas entre pares distintos (NaN excluido: NaN > 0 es False)
    d_positivas = distancias[distancias > 0]
    if len(d_positivas) > 0:
        sigma = float(np.median(d_positivas))
    else:
        sigma = 1.0
    gamma = 1.0 / (2.0 * (sigma ** 2))
    k_matriz = np.exp(-gamma * (distancias ** 2))
    return k_matriz, sigma


def calcular_mmd(
    df1: pd.DataFrame,
    df2: pd.DataFrame,
    paper1_id: str,
    paper2_id: str,
    escala: Optional[Tuple[Dict[str, float], Dict[str, float]]] = None
):
    """
    Calcula el estimador de Maximum Mean Discrepancy (MMD) usando Kernel RBF
    con heurística de la mediana sobre las distancias euclidianas.

    escala=None  : z-score con media/std del conjunto combinado del par (modo "par").
    escala=(medias, stds) por columna: z-score con estadísticos del corpus (modo "corpus"),
    para que los MMD de pares distintos sean comparables entre sí.
    """
    x1 = df1.to_numpy(dtype=np.float64)
    x2 = df2.to_numpy(dtype=np.float64)

    n1 = len(x1)
    n2 = len(x2)

    # 1. Estandarización z-score por columna sobre el conjunto combinado.
    #    Se hace ANTES de calcular distancias para que variables con distinto
    #    rango numérico (MPa vs °C) contribuyan por igual a la distancia euclidiana.
    x_comb_raw = np.vstack([x1, x2])
    cols_df = list(df1.columns)
    if escala is None:
        medias = np.mean(x_comb_raw, axis=0)
        desviaciones = np.std(x_comb_raw, axis=0, ddof=0)
    else:
        medias = np.array([escala[0][c] for c in cols_df], dtype=np.float64)
        desviaciones = np.array([escala[1][c] for c in cols_df], dtype=np.float64)
    # Columnas con std = 0 (todos los valores iguales) se dejan en 0 tras centrar.
    desviaciones_safe = np.where(desviaciones == 0, 1.0, desviaciones)
    x_comb = (x_comb_raw - medias) / desviaciones_safe

    # 2. Distancias euclidianas + kernel RBF (función compartida con la gram global)
    k_matriz, sigma = rbf_gram(x_comb)

    # 3. Dividir en bloques por paper
    k11 = k_matriz[:n1, :n1]
    k22 = k_matriz[n1:, n1:]
    k12 = k_matriz[:n1, n1:]

    # Estimador sin sesgo (Gretton et al.): excluir diagonal de k11 y k22.
    # K(x_i, x_i) = 1 siempre (afinidad consigo mismo), infla la similitud
    # intra-grupo y sesga MMD hacia arriba, especialmente con n chico.
    # mean_k12 se deja intacto: los pares inter-paper no tienen diagonal propia.
    advertencias = []

    if n1 > 1:
        # Suma total de k11 menos la diagonal (que vale 1.0 en cada elemento i,i)
        suma_k11_sin_diag = float(np.sum(k11)) - float(np.trace(k11))
        mean_k11 = suma_k11_sin_diag / (n1 * (n1 - 1))
    else:
        mean_k11 = float(np.mean(k11))
        advertencias.append("n1 <= 1: mean_k11 calculado CON diagonal (sin sesgo imposible)")

    if n2 > 1:
        suma_k22_sin_diag = float(np.sum(k22)) - float(np.trace(k22))
        mean_k22 = suma_k22_sin_diag / (n2 * (n2 - 1))
    else:
        mean_k22 = float(np.mean(k22))
        advertencias.append("n2 <= 1: mean_k22 calculado CON diagonal (sin sesgo imposible)")

    mean_k12 = float(np.mean(k12))

    mmd_cuadrado = mean_k11 + mean_k22 - (2.0 * mean_k12)
    mmd_valor = float(np.sqrt(max(0.0, mmd_cuadrado)))

    cols = list(df1.columns)
    resultado = {
        "paper_1": paper1_id,
        "paper_2": paper2_id,
        "n_filas_p1": n1,
        "n_filas_p2": n2,
        "variables_alineadas": cols,
        "escalado": True,
        "estandarizacion": "par" if escala is None else "corpus",
        "escalado_media_por_columna": {
            col: round(float(medias[i]), 4) for i, col in enumerate(cols)
        },
        "escalado_std_por_columna": {
            col: round(float(desviaciones[i]), 4) for i, col in enumerate(cols)
        },
        "estimador": "sin_sesgo_excluye_diagonal",
        "sigma_mediana": round(sigma, 4),
        "mean_k11": round(mean_k11, 4),
        "mean_k22": round(mean_k22, 4),
        "mean_k12": round(mean_k12, 4),
        "mmd_cuadrado": round(mmd_cuadrado, 6),
        "mmd": round(mmd_valor, 4),
        "interpretacion": (
            "mientras mas grande la diferencia entre MMD de pares distintos (ej. 100x a 300x), "
            "mas distinto el comportamiento numerico. Datos estandarizados (z-score por columna); ver campo 'estandarizacion'."
        )
    }
    if advertencias:
        resultado["advertencias"] = advertencias

    return resultado, k_matriz, sigma


def generar_heatmap(
    resultado_mmd: Dict[str, Any],
    k_matriz: np.ndarray,
    paper1_id: str,
    paper2_id: str,
    ruta_png: str
):
    """
    Genera el heatmap representativo con matplotlib/seaborn:
    - Colores: Rojo = valores mayores / más distintos, Azul = valores menores / más parecidos.
    - Guarda en formato PNG.
    """
    n1 = resultado_mmd["n_filas_p1"]
    n2 = resultado_mmd["n_filas_p2"]
    mmd_val = resultado_mmd["mmd"]

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # Panel 1: distancia de discrepancia (1 - K), calculada APARTE del kernel.
    # k_matriz es el kernel RBF puro (diag = 1) que usa el MMD y no se transforma aquí.
    discrepancia_k = 1.0 - k_matriz
    labels = [f"P1-{i+1}" for i in range(n1)] + [f"P2-{j+1}" for j in range(n2)]

    sns.heatmap(
        discrepancia_k,
        ax=axes[0],
        cmap="coolwarm",  # azul (0 = parecidos) a rojo (1 = distintos)
        vmin=0.0,
        vmax=1.0,
        xticklabels=labels,
        yticklabels=labels,
        cbar_kws={"label": "Discrepancia Kernel (1 - K(x,y))"}
    )
    axes[0].set_title(f"Discrepancia 1 - K por Experimento\n(Bloques {paper1_id[:12]}... y {paper2_id[:12]}...)")
    axes[0].axvline(n1, color="black", linewidth=2, linestyle="--")
    axes[0].axhline(n1, color="black", linewidth=2, linestyle="--")

    # Panel 2: Matriz MMD entre papers (2x2 simétrica)
    matriz_mmd_2x2 = np.array([
        [0.0, mmd_val],
        [mmd_val, 0.0]
    ])
    p_labels = [paper1_id[:14] + "..", paper2_id[:14] + ".."]

    sns.heatmap(
        matriz_mmd_2x2,
        ax=axes[1],
        annot=True,
        fmt=".4f",
        cmap="coolwarm",
        vmin=0.0,
        vmax=max(1.0, mmd_val * 1.2),
        xticklabels=p_labels,
        yticklabels=p_labels,
        cbar_kws={"label": "MMD (Discrepancia Media Máxima)"}
    )
    axes[1].set_title(f"Matriz MMD entre Papers\n(MMD = {mmd_val:.4f})")

    plt.tight_layout()
    plt.savefig(ruta_png, dpi=200)
    plt.close()



def generar_heatmap_global(ruta_csv: str, ruta_png: str, paper_ids: List[str], mmd_pares: Dict[Tuple[str, str], float]):
    """Matriz N x N de MMD entre papers (vacía donde el par no se calculó) + heatmap."""
    n = len(paper_ids)
    m = np.full((n, n), np.nan)
    np.fill_diagonal(m, 0.0)  # un paper consigo mismo: MMD = 0
    for (a, b), v in mmd_pares.items():
        i, j = paper_ids.index(a), paper_ids.index(b)
        m[i, j] = m[j, i] = v  # se calcula una vez por par y se espeja
    df = pd.DataFrame(m, index=paper_ids, columns=paper_ids)
    df.to_csv(ruta_csv, encoding="utf-8")

    etiquetas = [p[:16] for p in paper_ids]
    plt.figure(figsize=(max(6, n * 1.1), max(5, n * 0.9)))
    sns.heatmap(df.values, mask=np.isnan(df.values), annot=True, fmt=".3f", cmap="coolwarm",
                xticklabels=etiquetas, yticklabels=etiquetas, cbar_kws={"label": "MMD"})
    plt.title("MMD entre papers (en blanco: par no calculado)")
    plt.tight_layout()
    plt.savefig(ruta_png, dpi=200)
    plt.close()
