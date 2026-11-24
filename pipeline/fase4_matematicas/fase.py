"""
Fase 4: métricas matemáticas (covarianza, Pearson, kernel RBF, MMD) sobre los pares
mejor rankeados por la fase 3. Independiente del dominio: extrae todas las tablas numéricas
de cada paper, normaliza los nombres de columna del corpus y, para cada par, compara las dos
tablas que más variables canónicas comparten. Un par sin variables comunes se omite sin
detener la fase.

Salida (fase4_matematicas/):
  <paper_id>/{tablas.json, tablas/tabla_NN.csv}
  mapeo_columnas.json
  pares/<p1>__<p2>/{datos_alineados_*, covarianza_*, correlacion_*, resultado_mmd.json, heatmap_mmd.png}
  resumen_mmd.json, matriz_mmd.csv, heatmap_global.png
  gram_global.csv, heatmap_gram_global.png (kernel RBF global de las tablas de pares alineados)
"""

import json
import shutil
from typing import Dict, List, Optional, Tuple

import numpy as np

from pipeline.fase4_matematicas.extraer_numerico import (
    TablaNumerica,
    alinear_pares_tablas,
    extraer_tablas_paper,
    obtener_mapeo_columnas,
)
from pipeline.fase4_matematicas.gram_global import generar_gram_global
from pipeline.fase4_matematicas.lineal import calcular_covarianza_y_correlacion
from pipeline.fase4_matematicas.mmd import calcular_mmd, generar_heatmap, generar_heatmap_global
from pipeline.fase4_matematicas.umap_gram import generar_umap_global


def seleccionar_pares(resumen: List[dict], top_k: Optional[int], umbral: Optional[float]) -> List[dict]:
    """Ordena por score combinado, filtra por umbral (si hay) y recorta a top_k (si hay)."""
    pares = sorted(resumen, key=lambda x: x.get("combinado", 0.0), reverse=True)
    if umbral is not None:
        pares = [p for p in pares if p.get("combinado", 0.0) >= umbral]
    if top_k is not None:
        pares = pares[:top_k]
    return pares


def _estadisticos_corpus(alineaciones: dict):
    """
    Media y std por variable canónica sobre las tablas realmente usadas en algún par
    (cada tabla cuenta una sola vez aunque participe en varios pares).
    """
    usadas = {}
    for (p1, p2), al in alineaciones.items():
        usadas[(p1, al.tabla1.indice)] = al.df1
        usadas[(p2, al.tabla2.indice)] = al.df2
    acumulado: Dict[str, list] = {}
    for df in usadas.values():
        for c in df.columns:
            acumulado.setdefault(c, []).extend(df[c].tolist())
    return ({c: float(np.mean(v)) for c, v in acumulado.items()},
            {c: float(np.std(v)) for c, v in acumulado.items()})


def _tablas_relacionadas(alineaciones: dict) -> Dict[str, List[TablaNumerica]]:
    """Solo las tablas que participaron en al menos un par alineado (variables cercanas)."""
    vistas: Dict[Tuple[str, int], TablaNumerica] = {}
    for (p1, p2), al in alineaciones.items():
        vistas[(p1, al.tabla1.indice)] = al.tabla1
        vistas[(p2, al.tabla2.indice)] = al.tabla2
    agrupado: Dict[str, List[TablaNumerica]] = {}
    for (pid, _), t in vistas.items():
        agrupado.setdefault(pid, []).append(t)
    return agrupado


def ejecutar(corrida, forzar=False, top_k=10, umbral=None, zscore="corpus", **_):
    ruta_resumen3 = corrida.dir / "fase3_similitud" / "resumen.json"
    if not ruta_resumen3.exists():
        raise FileNotFoundError("Falta fase3_similitud/resumen.json: ejecuta antes la fase 3.")

    resumen3 = json.loads(ruta_resumen3.read_text(encoding="utf-8"))
    pares = seleccionar_pares(resumen3, top_k, umbral)
    if not pares:
        raise ValueError("Ningún par cumple el criterio de selección (top_k / umbral).")

    dir_fase = corrida.dir_fase(4)
    # Todo lo derivado de la selección de pares se recalcula en cada ejecución
    shutil.rmtree(dir_fase / "pares", ignore_errors=True)
    mds = corrida.papers_con_archivo(1, "contenido.md")
    print(f"  Pares seleccionados: {len(pares)} (top_k={top_k}, umbral={umbral}, zscore={zscore})")

    # 1. Extracción de tablas numéricas, una vez por paper involucrado
    ids = sorted({p for par in pares for p in (par["paper_1"], par["paper_2"])})
    tablas: Dict[str, list] = {}
    fallos: Dict[str, str] = {}
    for pid in ids:
        try:
            tablas[pid] = extraer_tablas_paper(pid, mds.get(pid, ""), dir_fase / pid, forzar=forzar)
        except Exception as e:
            fallos[pid] = str(e)
            print(f"  ! [{pid}] extracción fallida: {e}")
        else:
            if not tablas[pid]:
                fallos[pid] = "ninguna tabla numérica experimental"
                print(f"  ! [{pid}] sin tablas numéricas experimentales")

    # 2. Normalización de nombres de columna (corpus completo)
    utiles = {pid: t for pid, t in tablas.items() if t}
    mapeo = obtener_mapeo_columnas(utiles, dir_fase / "mapeo_columnas.json", forzar=forzar) if utiles else {}

    # 3. Alinear cada par
    alineaciones = {}
    omitidos = []
    for par in pares:
        p1, p2 = par["paper_1"], par["paper_2"]
        if p1 in fallos or p2 in fallos:
            culpable = p1 if p1 in fallos else p2
            omitidos.append({"par": [p1, p2], "motivo": f"{culpable}: {fallos[culpable]}"})
            continue
        try:
            alineaciones[(p1, p2)] = alinear_pares_tablas(tablas[p1], tablas[p2], mapeo)
        except ValueError as e:
            omitidos.append({"par": [p1, p2], "motivo": str(e)})
            print(f"  ! Par omitido [{p1} vs {p2}]: {e}")

    if not alineaciones:
        raise ValueError("Ningún par tiene variables numéricas comunes para comparar (ver manifest.json).")

    escala = _estadisticos_corpus(alineaciones) if zscore == "corpus" else None

    # Gram global + UMAP complementarios (no reemplazan el MMD por pares; solo entran
    # tablas de pares alineados — papers sin variables comunes quedan fuera del pool)
    try:
        k_global, distancias, etiquetas, sigma = generar_gram_global(
            _tablas_relacionadas(alineaciones), mapeo, escala, dir_fase)
        generar_umap_global(k_global, distancias, etiquetas, dir_fase)
    except Exception as e:
        print(f"  ! Gram global / UMAP no generados: {e}")

    # 4. Métricas por par
    resultados, mmd_pares = [], {}
    for (p1, p2), al in alineaciones.items():
        dir_par = dir_fase / "pares" / f"{p1}__{p2}"
        dir_par.mkdir(parents=True, exist_ok=True)
        al.df1.to_csv(dir_par / f"datos_alineados_{p1}.csv", index=False, encoding="utf-8")
        al.df2.to_csv(dir_par / f"datos_alineados_{p2}.csv", index=False, encoding="utf-8")
        calcular_covarianza_y_correlacion(al.df1, p1, dir_par)
        calcular_covarianza_y_correlacion(al.df2, p2, dir_par)

        res, k_matriz, _ = calcular_mmd(al.df1, al.df2, p1, p2, escala=escala)
        res["tabla_paper_1"] = al.tabla1.titulo
        res["tabla_paper_2"] = al.tabla2.titulo
        res["alternativas_tablas"] = al.alternativas
        (dir_par / "resultado_mmd.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
        generar_heatmap(res, k_matriz, p1, p2, str(dir_par / "heatmap_mmd.png"))

        mmd_pares[(p1, p2)] = res["mmd"]
        resultados.append({
            "paper_1": p1, "paper_2": p2, "mmd": res["mmd"], "mmd_cuadrado": res["mmd_cuadrado"],
            "n_filas": [res["n_filas_p1"], res["n_filas_p2"]], "variables": al.columnas,
            "tabla_paper_1": al.tabla1.titulo, "tabla_paper_2": al.tabla2.titulo,
            "alternativas_tablas": al.alternativas,
        })
        print(f"  {p1[:24]} vs {p2[:24]}: {len(al.columnas)} vars, MMD = {res['mmd']:.4f}")

    # 5. Resumen global
    (dir_fase / "resumen_mmd.json").write_text(
        json.dumps({"zscore": zscore, "resultados": resultados, "omitidos": omitidos},
                   indent=2, ensure_ascii=False), encoding="utf-8")
    # Papers de los pares seleccionados (no solo los calculados): los pares omitidos
    # por falta de variables comunes quedan como NaN en la matriz, no como 0 ni ausentes.
    generar_heatmap_global(str(dir_fase / "matriz_mmd.csv"), str(dir_fase / "heatmap_global.png"), ids, mmd_pares)

    corrida.registrar_fase(
        4, "ok" if not omitidos and not fallos else "parcial",
        pares_calculados=len(resultados), pares_omitidos=omitidos, papers_sin_datos=fallos,
        top_k=top_k, umbral=umbral, zscore=zscore,
    )
    print("\n  AVISO: los resultados requieren validación de la ingeniera de alimentos antes de usarse en Aspen Plus.")
