"""
Pipeline de comparación de papers: ejecuta las 4 fases sobre una carpeta de PDFs.

    1. Conversión PDF -> Markdown (+ validación cruzada)
    2. Extracción de intención del autor y variables (Azure OpenAI)
    3. Similitud Jaccard + coseno entre todos los pares
    4. Métricas matemáticas (covarianza, Pearson, kernel RBF, MMD) sobre los mejores pares

Cada ejecución crea resultados/<fecha_hora_nombre>/ con una carpeta por fase.

Uso:
    python main.py                                   # usa los valores de abajo
    python main.py --entrada "C:\\ruta\\a\\pdfs"
    python main.py --reanudar 2026-10-24_0000_piloto-5-papers --fases 4 --top-k 1
"""

import argparse
import importlib
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ======================= EDITA AQUÍ =======================
CARPETA_PAPERS = r"papers"                   # carpeta con los PDFs (se busca recursivamente)
FASES = [1, 2, 3, 4]                         # fases a ejecutar
TOP_K_PARES = 10                             # fase 4: cuántos pares con mayor score combinado (None = todos)
UMBRAL_COMBINADO = None                      # fase 4: score combinado mínimo (None = sin umbral)
ZSCORE = "corpus"                            # fase 4: "par" (estadísticos de cada par) o "corpus" (de todos los papers)
# ==========================================================

from pipeline import config
from pipeline.contexto import NOMBRES_FASE, Corrida

TITULOS = {
    1: "Conversión PDF -> Markdown",
    2: "Extracción de intención y variables",
    3: "Similitud Jaccard + coseno",
    4: "Métricas matemáticas (MMD)",
}


def main():
    ap = argparse.ArgumentParser(description="Pipeline de comparación de papers (4 fases).")
    ap.add_argument("--entrada", default=CARPETA_PAPERS, help="Carpeta con los PDFs.")
    ap.add_argument("--nombre", help="Nombre de la corrida (por defecto, el de la carpeta de entrada).")
    ap.add_argument("--fases", type=int, nargs="+", choices=[1, 2, 3, 4], default=FASES)
    ap.add_argument("--reanudar", metavar="CORRIDA", help="Carpeta de una corrida existente en resultados/.")
    ap.add_argument("--forzar", action="store_true", help="Recalcula aunque ya existan resultados.")
    ap.add_argument("--top-k", type=int, default=TOP_K_PARES, help="Fase 4: pares a procesar.")
    ap.add_argument("--umbral", type=float, default=UMBRAL_COMBINADO, help="Fase 4: score combinado mínimo.")
    ap.add_argument("--zscore", choices=["par", "corpus"], default=ZSCORE)
    args = ap.parse_args()

    fases = sorted(set(args.fases))
    faltantes = config.verificar_credenciales(fases)
    if faltantes:
        sys.exit(f"ERROR: faltan en {config.ENV_PATH}: {', '.join(faltantes)}")

    try:
        corrida = Corrida.reanudar(args.reanudar) if args.reanudar else Corrida.nueva(args.entrada, args.nombre)
    except FileNotFoundError as e:
        sys.exit(f"ERROR: {e}")

    corrida.manifest["parametros"] = {
        "fases": fases, "forzar": args.forzar,
        "top_k": args.top_k, "umbral": args.umbral, "zscore": args.zscore,
    }
    corrida.guardar()

    print(f"\nCorrida : {corrida.dir}")
    print(f"Entrada : {corrida.entrada}")

    for n in fases:
        print(f"\n=== Fase {n}: {TITULOS[n]} ===")
        modulo = importlib.import_module(f"pipeline.{NOMBRES_FASE[n]}.fase")
        try:
            modulo.ejecutar(corrida, forzar=args.forzar, top_k=args.top_k,
                            umbral=args.umbral, zscore=args.zscore)
        except Exception as e:
            corrida.registrar_fase(n, "error", detalle=str(e))
            print(f"\nERROR en fase {n}: {e}")
            print(f"Corrige y reanuda con: python main.py --reanudar {corrida.dir.name} --fases {' '.join(str(f) for f in fases if f >= n)}")
            sys.exit(1)

    print(f"\nListo. Resultados en: {corrida.dir}")


if __name__ == "__main__":
    main()
