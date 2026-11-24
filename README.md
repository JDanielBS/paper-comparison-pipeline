# paper-comparison-pipeline — Comparación de papers científicos con LLM

Pipeline en Python que convierte papers en PDF a Markdown, extrae con un LLM la intención del autor y sus variables, mide qué papers se parecen (Jaccard + coseno sobre embeddings) y compara las tablas numéricas de los mejores pares con MMD. Nació en el Semillero de Innovación de Alimentos (U. Nacional) para comparar papers de procesamiento de leche, pero la fase 4 no depende del dominio.

Aplica 4 fases a **cualquier carpeta de PDFs** y guarda cada ejecución en `resultados/<fecha_hora_nombre>/`.

> **Estado:** prototipo de investigación, probado con 5 papers. No incluye PDFs ni resultados: pon los tuyos en `papers/`.

| Fase | Qué hace | Carpeta de salida |
| :-- | :-- | :-- |
| 1 | PDF a Markdown (pymupdf4llm) + validación cruzada | `fase1_conversion/<paper_id>/` |
| 2 | Intención del autor y variables (Azure OpenAI) | `fase2_extraccion/<paper_id>/intencion.json` |
| 3 | Similitud Jaccard + coseno (Gemini) entre todos los pares | `fase3_similitud/` |
| 4 | Covarianza, Pearson, kernel RBF y MMD sobre los mejores pares | `fase4_matematicas/` |

## Instalación

```bash
python -m venv .venv && source .venv/bin/activate      # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                   # y completa tus claves (nunca las subas al repo)
```

## Uso

```bash
# 1. Edita CARPETA_PAPERS (y opcionalmente FASES, TOP_K_PARES, UMBRAL_COMBINADO, ZSCORE) en main.py
python main.py

# o por línea de comandos
python main.py --entrada "C:\ruta\a\pdfs" --nombre mi-experimento
python main.py --reanudar 2026-10-24_0000_piloto-5-papers --fases 4 --top-k 5
python main.py --reanudar <corrida> --fases 2 3 4 --forzar        # recalcula fases
```

- Cada fase **reutiliza** lo que ya existe en la corrida (conversiones, `intencion.json`, `resumen.json`,
  `datos_numericos.csv`, embeddings, mapeo de variables). `--forzar` lo recalcula.
- `--top-k N` / `--umbral X`: pares de la fase 3 que pasan a la fase 4 (orden por Jaccard + coseno).
- `--zscore par|corpus`: estandarización del MMD con estadísticos de cada par (`par`) o de todos los papers (`corpus`).
- Credenciales en `.env` (ver `.env.example`): `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `LLM_API_KEY`.
- Dependencias: `pip install -r requirements.txt` (usar un único intérprete que tenga todas).

## Estructura

```
main.py                       # único punto de entrada
pipeline/
  config.py                   # modelos, credenciales, parámetros
  contexto.py                 # clase Corrida: carpeta de resultados + manifest.json
  fase1_conversion/  fase2_extraccion/  fase3_similitud/  fase4_matematicas/   # cada una con fase.py -> ejecutar(corrida)
utilidades/descargar_drive.py # opcional: descarga PDFs desde Google Drive a papers/<proyecto>/
tests/                        # verificaciones por scripts: python tests/test_fase4_mmd.py
docs/RESUMEN_TECNICO.ipynb    # fórmulas y decisiones de diseño
docs/lit_review_*.md          # ejemplo de lista de papers para alimentar el pipeline (revisión de literatura)
papers/                       # PDFs de entrada (no se versionan)
resultados/<id>/
  manifest.json               # entrada, parámetros y estado por fase
  fase1_conversion/<paper_id>/{contenido.md, imagenes/, reporte_validacion.json}
  fase2_extraccion/<paper_id>/intencion.json
  fase3_similitud/{matriz_jaccard.csv, matriz_coseno.csv, mapeo_variables.json, embeddings.json, resumen.json}
  fase4_matematicas/
    <paper_id>/{tablas.json, tablas/tabla_NN.csv}
    mapeo_columnas.json
    pares/<p1>__<p2>/{datos_alineados_*, covarianza_*, correlacion_*, resultado_mmd.json, heatmap_mmd.png}
    resumen_mmd.json  matriz_mmd.csv  heatmap_global.png
```

## Fase 4 sin acoplamiento al dominio

1. Se extraen **todas** las tablas numéricas del paper (hasta `MAX_TABLAS_POR_PAPER`), una llamada al LLM por tabla;
   el LLM descarta índices, referencias y nomenclatura (`es_experimental`).
2. Los nombres de columna de todo el corpus se normalizan en una sola llamada (`mapeo_columnas.json`).
3. Cada par elige las dos tablas que comparten más variables canónicas (mínimo `MIN_COLUMNAS_COMUNES` con
   `MIN_FILAS_TABLA` filas completas). Las demás combinaciones quedan en `alternativas_tablas` de `resultado_mmd.json`.
4. Los umbrales están en `pipeline/config.py`. Cambiar de dominio no requiere tocar código.

## Limitaciones conocidas

- El LLM no es determinista: la misma tabla puede extraerse distinto entre corridas. Por eso `tablas.json` se reutiliza
  al reanudar (`--forzar` re-extrae).
- `mapeo_columnas.json` se reutiliza mientras cubra todas las columnas; bórralo (o usa `--forzar`) si cambias el prompt o los papers.
- Con empate de variables comunes gana la combinación con más filas; revisa `alternativas_tablas` si el par elegido no es el esperado.
- Si la fase 1 no detecta tablas en el PDF (se ve en `reporte_validacion.json`), la fase 4 no tiene datos de ese paper.
- Todo resultado de la fase 4 requiere validación de un experto del dominio antes de usarse en decisiones de proceso.
- Los papers y los resultados derivados de ellos no se incluyen por derechos de autor de las editoriales.
