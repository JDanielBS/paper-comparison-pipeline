"""
Extractor de secciones permitidas para la Fase 2 (Extracción de intención del autor).

Basado en la metodología de Argumentative Zoning y las directrices del asesor del proyecto:
Únicamente se extraen y permiten 4 secciones de cada paper:
1. Abstract completo.
2. Último párrafo de la introducción (donde el autor expresa el objetivo/intención).
3. Conclusiones.
4. Títulos de tablas y encabezados de columnas (NUNCA el contenido numérico).

Si alguna sección no está presente, su valor queda en None o lista vacía [].
"""

import os
import re
from typing import Any, Dict, List, Optional, Tuple


def _normalizar_linea_encabezado(linea: str) -> Tuple[str, str]:
    """
    Limpia caracteres de formato markdown (#, *, _, etc.) y produce dos versiones:
    1. limpia: sin formato markdown.
    2. compacta: une letras espaciadas (ej. 'A B S T R A C T' -> 'ABSTRACT').
    """
    s = linea.strip()
    # Eliminar marcadores '#' de encabezados
    s_limpia = re.sub(r'^[#\s]+', '', s)
    # Eliminar negritas, cursivas, links markdown o etiquetas html simples
    s_limpia = re.sub(r'[\*_]+', '', s_limpia).strip()
    s_limpia = re.sub(r'<[^>]+>', '', s_limpia).strip()
    # Unir secuencias de letras aisladas separadas por espacio simple ('a b s t r a c t' -> 'abstract')
    s_compacta = re.sub(r'(?<=[a-zA-Z])\s+(?=[a-zA-Z])', '', s_limpia)
    return s_limpia, s_compacta


def identificar_encabezados(lineas: List[str]) -> List[Tuple[int, str, str]]:
    """
    Detecta líneas que actúan como encabezados estructurales en el markdown.
    Devuelve lista de tuplas: (indice_linea, tipo_seccion, texto_limpio)
    donde tipo_seccion es 'abstract', 'intro', 'conclusion' u 'otro'.
    """
    encabezados = []
    
    patron_secciones_clave = re.compile(
        r'\b(abstract|resumen|introduction|introduccion|introducción|'
        r'conclusions?|conclusiones?|references|referencias|'
        r'materials?\s+and\s+methods?|materiales?\s+y\s+métodos?|'
        r'results?\s+and\s+discussion|resultados?\s+y\s+discusión)\b',
        re.IGNORECASE
    )

    for i, line in enumerate(lineas):
        s = line.strip()
        if not s or s.startswith('|'):
            continue

        es_encabezado = False
        if s.startswith('#'):
            es_encabezado = True
        else:
            # Si no empieza con '#', verificar si es una línea corta destacada de sección
            s_limpia, s_compacta = _normalizar_linea_encabezado(s)
            if len(s_limpia) < 60 and patron_secciones_clave.search(s_compacta):
                es_encabezado = True

        if es_encabezado:
            s_limpia, s_compacta = _normalizar_linea_encabezado(s)
            tipo = "otro"
            if re.search(r'\b(abstract|resumen)\b', s_compacta, re.IGNORECASE):
                tipo = "abstract"
            elif re.search(r'\b(introduction|introduccion|introducción)\b', s_compacta, re.IGNORECASE):
                tipo = "intro"
            elif re.search(r'\b(conclusions?|conclusiones?)\b', s_compacta, re.IGNORECASE):
                tipo = "conclusion"

            encabezados.append((i, tipo, s_limpia))

    return encabezados


def _es_parrafo_valido(parrafo: str) -> bool:
    """Verifica si un bloque es un párrafo de texto real (no solo imagen, línea vacía o número de página)."""
    p = parrafo.strip()
    if not p:
        return False
    if p.startswith('![]('):
        return False
    # Si es solo un número aislado (número de página)
    if re.fullmatch(r'\d+', p):
        return False
    # Párrafo con al menos unas palabras
    return len(p.split()) >= 5


def extraer_tablas_y_encabezados(lineas: List[str]) -> Tuple[List[Dict[str, Any]], str]:
    """
    Localiza cada bloque de tabla markdown (líneas entre '|') y extrae:
    - La línea de encabezado (primera fila de la tabla).
    - Cualquier título tipo 'Table N: ...' / 'Tabla N: ...' inmediatamente antes o después.
    NUNCA extrae filas de datos numéricos.
    """
    tablas = []
    i = 0
    n = len(lines := lineas)

    while i < n:
        line = lines[i].strip()
        if line.startswith('|') and line.endswith('|'):
            start = i
            while i < n and lines[i].strip().startswith('|') and lines[i].strip().endswith('|'):
                i += 1
            end = i

            # Primera fila: encabezado de columnas de la tabla
            fila_encabezado = lines[start].strip()

            # Buscar título antes de la tabla (hasta 5 líneas no vacías hacia atrás)
            titulo = None
            k = start - 1
            lineas_previas = []
            while k >= 0 and len(lineas_previas) < 5:
                prev = lines[k].strip()
                if prev:
                    # Detener si topa con otra tabla
                    if prev.startswith('|') and prev.endswith('|'):
                        break
                    lineas_previas.append((k, prev))
                k -= 1

            for idx_prev, texto_prev in lineas_previas:
                clean_prev = re.sub(r'[\*_#]', '', texto_prev).strip()
                clean_prev = re.sub(r'<[^>]+>', '', clean_prev).strip()
                if re.search(r'\b(table|tabla)\s*(\d+|[ivxldcm]+)\b', clean_prev, re.IGNORECASE):
                    # Encontró línea 'Table N'
                    idx_in_list = [item[0] for item in lineas_previas].index(idx_prev)
                    partes = [clean_prev]
                    if idx_in_list > 0:
                        # Si había una línea descriptiva inmediatamente antes de la tabla
                        desc = re.sub(r'[\*_#]', '', lineas_previas[idx_in_list - 1][1]).strip()
                        desc = re.sub(r'<[^>]+>', '', desc).strip()
                        partes.append(desc)
                    titulo = " - ".join(partes)
                    break

            # Si no encontró antes, buscar inmediatamente después (hasta 3 líneas no vacías)
            if not titulo:
                k = end
                lineas_posteriores = []
                while k < n and len(lineas_posteriores) < 3:
                    post = lines[k].strip()
                    if post:
                        if post.startswith('|') and post.endswith('|'):
                            break
                        lineas_posteriores.append(post)
                    k += 1

                for texto_post in lineas_posteriores:
                    clean_post = re.sub(r'[\*_#]', '', texto_post).strip()
                    clean_post = re.sub(r'<[^>]+>', '', clean_post).strip()
                    if re.search(r'\b(table|tabla)\s*(\d+|[ivxldcm]+)\b', clean_post, re.IGNORECASE):
                        titulo = clean_post
                        break

            # Formato descriptivo
            nombre_tabla = titulo or "Tabla (sin título explícito)"
            tablas.append({
                "titulo": titulo,
                "encabezados": fila_encabezado,
                "resumen": f"{nombre_tabla}\n  Columnas: {fila_encabezado}"
            })
        else:
            i += 1

    # Texto consolidado para inyectar en el prompt
    if tablas:
        texto_tablas = "\n\n".join(f"- {t['resumen']}" for t in tablas)
    else:
        texto_tablas = ""

    return tablas, texto_tablas


def extraer_secciones(contenido_md: str) -> Dict[str, Any]:
    """
    Extrae las 4 secciones permitidas desde el texto markdown de un paper:
    - abstract: texto completo del abstract o None.
    - ultimo_parrafo_intro: último bloque de la introducción o None.
    - conclusiones: texto completo de las conclusiones o None.
    - titulos_tablas: lista de diccionarios con título y encabezados de cada tabla.
    - titulos_tablas_texto: texto formateado listo para inyectar en el prompt.

    No utiliza ninguna otra sección del paper como respaldo.
    """
    lineas = contenido_md.splitlines()
    encabezados = identificar_encabezados(lineas)

    # 1. Abstract
    abstract = None
    idx_abs = next((i for i, (_, t, _) in enumerate(encabezados) if t == "abstract"), None)
    if idx_abs is not None:
        start_line = encabezados[idx_abs][0] + 1
        end_line = encabezados[idx_abs + 1][0] if idx_abs + 1 < len(encabezados) else len(lineas)
        texto = "\n".join(lineas[start_line:end_line]).strip()
        if texto:
            abstract = texto

    # 2. Último párrafo de la introducción
    ultimo_parrafo_intro = None
    idx_intro = next((i for i, (_, t, _) in enumerate(encabezados) if t == "intro"), None)
    if idx_intro is not None:
        start_line = encabezados[idx_intro][0] + 1
        end_line = encabezados[idx_intro + 1][0] if idx_intro + 1 < len(encabezados) else len(lineas)
        texto_intro = "\n".join(lineas[start_line:end_line]).strip()
        bloques = [b.strip() for b in re.split(r'\n\s*\n', texto_intro) if b.strip()]
        parrafos_validos = [b for b in bloques if _es_parrafo_valido(b)]
        if parrafos_validos:
            ultimo_parrafo_intro = parrafos_validos[-1]

    # 3. Conclusiones
    conclusiones = None
    idx_conc = next((i for i, (_, t, _) in enumerate(encabezados) if t == "conclusion"), None)
    if idx_conc is not None:
        start_line = encabezados[idx_conc][0] + 1
        end_line = encabezados[idx_conc + 1][0] if idx_conc + 1 < len(encabezados) else len(lineas)
        texto = "\n".join(lineas[start_line:end_line]).strip()
        if texto:
            conclusiones = texto

    # 4. Títulos de tablas y encabezados de columna
    tablas_info, tablas_texto = extraer_tablas_y_encabezados(lineas)

    # Lista simple de títulos para el diccionario
    titulos_lista = [t["titulo"] for t in tablas_info if t["titulo"]]

    return {
        "abstract": abstract,
        "ultimo_parrafo_intro": ultimo_parrafo_intro,
        "conclusiones": conclusiones,
        "tablas": tablas_info,
        "titulos_tablas": titulos_lista,
        "titulos_tablas_texto": tablas_texto,
    }


def extraer_secciones_desde_archivo(ruta_md: str) -> Dict[str, Any]:
    """Carga un archivo contenido.md y extrae sus 4 secciones."""
    with open(ruta_md, "r", encoding="utf-8") as f:
        contenido = f.read()
    return extraer_secciones(contenido)

