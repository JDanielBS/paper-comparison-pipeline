"""
Fase 3: similitud fenomenológica entre todos los pares de papers de la corrida.
  - Jaccard sobre variables canónicas (normalización ontológica con Azure OpenAI).
  - Coseno sobre embeddings de motivacion_autor (Gemini).
Salida: matriz_jaccard.csv, matriz_coseno.csv, mapeo_variables.json, embeddings.json, resumen.json.
"""

import csv
import json
from typing import Dict, List

from pipeline.fase3_similitud.coseno import calcular_coseno_papers
from pipeline.fase3_similitud.jaccard import calcular_jaccard_papers, cargar_intenciones


def _guardar_matriz_csv(ruta, paper_ids: List[str], valores: Dict[tuple, float]):
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["paper_id"] + paper_ids)
        for p1 in paper_ids:
            w.writerow([p1] + [f"{valores.get((p1, p2), 0.0):.4f}" for p2 in paper_ids])


def ejecutar(corrida, forzar=False, **_):
    dir_fase = corrida.dir_fase(3)
    ruta_resumen = dir_fase / "resumen.json"

    if ruta_resumen.exists() and not forzar:
        print("  OMITIDO (ya existe resumen.json; usa --forzar para recalcular)")
        if "3" not in corrida.manifest["fases"]:
            corrida.registrar_fase(3, "ok", nota="resultados preexistentes")
        return

    papers = cargar_intenciones(corrida)
    paper_ids = sorted(papers)
    if len(paper_ids) < 2:
        raise ValueError(f"La fase 3 necesita al menos 2 papers con intencion.json (hay {len(paper_ids)}).")
    print(f"  Papers: {len(paper_ids)}")

    print("  [1/2] Jaccard sobre variables normalizadas...")
    paper_ids, jaccard_info, _ = calcular_jaccard_papers(papers, dir_fase, forzar_mapeo=forzar)

    print("  [2/2] Coseno sobre embeddings de motivación...")
    _, coseno, _ = calcular_coseno_papers(papers, ruta_cache=dir_fase / "embeddings.json")

    _guardar_matriz_csv(dir_fase / "matriz_jaccard.csv", paper_ids,
                        {par: info["jaccard"] for par, info in jaccard_info.items()})
    _guardar_matriz_csv(dir_fase / "matriz_coseno.csv", paper_ids, coseno)

    resumen = []
    for i, p1 in enumerate(paper_ids):
        for p2 in paper_ids[i + 1:]:
            j, c = jaccard_info[(p1, p2)]["jaccard"], coseno[(p1, p2)]
            solapadas = jaccard_info[(p1, p2)]["solapadas"]
            resumen.append({
                "paper_1": p1,
                "paper_2": p2,
                "jaccard": j,
                "coseno": c,
                "combinado": round(j + c, 4),
                "total_variables_solapadas": len(solapadas),
                "variables_solapadas": solapadas,
                "motivacion_p1": papers[p1].get("motivacion_autor", ""),
                "motivacion_p2": papers[p2].get("motivacion_autor", ""),
            })

    ruta_resumen.write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"\n  {'#':<3} {'Paper 1':<28} {'Paper 2':<28} {'Jaccard':<8} {'Coseno':<8} {'Combinado'}")
    for rank, it in enumerate(sorted(resumen, key=lambda x: x["combinado"], reverse=True), 1):
        print(f"  {rank:<3} {it['paper_1'][:27]:<28} {it['paper_2'][:27]:<28} "
              f"{it['jaccard']:<8.4f} {it['coseno']:<8.4f} {it['combinado']:.4f}")

    corrida.registrar_fase(3, "ok", papers=len(paper_ids), pares=len(resumen))
