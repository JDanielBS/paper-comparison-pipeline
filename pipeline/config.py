"""
Configuración única del pipeline (reemplaza config_extraccion / config_filtrado / config_matematicas).
"""

import os
from pathlib import Path

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
ENV_PATH = RAIZ_PROYECTO / ".env"
DIR_RESULTADOS = RAIZ_PROYECTO / "resultados"

# Azure OpenAI (fases 2, 3 y 4)
AZURE_OPENAI_DEPLOYMENT = "gpt-5.5"
AZURE_OPENAI_API_VERSION = "2024-10-21"

# Google Gemini (fase 3: embeddings de motivacion_autor)
GEMINI_EMBEDDING_MODEL = "gemini-embedding-2"

# Fase 4: selección genérica de tablas (sin palabras clave de dominio)
MAX_TABLAS_POR_PAPER = 8       # tablas candidatas enviadas al LLM por paper (las más numéricas)
MIN_FILAS_TABLA = 2            # filas de datos mínimas para considerar una tabla / un lado del par
MIN_FRAC_NUMERICA = 0.4        # fracción mínima de celdas con dígitos para ser candidata
MIN_COLUMNAS_COMUNES = 2       # variables canónicas mínimas compartidas para comparar un par


def cargar_env(ruta=ENV_PATH):
    """Carga variables KEY=valor desde .env sin dependencias externas."""
    if not os.path.exists(ruta):
        return
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if linea and not linea.startswith("#") and "=" in linea:
                clave, valor = linea.split("=", 1)
                os.environ.setdefault(clave.strip(), valor.strip().strip("'\""))


cargar_env()

# Credenciales exigidas por fase (la fase 1 no usa APIs)
_CREDENCIALES = {
    2: ["AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_API_KEY"],
    3: ["AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_API_KEY", "LLM_API_KEY"],
    4: ["AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_API_KEY"],
}


def verificar_credenciales(fases):
    """Devuelve la lista de variables de entorno faltantes para las fases pedidas."""
    cargar_env()
    requeridas = {v for f in fases for v in _CREDENCIALES.get(f, [])}
    return sorted(v for v in requeridas if not os.environ.get(v))
