"""
Cálculo de matrices lineales: Covarianza y Correlación de Pearson.

Parte 1 de la Fase 4:
Calcula DataFrame.cov() y DataFrame.corr(method="pearson") sobre los datasets
numéricos alineados de cada paper y los guarda en archivos CSV individuales.
"""

import os
from typing import Dict, Tuple

import pandas as pd


def calcular_covarianza_y_correlacion(
    df: pd.DataFrame,
    paper_id: str,
    dir_salida
) -> Tuple[pd.DataFrame, pd.DataFrame, str, str]:
    """
    Calcula las matrices de covarianza y de correlación de Pearson sobre las variables alineadas.
    Guarda covarianza_<paper_id>.csv y correlacion_<paper_id>.csv en dir_salida.
    """
    os.makedirs(dir_salida, exist_ok=True)

    cov_matrix = df.cov()
    corr_matrix = df.corr(method="pearson")

    ruta_cov = os.path.join(dir_salida, f"covarianza_{paper_id}.csv")
    ruta_corr = os.path.join(dir_salida, f"correlacion_{paper_id}.csv")

    cov_matrix.to_csv(ruta_cov, index=True, encoding="utf-8")
    corr_matrix.to_csv(ruta_corr, index=True, encoding="utf-8")

    return cov_matrix, corr_matrix, ruta_cov, ruta_corr

