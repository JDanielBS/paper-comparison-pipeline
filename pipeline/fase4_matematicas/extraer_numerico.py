"""
Extracción numérica genérica (independiente del dominio) para la Fase 4.

1. Localiza TODAS las tablas markdown del paper y descarta las que no parecen numéricas.
2. Una llamada a Azure OpenAI por tabla candidata: devuelve filas numéricas limpias, las
   columnas con unidad, y si la tabla es experimental (descarta índices, referencias, nomenclatura).
3. Guarda <paper_id>/tablas.json + <paper_id>/tablas/tabla_NN.csv (se reutiliza al reanudar).
4. Una llamada por corrida normaliza los nombres de columna de todo el corpus a variables
   canónicas (mapeo_columnas.json), igual que la fase 3 hace con las variables.
5. Para cada par de papers se eligen las dos tablas con más columnas canónicas en común.
"""

import json
import os
import re
import time
from dataclasses import dataclass
from typing import Any, Dict, List
from urllib.parse import urlsplit

import pandas as pd
import requests

from pipeline import config

COLUMNAS_NO_NUMERICAS = {"condicion"}  # etiqueta de fila devuelta por el LLM


class ErrorExtraccionNumerica(Exception):
    """Error durante la extracción o llamada a Azure OpenAI."""


# ----------------------------------------------------------------------
# Llamada genérica a Azure OpenAI (JSON)
# ----------------------------------------------------------------------
def _azure_url() -> str:
    endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT", "")
    partes = urlsplit(endpoint)
    if not partes.scheme or not partes.netloc:
        raise ErrorExtraccionNumerica("AZURE_OPENAI_ENDPOINT no es una URL válida en .env.")
    return (
        f"{partes.scheme}://{partes.netloc}/openai/deployments/{config.AZURE_OPENAI_DEPLOYMENT}"
        f"/chat/completions?api-version={config.AZURE_OPENAI_API_VERSION}"
    )


def _llamar_azure_json(sys_prompt: str, user_msg: str, intentos: int = 3, timeout: int = 180) -> Dict[str, Any]:
    """POST a Azure con response_format json_object; reintenta ante 429 y 5xx."""
    url = _azure_url()
    headers = {"api-key": os.environ.get("AZURE_OPENAI_API_KEY", "")}
    cuerpo = {
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": user_msg},
        ],
    }

    esperas_por_limite = 0
    intento = 0
    while intento < intentos:
        intento += 1
        try:
            resp = requests.post(url, json=cuerpo, headers=headers, timeout=timeout)
        except requests.RequestException:
            if intento == intentos:
                raise
            time.sleep(15)
            continue

        if resp.status_code == 429:
            espera = float(resp.headers.get("retry-after") or 60)
            esperas_por_limite += 1
            if esperas_por_limite > 5 or espera > 300:
                resp.raise_for_status()
            print(f"  [Azure 429] Esperando {espera:.0f}s...")
            time.sleep(espera)
            intento -= 1
            continue
        if resp.status_code == 400 and "json_validate_failed" in resp.text and intento < intentos:
            continue
        if resp.status_code >= 500 and intento < intentos:
            time.sleep(15)
            continue

        if 400 <= resp.status_code < 500:
            try:
                detalle = resp.json().get("error", {}).get("message", resp.text[:300])
            except Exception:
                detalle = resp.text[:300]
            raise ErrorExtraccionNumerica(f"Azure respondió {resp.status_code}: {detalle}")
        resp.raise_for_status()
        raw = resp.json()["choices"][0]["message"]["content"].strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        return json.loads(raw)

    raise RuntimeError("Se agotaron los intentos de llamada a Azure OpenAI.")


# ----------------------------------------------------------------------
# Localización de tablas candidatas
# ----------------------------------------------------------------------
def _es_fila_tabla(linea: str) -> bool:
    s = linea.strip()
    return s.startswith("|") and s.endswith("|")


def _celdas(linea: str) -> List[str]:
    return [c.strip() for c in linea.strip().strip("|").split("|")]


def _es_separador(linea: str) -> bool:
    return all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) or c == "" for c in _celdas(linea))


def localizar_tablas_markdown(contenido_md: str) -> List[Dict[str, Any]]:
    """Bloques de tabla markdown con título previo (si hay) y estadísticas de contenido numérico."""
    lineas = contenido_md.splitlines()
    tablas, i, n = [], 0, len(lineas)

    while i < n:
        if not _es_fila_tabla(lineas[i]):
            i += 1
            continue
        start = i
        while i < n and _es_fila_tabla(lineas[i]):
            i += 1
        bloque = lineas[start:i]

        titulo, k, vistas = None, start - 1, 0
        primera = None
        while k >= 0 and vistas < 5:
            p = lineas[k].strip()
            if p:
                if _es_fila_tabla(p):
                    break
                limpio = re.sub(r"<[^>]+>", "", re.sub(r"[\*_#]", "", p)).strip()
                primera = primera or limpio
                vistas += 1
                if re.search(r"\b(table|tabla)\s*(\d+|[ivxldcm]+)\b", limpio, re.IGNORECASE):
                    titulo = limpio
                    break
            k -= 1
        titulo = titulo or primera or f"Tabla L{start + 1}"

        filas = [_celdas(l) for l in bloque if not _es_separador(l)]
        datos = filas[1:] if len(filas) > 1 else []
        celdas = [c for f in datos for c in f]
        con_digito = sum(1 for c in celdas if re.search(r"\d", c))
        tablas.append({
            "titulo": titulo,
            "markdown": "\n".join(bloque),
            "n_filas": len(datos),
            "n_columnas": max((len(f) for f in filas), default=0),
            "celdas_numericas": con_digito,
            "frac_numerica": con_digito / len(celdas) if celdas else 0.0,
        })

    return tablas


def filtrar_candidatas(tablas: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Descarta tablas pequeñas o casi sin números; se queda con las MAX_TABLAS_POR_PAPER más numéricas."""
    cand = [
        t for t in tablas
        if t["n_filas"] >= config.MIN_FILAS_TABLA
        and t["n_columnas"] >= 2
        and t["frac_numerica"] >= config.MIN_FRAC_NUMERICA
    ]
    cand.sort(key=lambda t: t["celdas_numericas"], reverse=True)
    return cand[: config.MAX_TABLAS_POR_PAPER]


# ----------------------------------------------------------------------
# Extracción de una tabla con el LLM
# ----------------------------------------------------------------------
PROMPT_TABLA = (
    "Eres un extractor de datos numéricos de tablas de papers científicos.\n"
    "Recibes el título y el markdown de UNA tabla. Devuelve ÚNICAMENTE este JSON:\n"
    "{\n"
    '  "titulo": "...",\n'
    '  "es_experimental": true,\n'
    '  "columnas": [{"nombre": "temperatura_entrada_c", "original": "texto de la cabecera", "unidad": "°C"}],\n'
    '  "filas": [{"condicion": "etiqueta breve de la fila", "temperatura_entrada_c": 12.3}]\n'
    "}\n\n"
    "Reglas estrictas:\n"
    "1. es_experimental=true solo si la tabla reporta condiciones de operación o resultados medidos/calculados "
    "(valores de variables físicas, químicas, de proceso, de rendimiento, etc.). Pon false para índices, "
    "referencias bibliográficas, nomenclatura, listas de símbolos, tablas de texto o de autores; en ese caso "
    "devuelve columnas y filas vacías.\n"
    "2. Solo columnas NUMÉRICAS (una por variable). Las columnas de texto no se incluyen, salvo 'condicion' "
    "como etiqueta opcional de fila.\n"
    "3. 'nombre': minúsculas, sin espacios ni tildes, con la unidad al final (ej. 'presion_mpa', 'tiempo_min', "
    "'concentracion_g_l'). La misma variable debe llamarse igual en todas las filas.\n"
    "4. Valores 'media ± desviación' o 'media (desv.)': extrae solo la media como número. Rangos: usa el punto medio "
    "solo si la tabla lo indica; si no, omite el valor (null).\n"
    "5. Celdas combinadas o vacías que repiten el valor de la fila superior: propaga el valor.\n"
    "6. NUNCA inventes valores ni conviertas unidades. Si un valor no es legible como número, usa null.\n"
    "7. Ignora filas que sean subtítulos o notas al pie."
)


def extraer_tabla_con_azure(titulo_tabla: str, tabla_markdown: str) -> Dict[str, Any]:
    user_msg = f"Título de la tabla:\n{titulo_tabla}\n\nTabla Markdown:\n{tabla_markdown}"
    return _llamar_azure_json(PROMPT_TABLA, user_msg)


def _a_dataframe(resultado: Dict[str, Any]) -> pd.DataFrame:
    """Filas del LLM a DataFrame; solo columnas declaradas, numéricas y con algún valor."""
    columnas = [c.get("nombre") for c in resultado.get("columnas", []) if c.get("nombre")]
    df = pd.DataFrame(resultado.get("filas", []))
    if df.empty or not columnas:
        return pd.DataFrame()
    cols = [c for c in columnas if c in df.columns and c not in COLUMNAS_NO_NUMERICAS]
    df = df[cols].apply(pd.to_numeric, errors="coerce")
    df = df.loc[:, ~df.columns.duplicated()]
    return df.dropna(axis=1, how="all").dropna(axis=0, how="all")


@dataclass
class TablaNumerica:
    indice: int
    titulo: str
    df: pd.DataFrame          # columnas con nombres del LLM (sin canonizar)
    columnas: List[Dict[str, str]]


def extraer_tablas_paper(paper_id: str, ruta_md, dir_salida_paper, forzar: bool = False) -> List[TablaNumerica]:
    """
    Extrae las tablas numéricas del paper y las guarda en <dir_salida_paper>/ (tablas.json + tablas/*.csv).
    Se reutiliza lo ya extraído salvo `forzar` o si hubo errores de llamada en la ejecución anterior.
    """
    dir_salida_paper = str(dir_salida_paper)
    ruta_idx = os.path.join(dir_salida_paper, "tablas.json")

    if os.path.exists(ruta_idx) and not forzar:
        with open(ruta_idx, "r", encoding="utf-8") as f:
            idx = json.load(f)
        if not idx.get("errores"):
            print(f"  -> Usando tablas ya extraídas para [{paper_id}] ({len(idx['tablas'])} tablas)")
            return [
                TablaNumerica(t["indice"], t["titulo"],
                              pd.read_csv(os.path.join(dir_salida_paper, "tablas", t["archivo"])), t["columnas"])
                for t in idx["tablas"]
            ]

    ruta_md = str(ruta_md)
    if not os.path.exists(ruta_md):
        raise FileNotFoundError(f"No existe {ruta_md}")
    with open(ruta_md, "r", encoding="utf-8") as f:
        contenido = f.read()

    todas = localizar_tablas_markdown(contenido)
    candidatas = filtrar_candidatas(todas)
    print(f"  -> [{paper_id}] {len(todas)} tablas en el markdown, {len(candidatas)} candidatas numéricas")

    os.makedirs(os.path.join(dir_salida_paper, "tablas"), exist_ok=True)
    tablas, errores, descartadas = [], [], []

    for cand in candidatas:
        titulo = cand["titulo"]
        try:
            res = extraer_tabla_con_azure(titulo, cand["markdown"])
        except Exception as e:
            errores.append({"titulo": titulo, "error": str(e)})
            print(f"     ! error en '{titulo[:50]}': {e}")
            continue

        df = _a_dataframe(res) if res.get("es_experimental") else pd.DataFrame()
        if df.empty:
            descartadas.append(titulo)
            continue

        idx_t = len(tablas) + 1
        archivo = f"tabla_{idx_t:02d}.csv"
        df.to_csv(os.path.join(dir_salida_paper, "tablas", archivo), index=False, encoding="utf-8")
        cols = [c for c in res.get("columnas", []) if c.get("nombre") in df.columns]
        tablas.append(TablaNumerica(idx_t, res.get("titulo") or titulo, df, cols))
        print(f"     + '{titulo[:50]}': {len(df)} filas, {len(df.columns)} variables")

    with open(ruta_idx, "w", encoding="utf-8") as f:
        json.dump({
            "paper_id": paper_id,
            "tablas": [{"indice": t.indice, "titulo": t.titulo, "archivo": f"tabla_{t.indice:02d}.csv",
                        "n_filas": len(t.df), "columnas": t.columnas} for t in tablas],
            "descartadas": descartadas,
            "errores": errores,
        }, f, indent=2, ensure_ascii=False)

    return tablas


# ----------------------------------------------------------------------
# Normalización de nombres de columna (todo el corpus)
# ----------------------------------------------------------------------
PROMPT_MAPEO = (
    "Eres un experto en nomenclatura científica y de ingeniería.\n"
    "Recibes columnas numéricas extraídas de tablas de varios papers: nombre, texto original de la cabecera, unidad "
    "y título de la tabla. Usa el título para interpretar cabeceras abreviadas (ej. 'Ti', 'T1').\n"
    "Agrupa en un vocabulario canónico las columnas que miden LA MISMA magnitud en LA MISMA unidad.\n\n"
    "Reglas:\n"
    "1. Mismo concepto físico y misma unidad -> mismo valor canónico (snake_case, minúsculas, sin tildes, unidad al final).\n"
    "2. Misma magnitud pero unidad distinta (ej. °C vs K, MPa vs bar) -> canónicos DISTINTOS; no conviertas.\n"
    "3. Magnitudes distintas aunque se parezcan (ej. temperatura en un punto A vs punto B del equipo, "
    "diámetro medio vs diámetro máximo) -> canónicos DISTINTOS.\n"
    "4. Todas las columnas recibidas deben aparecer como clave del mapeo.\n"
    '5. Devuelve ÚNICAMENTE un JSON con esta forma: {"mapeo": {"nombre_columna": "variable_canonica"}}'
)


def obtener_mapeo_columnas(
    tablas_por_paper: Dict[str, List[TablaNumerica]], ruta_mapeo, forzar: bool = False
) -> Dict[str, str]:
    """{nombre_columna: variable_canonica}, cacheado en ruta_mapeo; se regenera si faltan columnas."""
    info: Dict[str, Dict[str, str]] = {}
    for tablas in tablas_por_paper.values():
        for t in tablas:
            for c in t.columnas:
                info.setdefault(c["nombre"], {"nombre": c["nombre"], "original": c.get("original", ""),
                                              "unidad": c.get("unidad", ""), "tabla": t.titulo[:120]})
    nombres = sorted(info)
    if not nombres:
        return {}

    if os.path.exists(ruta_mapeo) and not forzar:
        with open(ruta_mapeo, "r", encoding="utf-8") as f:
            previo = json.load(f)
        if all(n in previo for n in nombres):
            return previo

    print(f"  -> Normalizando {len(nombres)} nombres de columna con Azure OpenAI...")
    res = _llamar_azure_json(PROMPT_MAPEO, json.dumps([info[n] for n in nombres], ensure_ascii=False, indent=1))
    mapeo = res.get("mapeo", res)
    completo = {}
    for n in nombres:
        canon = mapeo.get(n)
        if not canon:
            canon = next((v for k, v in mapeo.items() if k.strip().lower() == n.lower()), None)
        completo[n] = (canon or n).strip()

    with open(ruta_mapeo, "w", encoding="utf-8") as f:
        json.dump(completo, f, indent=2, ensure_ascii=False)
    return completo


def canonizar(tabla: TablaNumerica, mapeo: Dict[str, str]) -> pd.DataFrame:
    """DataFrame de la tabla con columnas canónicas (si dos columnas colapsan, se queda la primera)."""
    df = tabla.df.rename(columns=lambda c: mapeo.get(c, c))
    return df.loc[:, ~df.columns.duplicated()]


# ----------------------------------------------------------------------
# Alineación de un par de papers
# ----------------------------------------------------------------------
@dataclass
class Alineacion:
    df1: pd.DataFrame
    df2: pd.DataFrame
    columnas: List[str]
    tabla1: TablaNumerica
    tabla2: TablaNumerica
    alternativas: List[Dict[str, Any]]  # otras combinaciones de tablas comparables (no usadas)


def alinear_pares_tablas(
    tablas1: List[TablaNumerica], tablas2: List[TablaNumerica], mapeo: Dict[str, str]
) -> Alineacion:
    """
    Prueba todas las combinaciones (tabla de P1, tabla de P2) y elige la que comparte más
    columnas canónicas con >= MIN_FILAS_TABLA filas completas en cada lado.
    Desempate: más filas (el lado con menos filas manda). Las demás combinaciones quedan como `alternativas`.
    """
    candidatos = []

    for t1 in tablas1:
        c1 = canonizar(t1, mapeo)
        for t2 in tablas2:
            c2 = canonizar(t2, mapeo)
            comunes = sorted(set(c1.columns) & set(c2.columns))
            if len(comunes) < config.MIN_COLUMNAS_COMUNES:
                continue
            a, b = c1[comunes].dropna(), c2[comunes].dropna()
            if len(a) < config.MIN_FILAS_TABLA or len(b) < config.MIN_FILAS_TABLA:
                continue
            candidatos.append(((len(comunes), min(len(a), len(b))),
                               a.reset_index(drop=True), b.reset_index(drop=True), comunes, t1, t2))

    if not candidatos:
        raise ValueError(
            f"Ninguna combinación de tablas comparte >= {config.MIN_COLUMNAS_COMUNES} variables canónicas "
            f"con >= {config.MIN_FILAS_TABLA} filas completas."
        )
    candidatos.sort(key=lambda c: c[0], reverse=True)
    _, a, b, comunes, t1, t2 = candidatos[0]
    alternativas = [
        {"tabla_paper_1": c[4].titulo, "tabla_paper_2": c[5].titulo, "variables_comunes": c[3], "filas": c[0][1]}
        for c in candidatos[1:6]
    ]
    return Alineacion(a, b, comunes, t1, t2, alternativas)
