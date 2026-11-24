"""
Cálculo de similitud de Jaccard sobre variables normalizadas de los papers.

Parte A de la Fase 3:
1. Carga los archivos intencion.json de la fase 2 de la corrida.
2. Extrae la lista única de variables_mencionadas.
3. Normaliza las variables a un vocabulario controlado mediante UNA sola llamada a Azure OpenAI.
4. Guarda el mapeo en fase3_similitud/mapeo_variables.json.
5. Calcula el índice de Jaccard (|A ∩ B| / |A ∪ B|) para cada par de papers y registra
   las variables canónicas solapadas.
"""

import json
import os
import time
from urllib.parse import urlsplit
from typing import Any, Dict, List, Set, Tuple

import requests

from pipeline import config


class ErrorAzure(Exception):
    """Error fatal en la comunicación con Azure OpenAI."""


def cargar_intenciones(corrida) -> Dict[str, Dict[str, Any]]:
    """
    Carga los intencion.json de la fase 2 de la corrida.
    Devuelve {paper_id: datos_intencion}; la clave es el nombre de carpeta.
    """
    papers = {}
    for pid, ruta in corrida.papers_con_archivo(2, "intencion.json").items():
        with open(ruta, "r", encoding="utf-8") as f:
            papers[pid] = json.load(f)

    if not papers:
        raise ValueError("No se encontraron intencion.json de la fase 2 en esta corrida.")

    return papers


def _azure_url() -> str:
    """Construye la URL para Azure OpenAI."""
    endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT", "")
    partes = urlsplit(endpoint)
    if not partes.scheme or not partes.netloc:
        raise ErrorAzure("AZURE_OPENAI_ENDPOINT no es una URL válida. Revisa el archivo .env.")
    return (
        f"{partes.scheme}://{partes.netloc}/openai/deployments/{config.AZURE_OPENAI_DEPLOYMENT}"
        f"/chat/completions?api-version={config.AZURE_OPENAI_API_VERSION}"
    )


def normalizar_variables_llm(variables_unicas: List[str], intentos: int = 3) -> Dict[str, str]:
    """
    Envía todas las variables únicas a Azure OpenAI en una única llamada para agrupar
    sinónimos y variantes terminológicas en un vocabulario controlado representativo.
    Devuelve un diccionario {variable_original: variable_canonica}.
    """
    url = _azure_url()
    headers = {"api-key": os.environ.get("AZURE_OPENAI_API_KEY", "")}

    system_prompt = (
        "Eres un ontólogo experto en ingeniería de alimentos y tecnología láctea.\n"
        "Se te presenta una lista de variables y parámetros extraídos de papers científicos sobre lácteos.\n"
        "Tu objetivo es normalizar y agrupar sinónimos, variantes de redacción o equivalencias funcionales "
        "en un vocabulario controlado de variables canónicas (en español, técnicas y estandarizadas).\n\n"
        "Reglas obligatorias:\n"
        "1. Variables que miden o describen el mismo concepto deben mapearse al MISMO valor canónico.\n"
        "   Ejemplos:\n"
        "   - 'presión de homogeneización' y 'presión' -> 'presión de homogeneización'\n"
        "   - 'tamaño de glóbulos de grasa de leche', 'distribución de tamaño de glóbulos', 'diámetro medio de partículas' "
        "-> 'tamaño y distribución de glóbulos grasos'\n"
        "   - 'vida útil microbiana', 'recuentos totales', 'reducción microbiana' -> 'carga y reducción microbiana'\n"
        "   - 'tiempo de aplicación', 'tiempo de residencia', 'tiempo de retención' -> 'tiempo de tratamiento'\n"
        "2. Todas y cada una de las variables originales enviadas deben aparecer como clave en el objeto 'mapeo'.\n"
        "3. No omitas ninguna variable original.\n"
        "4. Devuelve ÚNICAMENTE un JSON con el formato exacto:\n"
        "{\n"
        '  "mapeo": {\n'
        '    "variable_original_1": "variable_canonica_A",\n'
        '    "variable_original_2": "variable_canonica_A"\n'
        "  }\n"
        "}"
    )

    user_message = (
        f"A continuación tienes la lista completa de {len(variables_unicas)} variables originales a normalizar:\n"
        + json.dumps(variables_unicas, ensure_ascii=False, indent=2)
    )

    cuerpo = {
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
    }

    esperas_por_limite = 0
    intento = 0
    while intento < intentos:
        intento += 1
        try:
            resp = requests.post(url, json=cuerpo, headers=headers, timeout=300)
        except requests.RequestException:
            if intento == intentos:
                raise
            time.sleep(15)
            continue

        if resp.status_code == 404:
            raise ErrorAzure(f"404 en {url}. Revisa el deployment y endpoint en .env y pipeline/config.py.")
        if resp.status_code == 429:
            espera = float(resp.headers.get("retry-after") or 60)
            if espera > 300:
                raise ErrorAzure(f"Límite de cuota excedido (espera requerida: {espera}s).")
            esperas_por_limite += 1
            if esperas_por_limite > 5:
                resp.raise_for_status()
            print(f"  [Azure 429] Límite por minuto alcanzado; esperando {espera:.0f}s...")
            time.sleep(espera)
            intento -= 1
            continue
        if resp.status_code == 400 and "json_validate_failed" in resp.text:
            if intento == intentos:
                raise ValueError("El modelo devolvió un JSON inválido.")
            continue
        if 400 <= resp.status_code < 500:
            try:
                detalle = resp.json().get("error", {}).get("message", resp.text[:300])
            except Exception:
                detalle = resp.text[:300]
            raise ErrorAzure(f"Error {resp.status_code} de Azure: {detalle}")
        if resp.status_code >= 500 and intento < intentos:
            time.sleep(15)
            continue

        resp.raise_for_status()
        contenido = resp.json()["choices"][0]["message"]["content"].strip()
        if contenido.startswith("```"):
            contenido = contenido.split("\n", 1)[1].rsplit("```", 1)[0].strip()

        datos_llm = json.loads(contenido)
        mapeo = datos_llm.get("mapeo", datos_llm)

        # Garantizar que todas las variables originales tengan asignación canónica
        mapeo_completo = {}
        for var in variables_unicas:
            canonica = mapeo.get(var)
            if not canonica:
                # Búsqueda insensible a mayúsculas/espacios si la key difiere levemente
                for k, v in mapeo.items():
                    if k.strip().lower() == var.strip().lower():
                        canonica = v
                        break
            mapeo_completo[var] = canonica.strip() if canonica else var.strip()

        return mapeo_completo

    raise RuntimeError("Se agotaron los intentos de normalización con Azure OpenAI.")


def obtener_o_generar_mapeo(
    variables_unicas: List[str],
    dir_fase3,
    forzar: bool = False
) -> Dict[str, str]:
    """
    Carga <dir_fase3>/mapeo_variables.json si existe y cubre todas las variables.
    Si no, invoca a Azure OpenAI y lo guarda en disco.
    """
    os.makedirs(dir_fase3, exist_ok=True)
    ruta_mapeo = os.path.join(dir_fase3, "mapeo_variables.json")

    if os.path.exists(ruta_mapeo) and not forzar:
        with open(ruta_mapeo, "r", encoding="utf-8") as f:
            mapeo_existente = json.load(f)
        # Verificar si contiene todas las variables actuales
        if all(v in mapeo_existente for v in variables_unicas):
            return mapeo_existente

    print("  -> Solicitando normalización ontológica de variables a Azure OpenAI...")
    mapeo = normalizar_variables_llm(variables_unicas)

    with open(ruta_mapeo, "w", encoding="utf-8") as f:
        json.dump(mapeo, f, indent=2, ensure_ascii=False)
    print(f"  -> Mapeo guardado en: {ruta_mapeo}")

    return mapeo


def calcular_jaccard_papers(
    papers: Dict[str, Dict[str, Any]],
    dir_fase3,
    forzar_mapeo: bool = False
) -> Tuple[List[str], Dict[Tuple[str, str], Dict[str, Any]], Dict[str, Set[str]]]:
    """
    Calcula la matriz y los pares de similitud de Jaccard:
    1. Agrupa todas las variables mencionadas en los papers.
    2. Obtiene el vocabulario controlado canónico.
    3. Transforma las variables de cada paper a un set canónico.
    4. Computa |A ∩ B| / |A ∪ B| y extrae variables solapadas.

    Devuelve:
    - lista de paper_ids ordenados
    - pares_info: {(p1, p2): {"jaccard": float, "solapadas": list[str], ...}}
    - paper_vars_canonicas: {paper_id: set_variables_canonicas}
    """
    paper_ids = sorted(papers.keys())

    # 1. Deduplicar todas las variables
    todas_vars_set = set()
    for pid in paper_ids:
        vars_paper = papers[pid].get("variables_mencionadas", [])
        todas_vars_set.update(v.strip() for v in vars_paper if v and v.strip())
    todas_vars = sorted(list(todas_vars_set))

    # 2. Normalizar con el LLM
    mapeo = obtener_o_generar_mapeo(todas_vars, dir_fase3, forzar=forzar_mapeo)

    # 3. Aplicar mapeo a cada paper
    paper_vars_canonicas: Dict[str, Set[str]] = {}
    for pid in paper_ids:
        vars_raw = papers[pid].get("variables_mencionadas", [])
        set_canonicas = set()
        for v in vars_raw:
            v_clean = v.strip()
            if v_clean:
                set_canonicas.add(mapeo.get(v_clean, v_clean))
        paper_vars_canonicas[pid] = set_canonicas

    # 4. Calcular similitud de Jaccard por pares
    pares_info = {}
    for i, p1 in enumerate(paper_ids):
        set_1 = paper_vars_canonicas[p1]
        for j, p2 in enumerate(paper_ids):
            set_2 = paper_vars_canonicas[p2]
            if p1 == p2:
                pares_info[(p1, p2)] = {
                    "jaccard": 1.0,
                    "solapadas": sorted(list(set_1)),
                    "total_solapadas": len(set_1),
                    "tamano_union": len(set_1),
                }
            else:
                interseccion = set_1.intersection(set_2)
                union = set_1.union(set_2)
                coef_jaccard = len(interseccion) / len(union) if union else 0.0
                pares_info[(p1, p2)] = {
                    "jaccard": round(coef_jaccard, 4),
                    "solapadas": sorted(list(interseccion)),
                    "total_solapadas": len(interseccion),
                    "tamano_union": len(union),
                }

    return paper_ids, pares_info, paper_vars_canonicas

