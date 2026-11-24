"""
Cálculo de similitud coseno de los papers a partir de los embeddings de motivacion_autor.

Parte B de la Fase 3:
1. Usa Google AI Studio y el modelo "gemini-embedding-2" vía el SDK google-genai.
2. Lee la API key desde LLM_API_KEY (configurada en el archivo .env).
3. Genera el vector de embedding para cada campo motivacion_autor.
4. Calcula la similitud coseno (A·B) / (||A|| × ||B||) para cada par de papers.
"""

import os
from typing import Any, Dict, List, Tuple

import numpy as np
from google import genai

import json

from pipeline import config


def obtener_cliente_genai() -> genai.Client:
    """Inicializa el cliente de Google GenAI usando la clave LLM_API_KEY."""
    api_key = os.environ.get("LLM_API_KEY", "")
    if not api_key:
        raise ValueError("No se encontró LLM_API_KEY en el entorno. Revisa el .env en la raíz del proyecto.")
    return genai.Client(api_key=api_key)


def generar_embeddings_motivacion(
    papers: Dict[str, Dict[str, Any]],
    ruta_cache=None
) -> Dict[str, List[float]]:
    """
    Genera el embedding gemini-embedding-2 de motivacion_autor por paper.
    Con `ruta_cache` reutiliza/guarda embeddings.json (se recalcula si el texto cambió).
    """
    cache = {}
    if ruta_cache and os.path.exists(ruta_cache):
        with open(ruta_cache, "r", encoding="utf-8") as f:
            cache = json.load(f)

    client = None
    embeddings = {}

    for pid in sorted(papers.keys()):
        motivacion = (papers[pid].get("motivacion_autor") or "").strip()
        if not motivacion:
            # Sin motivación explícita: texto de fallback mínimo
            motivacion = f"Investigación sobre lácteos: {pid}"

        previo = cache.get(pid)
        if previo and previo.get("texto") == motivacion:
            embeddings[pid] = previo["vector"]
            continue

        client = client or obtener_cliente_genai()
        print(f"  -> Generando embedding con {config.GEMINI_EMBEDDING_MODEL} para [{pid}]...")
        resp = client.models.embed_content(
            model=config.GEMINI_EMBEDDING_MODEL,
            contents=motivacion,
        )
        vector = list(resp.embeddings[0].values)
        embeddings[pid] = vector
        cache[pid] = {"texto": motivacion, "vector": vector}

    if ruta_cache:
        with open(ruta_cache, "w", encoding="utf-8") as f:
            json.dump(cache, f)

    return embeddings


def similitud_coseno(vec_a: List[float], vec_b: List[float]) -> float:
    """Calcula la similitud coseno entre dos vectores numéricos: (A·B) / (||A|| × ||B||)."""
    a = np.array(vec_a, dtype=np.float64)
    b = np.array(vec_b, dtype=np.float64)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)

    if norm_a == 0 or norm_b == 0:
        return 0.0

    cos = np.dot(a, b) / (norm_a * norm_b)
    # Acotar a [-1.0, 1.0] para evitar anomalías numéricas leves
    return float(np.clip(cos, -1.0, 1.0))


def calcular_coseno_papers(
    papers: Dict[str, Dict[str, Any]],
    ruta_cache=None
) -> Tuple[List[str], Dict[Tuple[str, str], float], Dict[str, List[float]]]:
    """
    Calcula la matriz simétrica de similitud coseno para todos los pares de papers.

    Devuelve:
    - lista de paper_ids
    - pares_coseno: {(p1, p2): float}
    - embeddings: {paper_id: list[float]}
    """
    paper_ids = sorted(papers.keys())

    embeddings = generar_embeddings_motivacion(papers, ruta_cache)

    pares_coseno = {}
    for p1 in paper_ids:
        vec_1 = embeddings[p1]
        for p2 in paper_ids:
            if p1 == p2:
                pares_coseno[(p1, p2)] = 1.0
            else:
                vec_2 = embeddings[p2]
                sim = similitud_coseno(vec_1, vec_2)
                pares_coseno[(p1, p2)] = round(sim, 4)

    return paper_ids, pares_coseno, embeddings

