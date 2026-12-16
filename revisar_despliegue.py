"""
Revisa archivos y configuraciones habituales para desplegar Patitas del Valle.
Uso desde la carpeta raíz del proyecto:
    python revisar_despliegue.py
Genera revision_despliegue.csv.

Auditoría previa de los requisitos de despliegue.
"""
from pathlib import Path
import csv
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
SETTINGS = ROOT / "pr_patitas_del_valle" / "settings.py"
REQUIREMENTS = ROOT / "requirements.txt"
GITIGNORE = ROOT / ".gitignore"
BUILD = ROOT / "build.sh"

resultados = []

def registrar(item, correcto, detalle):
    resultados.append({
        "verificacion": item,
        "resultado": "OK" if correcto else "FALTA",
        "detalle": detalle,
    })

def leer(ruta):
    try:
        return ruta.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError):
        return ""

# Archivos y dependencias
registrar("manage.py", (ROOT / "manage.py").is_file(), "Debe existir en la raíz.")
registrar("settings.py", SETTINGS.is_file(), "Configuración del proyecto Django.")
registrar("requirements.txt", REQUIREMENTS.is_file(), "Lista de dependencias.")
req = leer(REQUIREMENTS).lower()
for paquete in ("django", "gunicorn", "whitenoise", "dj-database-url", "psycopg"):
    registrar(f"Dependencia {paquete}", paquete in req, "Debe aparecer en requirements.txt.")

# Archivos de despliegue
build = leer(BUILD)
registrar("build.sh", BUILD.is_file(), "Script de construcción para Render.")
registrar("Shebang build.sh", build.startswith("#!/usr/bin/env bash"), "Debe comenzar con el shebang correcto.")
for texto in ("pip install -r requirements.txt", "collectstatic --no-input", "migrate", "createsuperuser"):
    registrar(f"build.sh contiene {texto}", texto in build, "Comando requerido para el despliegue.")
python_version = leer(ROOT / ".python-version").strip()
registrar(".python-version", bool(python_version), "Debe declarar la versión principal de Python.")

# Exclusiones
gitignore = leer(GITIGNORE)
for patron in ("venv/", ".env", "db.sqlite3", "media/", "staticfiles/"):
    registrar(f".gitignore excluye {patron}", patron in gitignore, "Debe excluir archivos locales o generados.")

# Configuración de Django
settings = leer(SETTINGS)
for texto, nombre in (
    ("dj_database_url.config", "Base de datos configurable por DATABASE_URL"),
    ("whitenoise.middleware.WhiteNoiseMiddleware", "Middleware WhiteNoise"),
    ("CompressedManifestStaticFilesStorage", "Almacenamiento de estáticos WhiteNoise"),
    ("RENDER_EXTERNAL_HOSTNAME", "Host de Render"),
    ("DEBUG", "Configuración DEBUG"),
):
    registrar(nombre, texto in settings, "Revisar pr_patitas_del_valle/settings.py.")

# Archivos sensibles rastreados por Git
def git_tracked(path):
    try:
        p = subprocess.run(
            ["git", "ls-files", "--", path],
            cwd=ROOT, capture_output=True, text=True, check=False
        )
        return bool(p.stdout.strip())
    except OSError:
        return False

for ruta in ("db.sqlite3", ".env"):
    registrar(f"{ruta} no está rastreado por Git", not git_tracked(ruta),
              "No debe publicarse en el repositorio de producción.")

# Comprobaciones Django opcionales
python = sys.executable
try:
    p = subprocess.run(
        [python, "manage.py", "check", "--deploy"],
        cwd=ROOT, capture_output=True, text=True, timeout=60
    )
    salida = (p.stdout + "\n" + p.stderr).strip()
    registrar("Django check --deploy", p.returncode == 0,
              salida.replace("\n", " ")[:500] or "Sin mensajes.")
except (OSError, subprocess.TimeoutExpired) as exc:
    registrar("Django check --deploy", False, str(exc))

try:
    p = subprocess.run(
        [python, "manage.py", "makemigrations", "--check", "--dry-run"],
        cwd=ROOT, capture_output=True, text=True, timeout=60
    )
    registrar("Migraciones sin cambios pendientes", p.returncode == 0,
              (p.stdout + p.stderr).strip().replace("\n", " ")[:300])
except (OSError, subprocess.TimeoutExpired) as exc:
    registrar("Migraciones sin cambios pendientes", False, str(exc))

salida = ROOT / "revision_despliegue.csv"
with salida.open("w", newline="", encoding="utf-8-sig") as archivo:
    escritor = csv.DictWriter(archivo, fieldnames=("verificacion", "resultado", "detalle"))
    escritor.writeheader()
    escritor.writerows(resultados)

faltantes = sum(r["resultado"] == "FALTA" for r in resultados)
print(f"Informe creado: {salida}")
print(f"Verificaciones: {len(resultados)} | FALTA: {faltantes}")
for r in resultados:
    print(f'{r["resultado"]:5} - {r["verificacion"]}')
sys.exit(1 if faltantes else 0)
