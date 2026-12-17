# Importa la función render para combinar una plantilla HTML con datos y devolver una respuesta web.
from django.shortcuts import render

# Importa los modelos Producto y Servicio desde la aplicación 'app_catalogo'.
from app_catalogo.models import Producto, Servicio


def inicio(request):
    """Vista principal de la página de inicio que muestra productos destacados y servicios activos."""

    # Crea el diccionario 'contexto' con los datos que estarán disponibles dentro de la plantilla HTML.
    contexto = {
        # Consulta productos marcados como disponibles y cuyo inventario (stock) sea mayor que 0 (__gt = greater than).
        # El corte [:4] limita el resultado únicamente a los primeros 4 productos en la base de datos (equivale a LIMIT 4 en SQL).
        "destacados": Producto.objects.filter(
            disponible=True,
            stock__gt=0
        )[:4],

        # Consulta servicios que estén activos y limita el resultado únicamente a los primeros 3 ([:3]).
        "servicios": Servicio.objects.filter(
            activo=True
        )[:3],
    }

    # Renderiza la plantilla 'inicio.html' pasándole el diccionario 'contexto' con los productos y servicios filtrados.
    return render(request, "inicio.html", contexto)
