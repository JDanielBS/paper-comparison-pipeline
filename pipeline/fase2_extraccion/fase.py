"""Fase 2: intención del autor y vector de atributos (Azure OpenAI) por paper."""

from pipeline.fase2_extraccion.intencion import ErrorFatal, procesar_paper


def ejecutar(corrida, forzar=False, **_):
    papers = corrida.papers_con_archivo(1, "contenido.md")
    if not papers:
        raise FileNotFoundError("Fase 1 no produjo ningún contenido.md en esta corrida.")

    dir_fase = corrida.dir_fase(2)
    conteo = {"ok": 0, "omitido": 0, "error_validacion": 0, "error_llamada": 0}
    errores, sin_seccion = [], []

    for i, (paper_id, ruta_md) in enumerate(papers.items(), 1):
        print(f"  [{i}/{len(papers)}] {paper_id} ... ", end="", flush=True)
        try:
            res = procesar_paper(paper_id, str(ruta_md), dir_fase / paper_id, sobrescribir=forzar)
        except ErrorFatal as e:
            raise RuntimeError(f"Error fatal de configuración Azure: {e}") from e

        conteo[res["estado"]] += 1
        if res["seccion_faltante"]:
            sin_seccion.append(paper_id)
        if res["estado"] == "ok":
            print("OK" + (" (aviso: abstract o conclusiones no encontrado)" if res["seccion_faltante"] else ""))
        elif res["estado"] == "omitido":
            print("OMITIDO (ya existe intencion.json)")
        else:
            errores.append({"paper_id": paper_id, "tipo": res["estado"], "detalle": res["error"]})
            print(f"ERROR: {res['error']}")

    corrida.registrar_fase(
        2, "ok" if not errores else "parcial",
        papers=len(papers), **conteo, errores=errores, seccion_faltante=sin_seccion,
    )
