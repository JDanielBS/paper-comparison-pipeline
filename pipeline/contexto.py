"""
Corrida: una ejecución del pipeline. Crea resultados/<id>/ con una carpeta por fase
y un manifest.json con entrada, parámetros y estado de cada fase.
"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from pipeline import config

NOMBRES_FASE = {
    1: "fase1_conversion",
    2: "fase2_extraccion",
    3: "fase3_similitud",
    4: "fase4_matematicas",
}


class Corrida:
    def __init__(self, dir_corrida: Path):
        self.dir = Path(dir_corrida)
        self.ruta_manifest = self.dir / "manifest.json"
        if self.ruta_manifest.exists():
            self.manifest = json.loads(self.ruta_manifest.read_text(encoding="utf-8"))
        else:
            self.manifest = {"entrada": None, "creada": None, "parametros": {}, "fases": {}}

    # ---- construcción -------------------------------------------------
    @classmethod
    def nueva(cls, entrada: Path, nombre: Optional[str] = None) -> "Corrida":
        entrada = Path(entrada)
        if not entrada.is_absolute() and not entrada.exists():
            entrada = config.RAIZ_PROYECTO / entrada
        entrada = entrada.resolve()
        if not entrada.is_dir():
            raise FileNotFoundError(f"La carpeta de papers no existe: {entrada}")
        ahora = datetime.now()
        base = re.sub(r"[^\w\-]+", "-", nombre or entrada.name).strip("-")
        dir_corrida = config.DIR_RESULTADOS / f"{ahora:%Y-%m-%d_%H%M}_{base}"
        dir_corrida.mkdir(parents=True, exist_ok=False)
        c = cls(dir_corrida)
        c.manifest["entrada"] = str(entrada)
        c.manifest["creada"] = ahora.isoformat(timespec="seconds")
        c.guardar()
        return c

    @classmethod
    def reanudar(cls, dir_corrida: Path) -> "Corrida":
        dir_corrida = Path(dir_corrida)
        if not dir_corrida.is_absolute() and not dir_corrida.exists():
            dir_corrida = config.DIR_RESULTADOS / dir_corrida
        if not dir_corrida.is_dir():
            raise FileNotFoundError(f"No existe la corrida: {dir_corrida}")
        return cls(dir_corrida)

    # ---- rutas --------------------------------------------------------
    @property
    def entrada(self) -> Optional[Path]:
        e = self.manifest.get("entrada")
        return Path(e) if e else None

    def dir_fase(self, n: int) -> Path:
        d = self.dir / NOMBRES_FASE[n]
        d.mkdir(parents=True, exist_ok=True)
        return d

    def papers_con_archivo(self, fase: int, archivo: str) -> Dict[str, Path]:
        """{paper_id: ruta} de las subcarpetas de `fase` que contienen `archivo`."""
        base = self.dir / NOMBRES_FASE[fase]
        if not base.is_dir():
            return {}
        return {
            d.name: d / archivo
            for d in sorted(base.iterdir())
            if d.is_dir() and (d / archivo).exists()
        }

    # ---- manifest -----------------------------------------------------
    def guardar(self):
        self.ruta_manifest.write_text(
            json.dumps(self.manifest, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def registrar_fase(self, n: int, estado: str, **detalle):
        self.manifest["fases"][str(n)] = {
            "nombre": NOMBRES_FASE[n],
            "estado": estado,
            "fecha": datetime.now().isoformat(timespec="seconds"),
            **detalle,
        }
        self.guardar()
