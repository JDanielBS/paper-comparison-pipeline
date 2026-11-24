"""Fase 1: PDF a Markdown + validación cruzada. Entrada: corrida.entrada (carpeta de PDFs)."""

from pipeline.fase1_conversion.convertir import buscar_pdfs, convertir_pdf
from pipeline.fase1_conversion.validar import validar_todos


def ejecutar(corrida, forzar=False, **_):
    pdfs = buscar_pdfs(corrida.entrada)
    if not pdfs:
        raise FileNotFoundError(f"No hay PDFs en {corrida.entrada}")

    ids = [p.stem for p in pdfs]
    duplicados = {i for i in ids if ids.count(i) > 1}
    if duplicados:
        raise ValueError(f"Nombres de PDF repetidos (paper_id debe ser único): {sorted(duplicados)}")

    dir_fase = corrida.dir_fase(1)
    convertidos, omitidos, fallidos = 0, 0, []
    for i, pdf in enumerate(pdfs, 1):
        print(f"  [{i}/{len(pdfs)}] {pdf.name} ... ", end="", flush=True)
        try:
            res = convertir_pdf(pdf, dir_fase, sobrescribir=forzar)
        except Exception as e:
            print("ERROR")
            print(f"       -> {str(e)[:150]}")
            fallidos.append({"paper_id": pdf.stem, "error": str(e)})
            continue
        if res["estado"] == "omitido":
            omitidos += 1
            print("OMITIDO (ya existe)")
        else:
            convertidos += 1
            print(f"OK ({res['num_imagenes']} imgs)")

    reportes = validar_todos(dir_fase, corrida.entrada)
    revisar = [r["paper_id"] for r in reportes if r.get("estado") == "revisar"]

    corrida.registrar_fase(
        1, "ok" if not fallidos else "parcial",
        papers=len(pdfs), convertidos=convertidos, omitidos=omitidos,
        fallidos=fallidos, a_revisar=revisar,
    )
