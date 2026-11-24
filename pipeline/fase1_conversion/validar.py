#!/usr/bin/env python3
"""
validar_conversion.py

Chequeo cruzado e independiente de la calidad de conversión de PDF a Markdown:
1. Conteo de páginas y texto plano de referencia con `pypdf`.
2. Detección y conteo de tablas con `pdfplumber` vs tablas Markdown (| ... |).
3. Conteo de imágenes embebidas con `PyMuPDF` (fitz) vs imágenes extraídas en disco.
4. Ratio de palabras: compara palabras del texto plano (pypdf) vs palabras del Markdown.
   Si ratio < 0.70 (menos del 70%), se marca como posible pérdida de contenido.
5. Genera `<paper_id>/reporte_validacion.json` con:
   - paginas
   - tablas_pdfplumber
   - tablas_markdown
   - imagenes_pdf
   - imagenes_extraidas
   - palabras_texto_plano
   - palabras_markdown
   - ratio_palabras
   - estado: "ok" | "revisar"
   - motivos_revision: lista explicativa de discrepancias
6. Permite visualizar un resumen en terminal de todos los papers en estado "revisar".
"""

import json
import os
import re
import sys
from pathlib import Path

try:
    import fitz  # PyMuPDF
    import pdfplumber
    import pypdf
except ImportError as err:
    print(f"[ERROR] Dependencia faltante: {err}")
    print("Instálalas ejecutando: pip install -r requirements.txt")
    sys.exit(1)

UMBRAL_RATIO_PALABRAS = 0.70  # Alerta si markdown tiene < 70% de palabras


def contar_tablas_markdown(texto_md):
    """
    Cuenta bloques continuos de tablas Markdown.
    Identifica líneas que inician y terminan con '|' (ignorando espacios).
    Un bloque de tabla válido contiene al menos 2 líneas consecutivas
    (fila encabezado + separador o datos).
    """
    tablas = 0
    en_tabla = False
    lineas_en_bloque = 0

    for linea in texto_md.splitlines():
        l = linea.strip()
        if l.startswith("|") and l.endswith("|") and len(l) >= 2:
            if not en_tabla:
                en_tabla = True
                lineas_en_bloque = 1
            else:
                lineas_en_bloque += 1
        else:
            if en_tabla:
                if lineas_en_bloque >= 2:
                    tablas += 1
                en_tabla = False
                lineas_en_bloque = 0

    if en_tabla and lineas_en_bloque >= 2:
        tablas += 1

    return tablas


def extraer_datos_pypdf(pdf_path):
    """
    Extrae número de páginas y conteo de palabras del texto plano usando pypdf.
    """
    reader = pypdf.PdfReader(str(pdf_path))
    num_paginas = len(reader.pages)
    fragmentos = []

    for pagina in reader.pages:
        try:
            t = pagina.extract_text()
            if t:
                fragmentos.append(t)
        except Exception:
            continue

    texto_completo = " ".join(fragmentos)
    palabras = len(texto_completo.split())
    return num_paginas, palabras


def contar_tablas_pdfplumber(pdf_path):
    """
    Cuenta el total de tablas detectadas en todas las páginas por pdfplumber.
    """
    total_tablas = 0
    try:
        with pdfplumber.open(str(pdf_path)) as pdf:
            for page in pdf.pages:
                try:
                    tablas_pag = page.extract_tables() or []
                    total_tablas += len(tablas_pag)
                except Exception:
                    continue
    except Exception as e:
        print(f"[AVISO] Error al analizar tablas con pdfplumber en {pdf_path.name}: {e}")
    return total_tablas


def contar_imagenes_pdf(pdf_path):
    """
    Cuenta imágenes embebidas detectadas por PyMuPDF en el archivo PDF.
    """
    total_imgs = 0
    try:
        doc = fitz.open(str(pdf_path))
        for page in doc:
            total_imgs += len(page.get_images())
        doc.close()
    except Exception as e:
        print(f"[AVISO] Error al inspeccionar imágenes con PyMuPDF en {pdf_path.name}: {e}")
    return total_imgs


def contar_imagenes_en_disco(dir_imagenes):
    """
    Cuenta los archivos de imagen existentes en salida/<paper_id>/imagenes/.
    """
    if not dir_imagenes.exists():
        return 0
    exts = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tiff"}
    return len([f for f in dir_imagenes.iterdir() if f.is_file() and f.suffix.lower() in exts])


def localizar_pdf_original(paper_id, dir_entrada):
    """
    Busca el archivo PDF original correspondiente al paper_id en descarga/entrada/.
    """
    # 1. Búsqueda directa por nombre exacto
    candidatos = list(dir_entrada.rglob(f"{paper_id}.pdf"))
    if candidatos:
        return candidatos[0]

    # 2. Búsqueda insensible a mayúsculas/minúsculas o coincidencia de stem
    for ruta in dir_entrada.rglob("*.pdf"):
        if ruta.stem.lower() == paper_id.lower():
            return ruta

    return None


def validar_paper(dir_paper, dir_entrada):
    """
    Realiza la validación cruzada completa de un paper procesado.
    Genera y guarda el archivo 'reporte_validacion.json'.
    """
    dir_paper = Path(dir_paper).resolve()
    paper_id = dir_paper.name
    archivo_md = dir_paper / "contenido.md"
    dir_imagenes = dir_paper / "imagenes"
    archivo_reporte = dir_paper / "reporte_validacion.json"

    if not archivo_md.exists():
        return {
            "paper_id": paper_id,
            "estado": "error",
            "motivos_revision": ["No existe el archivo contenido.md generado."],
        }

    # Localizar PDF original
    pdf_path = localizar_pdf_original(paper_id, dir_entrada)
    if not pdf_path or not pdf_path.exists():
        return {
            "paper_id": paper_id,
            "estado": "error",
            "motivos_revision": [f"No se encontró el PDF original en {dir_entrada} para el ID '{paper_id}'."],
        }

    # 1. Análisis con pypdf
    paginas, palabras_plano = extraer_datos_pypdf(pdf_path)

    # 2. Análisis del Markdown generado
    with open(archivo_md, "r", encoding="utf-8", errors="replace") as f:
        contenido_md = f.read()

    palabras_md = len(contenido_md.split())
    ratio_palabras = round(palabras_md / palabras_plano, 3) if palabras_plano > 0 else 1.0

    # 3. Análisis de tablas
    tablas_md = contar_tablas_markdown(contenido_md)
    tablas_plumber = contar_tablas_pdfplumber(pdf_path)

    # 4. Análisis de imágenes
    imgs_pdf = contar_imagenes_pdf(pdf_path)
    imgs_disco = contar_imagenes_en_disco(dir_imagenes)

    # 5. Evaluación de estado y discrepancias
    motivos = []

    if ratio_palabras < UMBRAL_RATIO_PALABRAS:
        porcentaje = ratio_palabras * 100
        motivos.append(
            f"Ratio de palabras bajo ({porcentaje:.1f}% < 70%): posible pérdida de contenido textual."
        )

    if tablas_plumber != tablas_md:
        motivos.append(
            f"Discrepancia en tablas: pdfplumber detectó {tablas_plumber}, pero se encontraron {tablas_md} en Markdown."
        )

    if imgs_pdf != imgs_disco:
        motivos.append(
            f"Discrepancia en imágenes: PyMuPDF detectó {imgs_pdf} en PDF, pero hay {imgs_disco} extraídas en disco."
        )

    estado = "revisar" if motivos else "ok"

    reporte = {
        "paper_id": paper_id,
        "paginas": paginas,
        "tablas_pdfplumber": tablas_plumber,
        "tablas_markdown": tablas_md,
        "imagenes_pdf": imgs_pdf,
        "imagenes_extraidas": imgs_disco,
        "palabras_texto_plano": palabras_plano,
        "palabras_markdown": palabras_md,
        "ratio_palabras": ratio_palabras,
        "estado": estado,
        "motivos_revision": motivos,
    }

    # Guardar reporte JSON
    with open(archivo_reporte, "w", encoding="utf-8") as f_rep:
        json.dump(reporte, f_rep, indent=2, ensure_ascii=False)

    return reporte


def obtener_directorios_papers(dir_salida):
    """
    Obtiene todos los subdirectorios de papers dentro de salida/.
    """
    if not dir_salida.exists():
        return []
    return [p for p in dir_salida.iterdir() if p.is_dir() and (p / "contenido.md").exists()]


def imprimir_tabla_resumen(reportes, solo_revisar=False):
    """
    Imprime en terminal un reporte tabular legible del estado de los papers.
    """
    if solo_revisar:
        filtrados = [r for r in reportes if r.get("estado") == "revisar"]
        titulo = f"PAPERS CON ESTADO 'REVISAR' ({len(filtrados)} de {len(reportes)})"
    else:
        filtrados = reportes
        titulo = f"RESUMEN DE VALIDACIÓN ({len(reportes)} papers)"

    print(f"\n{'=' * 95}")
    print(titulo)
    print(f"{'=' * 95}")

    if not filtrados:
        if solo_revisar:
            print("[OK] ¡Excelente! No hay ningún paper en estado 'revisar'. Todos están OK.")
        else:
            print("[INFO] No hay reportes de validación disponibles.")
        print(f"{'=' * 95}\n")
        return

    # Encabezados
    print(f"{'Paper ID':<28} | {'Págs':<5} | {'Palabras (Txt/MD)':<18} | {'Ratio':<6} | {'Tablas':<8} | {'Imgs':<8} | {'Estado'}")
    print(f"{'-' * 28}-+-{'-' * 5}-+-{'-' * 18}-+-{'-' * 6}-+-{'-' * 8}-+-{'-' * 8}-+-{'-' * 8}")

    for r in filtrados:
        pid = r.get("paper_id", "desconocido")[:27]
        pags = r.get("paginas", 0)
        p_plano = r.get("palabras_texto_plano", 0)
        p_md = r.get("palabras_markdown", 0)
        palabras_str = f"{p_plano}/{p_md}"
        ratio = f"{r.get('ratio_palabras', 0.0):.2f}"
        tablas_str = f"{r.get('tablas_pdfplumber', 0)}/{r.get('tablas_markdown', 0)}"
        imgs_str = f"{r.get('imagenes_pdf', 0)}/{r.get('imagenes_extraidas', 0)}"
        estado = r.get("estado", "?").upper()

        marcador = "[REVISAR]" if estado == "REVISAR" else "  [OK]  "
        print(f"{pid:<28} | {pags:<5} | {palabras_str:<18} | {ratio:<6} | {tablas_str:<8} | {imgs_str:<8} | {marcador}")

    print(f"{'=' * 95}")

    # Si hay papers para revisar, imprimir el detalle de motivos
    revisar_items = [r for r in filtrados if r.get("estado") == "revisar"]
    if revisar_items:
        print("\nDetalle de observaciones para papers a revisar:")
        for r in revisar_items:
            print(f"\n* Paper: {r.get('paper_id')}")
            for motivo in r.get("motivos_revision", []):
                print(f"    - {motivo}")
        print()


def validar_todos(dir_salida, dir_entrada, solo_revisar=False):
    """Valida todos los papers procesados y muestra el resumen."""
    dir_salida, dir_entrada = Path(dir_salida), Path(dir_entrada)
    dirs_paper = obtener_directorios_papers(dir_salida)
    if not dirs_paper:
        print(f"[INFO] No se encontraron carpetas con 'contenido.md' en: {dir_salida}")
        return []

    print(f"Validando {len(dirs_paper)} paper(s) en {dir_salida}...\n")
    reportes = []
    for d in dirs_paper:
        rep = validar_paper(d, dir_entrada)
        reportes.append(rep)

    imprimir_tabla_resumen(reportes, solo_revisar=solo_revisar)
    return reportes
