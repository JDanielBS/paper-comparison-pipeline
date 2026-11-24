#!/usr/bin/env python3
"""
descargar_drive.py

Descarga PDFs almacenados en Google Drive dentro de la estructura:
    "Research-Automator/<proyecto>/*.pdf"

Reutiliza el archivo `credentials.json` en la raíz de este proyecto
(copiado manualmente desde Research-Automator/credentials.json).
Maneja la autenticación OAuth con el scope "https://www.googleapis.com/auth/drive.file"
y almacena su token propio en `utilidades/token_drive.json`.

Los PDFs descargados se almacenan en:
    papers/<proyecto>/<paper_id>.pdf
"""

import argparse
import io
import os
import sys
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

# Rutas base
DIR_DESCARGA = Path(__file__).resolve().parent
DIR_PROYECTO = DIR_DESCARGA.parent
DIR_ENTRADA = DIR_PROYECTO / "papers"

CREDENTIALS_PATH = DIR_PROYECTO / "credentials.json"
TOKEN_DRIVE_PATH = DIR_DESCARGA / "token_drive.json"

SCOPES_DRIVE = ["https://www.googleapis.com/auth/drive.file"]
DRIVE_ROOT_FOLDER_NAME = "Research-Automator"


def obtener_credenciales():
    """
    Obtiene credenciales válidas para la API de Google Drive.
    Si no existe token o expiró, realiza el flujo interactivo OAuth y guarda
    el token en descarga/token_drive.json.
    """
    if not CREDENTIALS_PATH.exists():
        print(f"\n[ERROR] No se encontró el archivo de credenciales:\n  {CREDENTIALS_PATH}")
        print("Instrucción: Copia tu archivo 'credentials.json' desde 'Research-Automator/credentials.json'")
        print("a la raíz del proyecto 'credentials.json'.\n")
        sys.exit(1)

    creds = None
    if TOKEN_DRIVE_PATH.exists():
        try:
            creds = Credentials.from_authorized_user_file(str(TOKEN_DRIVE_PATH), SCOPES_DRIVE)
        except Exception as e:
            print(f"[AVISO] Error al leer token existente ({e}), se solicitará reautenticación.")
            creds = None

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                print("[INFO] Refrescando token de acceso existente...")
                creds.refresh(Request())
            except Exception as e:
                print(f"[AVISO] Falló el refresco del token ({e}). Iniciando autenticación interactiva...")
                creds = None

        if not creds:
            print("[INFO] Iniciando flujo interactivo de autenticación OAuth en navegador...")
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_PATH), SCOPES_DRIVE)
            creds = flow.run_local_server(port=0)

        TOKEN_DRIVE_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(TOKEN_DRIVE_PATH, "w", encoding="utf-8") as token_file:
            token_file.write(creds.to_json())
        print(f"[OK] Token guardado en: {TOKEN_DRIVE_PATH}")

    return creds


def obtener_servicio_drive(creds=None):
    """Crea y retorna el cliente del servicio de Google Drive v3."""
    if creds is None:
        creds = obtener_credenciales()
    return build("drive", "v3", credentials=creds)


def buscar_carpeta_raiz(service):
    """Busca la carpeta 'Research-Automator' en la unidad del usuario."""
    query = f"name='{DRIVE_ROOT_FOLDER_NAME}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
    results = service.files().list(q=query, fields="files(id, name)", spaces="drive").execute()
    folders = results.get("files", [])
    if folders:
        return folders[0]["id"]
    return None


def listar_proyectos_drive(service, carpeta_raiz_id):
    """Lista las subcarpetas de proyectos dentro de 'Research-Automator'."""
    query = f"'{carpeta_raiz_id}' in parents and mimeType='application/vnd.google-apps.folder' and trashed=false"
    results = service.files().list(q=query, fields="files(id, name)", spaces="drive").execute()
    return results.get("files", [])


def listar_pdfs_en_proyecto(service, carpeta_proyecto_id):
    """Obtiene la lista de archivos PDF en la subcarpeta del proyecto."""
    query = f"'{carpeta_proyecto_id}' in parents and trashed=false"
    archivos = []
    page_token = None

    while True:
        results = service.files().list(
            q=query,
            fields="nextPageToken, files(id, name, mimeType, size)",
            spaces="drive",
            pageToken=page_token,
        ).execute()
        archivos.extend(results.get("files", []))
        page_token = results.get("nextPageToken")
        if not page_token:
            break

    # Filtrar por extensión o tipo MIME
    pdfs = [
        f for f in archivos
        if f.get("name", "").lower().endswith(".pdf") or f.get("mimeType") == "application/pdf"
    ]
    return pdfs


def descargar_archivo_drive(service, file_id, destino_path):
    """Descarga el contenido binario de un archivo de Drive a disco."""
    request = service.files().get_media(fileId=file_id)
    destino_path.parent.mkdir(parents=True, exist_ok=True)
    with io.FileIO(str(destino_path), "wb") as fh:
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()


def procesar_descarga_proyecto(service, nombre_proyecto, carpeta_id, sobrescribir=False):
    """
    Descarga todos los PDFs de un proyecto específico en:
    papers/<nombre_proyecto>/<nombre_archivo>.pdf
    """
    print(f"\n==================================================")
    print(f"Descargando proyecto: '{nombre_proyecto}'")
    print(f"==================================================")

    pdfs = listar_pdfs_en_proyecto(service, carpeta_id)
    if not pdfs:
        print(f"[INFO] No se encontraron archivos PDF en la carpeta '{nombre_proyecto}'.")
        return {"total": 0, "descargados": 0, "omitidos": 0, "fallidos": 0}

    carpeta_destino = DIR_ENTRADA / nombre_proyecto
    carpeta_destino.mkdir(parents=True, exist_ok=True)

    total = len(pdfs)
    descargados = 0
    omitidos = 0
    fallidos = []

    print(f"[INFO] {total} PDFs encontrados en Drive para '{nombre_proyecto}'.")

    for i, pdf in enumerate(pdfs, 1):
        nombre_archivo = pdf["name"]
        if not nombre_archivo.lower().endswith(".pdf"):
            nombre_archivo = f"{nombre_archivo}.pdf"

        ruta_local = carpeta_destino / nombre_archivo

        if ruta_local.exists() and not sobrescribir:
            print(f"[{i}/{total}] Omitiendo (ya existe): {nombre_archivo}")
            omitidos += 1
            continue

        print(f"[{i}/{total}] Descargando: {nombre_archivo} ... ", end="", flush=True)
        try:
            descargar_archivo_drive(service, pdf["id"], ruta_local)
            print("OK")
            descargados += 1
        except Exception as e:
            print("ERROR")
            err_msg = str(e).replace("\n", " ")
            print(f"       -> Falló descarga de {nombre_archivo}: {err_msg}")
            fallidos.append((nombre_archivo, err_msg))

    print(f"\nResumen '{nombre_proyecto}':")
    print(f"  - Total en Drive:   {total}")
    print(f"  - Descargados:      {descargados}")
    print(f"  - Ya existían:      {omitidos}")
    print(f"  - Con error:        {len(fallidos)}")

    return {
        "total": total,
        "descargados": descargados,
        "omitidos": omitidos,
        "fallidos": len(fallidos),
        "errores": fallidos,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Descarga PDFs desde Google Drive (Research-Automator/<proyecto>) hacia papers/<proyecto>/."
    )
    parser.add_argument(
        "--proyecto",
        type=str,
        help="Nombre de la subcarpeta del proyecto a descargar.",
    )
    parser.add_argument(
        "--todos",
        action="store_true",
        help="Descargar todos los proyectos encontrados en la carpeta raíz 'Research-Automator'.",
    )
    parser.add_argument(
        "--listar",
        action="store_true",
        help="Listar las carpetas de proyectos disponibles en Drive y salir.",
    )
    parser.add_argument(
        "--sobrescribir",
        action="store_true",
        help="Volver a descargar y sobrescribir archivos existentes en local.",
    )

    args = parser.parse_args()

    service = obtener_servicio_drive()
    carpeta_raiz_id = buscar_carpeta_raiz(service)

    if not carpeta_raiz_id:
        print(f"[ERROR] No se encontró la carpeta raíz '{DRIVE_ROOT_FOLDER_NAME}' en tu Google Drive.")
        print("Verifica que hayas realizado una exportación a Drive desde Research-Automator con la misma cuenta.")
        sys.exit(1)

    proyectos_disp = listar_proyectos_drive(service, carpeta_raiz_id)
    if not proyectos_disp:
        print(f"[INFO] La carpeta '{DRIVE_ROOT_FOLDER_NAME}' en Drive está vacía (no contiene proyectos).")
        sys.exit(0)

    if args.listar:
        print(f"\nProyectos disponibles en Drive ('{DRIVE_ROOT_FOLDER_NAME}'):")
        for i, p in enumerate(proyectos_disp, 1):
            print(f"  {i}. {p['name']} (ID: {p['id']})")
        sys.exit(0)

    # Si se especificó descargar todos
    if args.todos:
        for p in proyectos_disp:
            procesar_descarga_proyecto(service, p["name"], p["id"], sobrescribir=args.sobrescribir)
        sys.exit(0)

    # Si se especificó un proyecto por nombre
    if args.proyecto:
        target = next((p for p in proyectos_disp if p["name"].strip().lower() == args.proyecto.strip().lower()), None)
        if not target:
            print(f"[ERROR] No se encontró el proyecto '{args.proyecto}' en Drive.")
            print("Proyectos disponibles:")
            for p in proyectos_disp:
                print(f"  - {p['name']}")
            sys.exit(1)
        procesar_descarga_proyecto(service, target["name"], target["id"], sobrescribir=args.sobrescribir)
        sys.exit(0)

    # Modo interactivo si no se pasó --proyecto ni --todos
    print(f"\nProyectos encontrados en Google Drive ('{DRIVE_ROOT_FOLDER_NAME}'):")
    for i, p in enumerate(proyectos_disp, 1):
        print(f"  [{i}] {p['name']}")
    print("  [0] Descargar TODOS los proyectos")

    try:
        eleccion = input("\nSelecciona el número del proyecto a descargar: ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\nOperación cancelada por el usuario.")
        sys.exit(0)

    if eleccion == "0":
        for p in proyectos_disp:
            procesar_descarga_proyecto(service, p["name"], p["id"], sobrescribir=args.sobrescribir)
    elif eleccion.isdigit() and 1 <= int(eleccion) <= len(proyectos_disp):
        target = proyectos_disp[int(eleccion) - 1]
        procesar_descarga_proyecto(service, target["name"], target["id"], sobrescribir=args.sobrescribir)
    else:
        print("[AVISO] Opción inválida. Usa --help para ver las opciones disponibles.")


if __name__ == "__main__":
    main()

