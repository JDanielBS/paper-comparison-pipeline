"""
Fase 1 (parte 1): convierte PDFs a Markdown con pymupdf4llm preservando tablas
(sintaxis Markdown) y extrayendo imágenes a <paper_id>/imagenes/.
Cada PDF se procesa de forma independiente: si uno falla, el lote continúa.
"""

import os
import re
from pathlib import Path

import fitz  # PyMuPDF
import pymupdf4llm


def normalizar_enlaces_imagenes(md_texto):
    """Fuerza rutas relativas limpias 'imagenes/<archivo>' en los enlaces de imagen."""
    def reemplazar_enlace(match):
        alt = match.group(1)
        nombre_archivo = os.path.basename(match.group(2).strip().replace("\\", "/"))
        return f"![{alt}](imagenes/{nombre_archivo})"

    return re.sub(r'!\[(.*?)\]\((.*?)\)', reemplazar_enlace, md_texto)


def convertir_pdf(pdf_path, dir_salida_base, sobrescribir=False):
    """
    Convierte un PDF. Guarda en:
        dir_salida_base/<paper_id>/contenido.md
        dir_salida_base/<paper_id>/imagenes/*
    """
    pdf_path = Path(pdf_path).resolve()
    if not pdf_path.exists():
        raise FileNotFoundError(f"No existe el archivo PDF: {pdf_path}")

    dir_salida_base = Path(dir_salida_base)
    paper_id = pdf_path.stem
    dir_paper = dir_salida_base / paper_id
    dir_imagenes = dir_paper / "imagenes"
    archivo_md = dir_paper / "contenido.md"

    if archivo_md.exists() and not sobrescribir:
        return {"paper_id": paper_id, "estado": "omitido", "archivo_md": str(archivo_md)}

    dir_imagenes.mkdir(parents=True, exist_ok=True)
    if sobrescribir:
        for f_img in dir_imagenes.glob("*.*"):
            try:
                f_img.unlink()
            except Exception:
                pass

    try:
        doc = fitz.open(str(pdf_path))
    except Exception as e:
        raise RuntimeError(f"PyMuPDF no pudo abrir el archivo PDF: {e}") from e

    try:
        md_text = pymupdf4llm.to_markdown(
            doc,
            write_images=True,
            image_path=str(dir_imagenes),
            image_format="png",
            dpi=150,
        )
    finally:
        doc.close()

    archivo_md.write_text(normalizar_enlaces_imagenes(md_text), encoding="utf-8")

    return {
        "paper_id": paper_id,
        "estado": "convertido",
        "archivo_md": str(archivo_md),
        "num_imagenes": len(list(dir_imagenes.glob("*.*"))),
    }


def buscar_pdfs(dir_entrada):
    """Todos los PDFs (recursivo) dentro de `dir_entrada`."""
    dir_entrada = Path(dir_entrada)
    return sorted(dir_entrada.rglob("*.pdf")) if dir_entrada.exists() else []
