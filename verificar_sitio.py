"""
Comprueba las respuestas HTTP de las rutas indicadas en el Cuaderno 11.
Uso:
    python verificar_sitio.py https://TU-SERVICIO.onrender.com
Genera verificacion_sitio.csv.

Comprobación de las rutas del sitio publicado.
"""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import csv
import sys

if len(sys.argv) != 2:
    raise SystemExit("Uso: python verificar_sitio.py https://tu-sitio.onrender.com")

base = sys.argv[1].strip().rstrip("/")
if not base.startswith(("https://", "http://")):
    raise SystemExit("La URL debe comenzar con https:// o http://")

rutas = [
    ("/", 200),
    ("/catalogo/", 200),
    ("/catalogo/servicios/", 200),
    ("/usuarios/login/", 200),
    ("/admin/login/", 200),
    ("/static/css/patitas.css", 200),
    ("/tienda/mis-pedidos/", 302),
    ("/esta-ruta-no-existe/", 404),
]

resultados = []
for ruta, esperado in rutas:
    url = base + ruta
    codigo = None
    detalle = ""
    try:
        solicitud = Request(url, headers={"User-Agent": "PatitasDelValle-Verificador/1.0"})
        with urlopen(solicitud, timeout=30) as respuesta:
            codigo = respuesta.status
    except HTTPError as exc:
        codigo = exc.code
        detalle = str(exc.reason)
    except (URLError, TimeoutError, OSError) as exc:
        detalle = str(exc)

    correcto = codigo == esperado
    resultados.append({
        "url": url,
        "esperado": esperado,
        "obtenido": codigo if codigo is not None else "SIN RESPUESTA",
        "resultado": "OK" if correcto else "FALTA",
        "detalle": detalle,
    })
    print(f'{"OK" if correcto else "FALTA"} - {ruta}: esperado {esperado}, obtenido {codigo}')

salida = Path(__file__).resolve().parent / "verificacion_sitio.csv"
with salida.open("w", newline="", encoding="utf-8-sig") as archivo:
    escritor = csv.DictWriter(
        archivo, fieldnames=("url", "esperado", "obtenido", "resultado", "detalle")
    )
    escritor.writeheader()
    escritor.writerows(resultados)

faltantes = sum(r["resultado"] == "FALTA" for r in resultados)
print(f"\nInforme creado: {salida}")
print(f"Rutas comprobadas: {len(resultados)} | FALTA: {faltantes}")
sys.exit(1 if faltantes else 0)
