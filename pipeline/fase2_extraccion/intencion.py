"""
Llamada al LLM (Azure OpenAI GPT-5.5) para extraer la intención del autor y
vector de atributos de un paper según la metodología de Argumentative Zoning.

Sigue rigurosamente las especificaciones de Prompt_Extraccion_Intencion_Autor.md:
- Procesa UN paper por llamada.
- Inyecta únicamente las 4 secciones permitidas en el system prompt.
- Valida la respuesta contra el esquema estricto JSON.
"""

import json
import os
import re
import time
from urllib.parse import urlsplit
from typing import Any, Dict, List, Optional, Tuple

import requests
from pydantic import BaseModel, Field, ValidationError

from pipeline import config
from pipeline.fase2_extraccion.secciones import extraer_secciones, extraer_secciones_desde_archivo

# System prompt literal extraído de Prompt_Extraccion_Intencion_Autor.md
PROMPT_SISTEMA_TEMPLATE = """Eres un extractor de metadatos de papers científicos sobre procesamiento de alimentos (leche entera, café y subproductos). Tu única fuente de información son estas 4 secciones del paper, nada más:

1. Abstract completo.
2. Último párrafo de la introducción (ahí el autor suele decir qué va a hacer).
3. Conclusiones.
4. Títulos de las tablas y encabezados de columnas (no el contenido numérico, no las gráficas).

Reglas estrictas, no las rompas:
- No extraigas valores numéricos.
- No interpretes ni juzgues si una variable es relevante para el proceso.
- No uses ninguna otra parte del paper además de las 4 secciones listadas arriba.
- Si el abstract no deja clara la motivación del autor, complétala cruzando contra las conclusiones. No inventes nada que no esté en el texto.
- Si una sección no existe en el documento que te paso, deja el campo vacío (null o []), no infieras.

Devuelve únicamente este JSON, sin texto adicional:

{
  "paper_id": "string (nombre de archivo o DOI)",
  "motivacion_autor": "una frase, basada en último párrafo de intro + cruce con conclusiones si aplica",
  "matriz_alimenticia": "p.ej. leche entera, leche descremada, café",
  "process_stage": "etapa del proceso mencionada (p.ej. pasteurización, homogeneización, secado)",
  "variables_mencionadas": ["nombre_variable_1", "nombre_variable_2"],
  "titulos_tablas": ["título tabla 1", "título tabla 2"],
  "fuente_intencion": "abstract | ultimo_parrafo_intro | cruce_abstract_conclusiones"
}

Secciones del paper:

ABSTRACT:
{{abstract}}

ÚLTIMO PÁRRAFO DE LA INTRODUCCIÓN:
{{ultimo_parrafo_intro}}

CONCLUSIONES:
{{conclusiones}}

TÍTULOS DE TABLAS Y ENCABEZADOS DE COLUMNAS:
{{titulos_tablas}}"""


class ErrorFatal(Exception):
    """Error irrecuperable de configuración o credenciales."""


class IntencionAutor(BaseModel):
    """Esquema de salida exacto según Prompt_Extraccion_Intencion_Autor.md."""
    paper_id: str
    motivacion_autor: Optional[str] = None
    matriz_alimenticia: Optional[str] = None
    process_stage: Optional[str] = None
    variables_mencionadas: List[str] = Field(default_factory=list)
    titulos_tablas: List[str] = Field(default_factory=list)
    fuente_intencion: Optional[str] = None


def _azure_url() -> str:
    """Construye la URL de llamada a Azure OpenAI a partir del endpoint y deployment."""
    endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT", "")
    partes = urlsplit(endpoint)
    if not partes.scheme or not partes.netloc:
        raise ErrorFatal("AZURE_OPENAI_ENDPOINT no es una URL válida. Revisa el archivo .env.")
    return (
        f"{partes.scheme}://{partes.netloc}/openai/deployments/{config.AZURE_OPENAI_DEPLOYMENT}"
        f"/chat/completions?api-version={config.AZURE_OPENAI_API_VERSION}"
    )


def armar_prompt_sistema(secciones: Dict[str, Any]) -> str:
    """
    Rellena los placeholders {{abstract}}, {{ultimo_parrafo_intro}},
    {{conclusiones}}, {{titulos_tablas}} con el contenido extraído.
    Si una sección es None o vacía, se deja vacía según las instrucciones del prompt.
    """
    abstract_txt = secciones.get("abstract") or ""
    intro_txt = secciones.get("ultimo_parrafo_intro") or ""
    conclusiones_txt = secciones.get("conclusiones") or ""
    tablas_txt = secciones.get("titulos_tablas_texto") or ""

    prompt = PROMPT_SISTEMA_TEMPLATE
    prompt = prompt.replace("{{abstract}}", abstract_txt)
    prompt = prompt.replace("{{ultimo_parrafo_intro}}", intro_txt)
    prompt = prompt.replace("{{conclusiones}}", conclusiones_txt)
    prompt = prompt.replace("{{titulos_tablas}}", tablas_txt)
    return prompt


def _llamar_azure(prompt_sistema: str, paper_id: str, intentos: int = 3) -> str:
    """
    Llama a Azure OpenAI siguiendo exactamente el mismo patrón y manejo de
    errores/reintentos de Research-Automator/procesamiento/extract_llm_insights.py.
    """
    url = _azure_url()
    mensaje_usuario = (
        f"Paper ID: {paper_id}\n"
        "Analiza las 4 secciones provistas y devuelve el JSON requerido."
    )
    cuerpo = {
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": prompt_sistema},
            {"role": "user", "content": mensaje_usuario},
        ],
    }
    cabeceras = {"api-key": os.environ.get("AZURE_OPENAI_API_KEY", "")}

    esperas_por_limite = 0
    intento = 0
    while intento < intentos:
        intento += 1
        try:
            resp = requests.post(url, json=cuerpo, headers=cabeceras, timeout=300)
        except requests.RequestException as e:
            if intento == intentos:
                raise
            time.sleep(15)
            continue

        if resp.status_code == 404:
            raise ErrorFatal(
                f"404 en {url}\nRevisa AZURE_OPENAI_ENDPOINT en .env y "
                f"AZURE_OPENAI_DEPLOYMENT/AZURE_OPENAI_API_VERSION en pipeline/config.py."
            )
        if resp.status_code == 429:
            espera = float(resp.headers.get("retry-after") or 60)
            if espera > 300:
                raise ErrorFatal(f"Límite de uso alcanzado en {url}; se renueva en {espera / 60:.0f} min.")
            esperas_por_limite += 1
            if esperas_por_limite > 5:
                resp.raise_for_status()
            print(f"  -> [Azure 429] Límite por minuto; esperando {espera:.0f}s...")
            time.sleep(espera)
            intento -= 1
            continue
        if resp.status_code == 400 and "json_validate_failed" in resp.text:
            if intento == intentos:
                raise ValueError("El modelo devolvió un JSON inválido.")
            continue
        if resp.status_code == 413:
            raise ValueError(f"Solicitud demasiado grande (413): {resp.text[:150]}")
        if 400 <= resp.status_code < 500:
            try:
                detalle = resp.json().get("error", {}).get("message", resp.text[:300])
            except Exception:
                detalle = resp.text[:300]
            raise ErrorFatal(
                f"Azure respondió {resp.status_code}: {detalle}\n"
                "Revisa AZURE_OPENAI_ENDPOINT y AZURE_OPENAI_API_KEY en .env."
            )
        if resp.status_code >= 500 and intento < intentos:
            time.sleep(15)
            continue

        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]

    raise RuntimeError("Se agotaron los intentos de conexión con Azure OpenAI.")


def parsear_y_validar_json(texto_json: str, paper_id: str) -> IntencionAutor:
    """
    Limpia y valida el JSON de respuesta contra el esquema IntencionAutor.
    Verifica la presencia de las claves requeridas y valida tipos.
    """
    texto = texto_json.strip()
    if texto.startswith("```"):
        texto = texto.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    datos = json.loads(texto)
    if not isinstance(datos, dict):
        raise ValueError(f"La respuesta del modelo no es un objeto JSON, se obtuvo {type(datos).__name__}")

    # Asegurar paper_id correcto si el LLM dejó el placeholder de ejemplo
    if not datos.get("paper_id") or "string" in str(datos.get("paper_id")).lower():
        datos["paper_id"] = paper_id

    # Comprobar campos requeridos en el esquema
    campos_requeridos = {
        "paper_id",
        "motivacion_autor",
        "matriz_alimenticia",
        "process_stage",
        "variables_mencionadas",
        "titulos_tablas",
        "fuente_intencion",
    }
    faltantes = campos_requeridos - set(datos.keys())
    if faltantes:
        raise ValueError(f"El JSON carece de los campos requeridos: {faltantes}")

    # Validar con Pydantic
    return IntencionAutor.model_validate(datos)


def procesar_paper(
    paper_id: str,
    ruta_contenido_md: str,
    dir_salida_paper: str,
    sobrescribir: bool = False
) -> Dict[str, Any]:
    """
    Ejecuta el flujo completo para un único paper:
    1. Extrae las 4 secciones permitidas por código.
    2. Arma el system prompt estricto.
    3. Llama a Azure OpenAI.
    4. Valida el JSON resultante.
    5. Guarda el resultado en <dir_salida_paper>/intencion.json.

    Devuelve un diccionario de estado:
    {
        "paper_id": paper_id,
        "estado": "ok" | "omitido" | "error_validacion" | "error_llamada",
        "seccion_faltante": bool (True si abstract o conclusiones fue None),
        "error": mensaje_error_si_hubo
    }
    """
    dir_salida_paper = str(dir_salida_paper)
    ruta_intencion = os.path.join(dir_salida_paper, "intencion.json")

    if os.path.exists(ruta_intencion) and not sobrescribir:
        return {
            "paper_id": paper_id,
            "estado": "omitido",
            "seccion_faltante": False,
            "error": None,
        }

    # 1. Extraer secciones
    secciones = extraer_secciones_desde_archivo(ruta_contenido_md)
    seccion_faltante = (secciones.get("abstract") is None) or (secciones.get("conclusiones") is None)

    # 2. Armar system prompt
    prompt_sistema = armar_prompt_sistema(secciones)

    # 3. Llamada al LLM
    try:
        raw_content = _llamar_azure(prompt_sistema, paper_id)
    except ErrorFatal:
        # Error fatal de configuración: relanzar para detener o manejar en main
        raise
    except Exception as e:
        os.makedirs(dir_salida_paper, exist_ok=True)
        ruta_err = os.path.join(dir_salida_paper, "error_extraccion.json")
        with open(ruta_err, "w", encoding="utf-8") as f:
            json.dump({"paper_id": paper_id, "tipo_error": "error_llamada", "detalle": str(e)}, f, indent=2)
        return {
            "paper_id": paper_id,
            "estado": "error_llamada",
            "seccion_faltante": seccion_faltante,
            "error": str(e),
        }

    # 4. Parsear y validar JSON
    try:
        resultado = parsear_y_validar_json(raw_content, paper_id)
    except Exception as e:
        os.makedirs(dir_salida_paper, exist_ok=True)
        ruta_err = os.path.join(dir_salida_paper, "error_extraccion.json")
        with open(ruta_err, "w", encoding="utf-8") as f:
            json.dump(
                {"paper_id": paper_id, "tipo_error": "error_validacion", "detalle": str(e), "raw": raw_content},
                f,
                indent=2,
            )
        return {
            "paper_id": paper_id,
            "estado": "error_validacion",
            "seccion_faltante": seccion_faltante,
            "error": str(e),
        }

    # 5. Guardar resultado validado
    os.makedirs(dir_salida_paper, exist_ok=True)
    with open(ruta_intencion, "w", encoding="utf-8") as f:
        json.dump(resultado.model_dump(), f, indent=2, ensure_ascii=False)

    return {
        "paper_id": paper_id,
        "estado": "ok",
        "seccion_faltante": seccion_faltante,
        "error": None,
    }

