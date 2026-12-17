
# Importa el módulo de administración que proporciona Django.
from django.contrib import admin

# Importa una herramienta para generar HTML seguro en el administrador.
from django.utils.html import format_html

# Importa los modelos que queremos administrar.
from .models import Categoria, Producto, Servicio


# ==========================================
# ADMINISTRACIÓN DE CATEGORÍAS
# ==========================================

# Esta clase personaliza cómo se administran las categorías.
# Hereda de admin.ModelAdmin para utilizar las herramientas de Django.
class CategoriaAdmin(admin.ModelAdmin):

    # Indica qué columnas aparecerán en la lista de categorías.
    # Controla qué columnas aparecen cuando entras al listado de productos.
    list_display = ("nombre", "descripcion")

    # Permite buscar categorías utilizando el campo nombre.
    # Agrega una caja de búsqueda en la parte superior del listado de categorías.
    search_fields = ("nombre",)


# ==========================================
# ADMINISTRACIÓN DE PRODUCTOS
# ==========================================

# Personaliza el panel administrativo de los productos.
class ProductoAdmin(admin.ModelAdmin):

    # Define las columnas que aparecen en el listado de productos.
    list_display = (
        "nombre",
        "categoria",
        "precio",
        "stock",
        "alerta_stock",
        "disponible"
    )

    # Crea filtros laterales para clasificar los productos.
    # Sirve para encontrar registros más fácilmente.
    list_filter = ("categoria", "disponible")

    # Permite buscar productos por su nombre o por el nombre de su categoría.
    search_fields = ("nombre", "categoria__nombre")

    # Permite modificar estos campos directamente desde el listado.
    list_editable = ("precio", "stock", "disponible")

    # Ordena los productos alfabéticamente por su nombre.
    ordering = ("nombre",)

    # Personaliza el nombre y el orden de la columna calculada.
    @admin.display(
        description="Estado del inventario",
        ordering="stock"
    )
    def alerta_stock(self, obj):

        # Si el inventario llegó a cero, muestra que está agotado.
        if obj.stock == 0:
            return format_html(
                '<span style="color: #b02a37; font-weight: bold;">{}</span>',
                "Agotado"
            )

        # Si quedan menos de cinco unidades, muestra una advertencia.
        if obj.stock < 5:
            return format_html(
                '<span style="color: #b45309; font-weight: bold;">¡Bajo stock! ({})</span>',
                obj.stock
            )

        # Si hay cinco o más unidades, muestra que hay existencias suficientes.
        return "Suficiente"


# ==========================================
# ADMINISTRACIÓN DE SERVICIOS
# ==========================================

# Personaliza la forma de administrar los servicios.
class ServicioAdmin(admin.ModelAdmin):

    # Define las columnas visibles en el listado de servicios.
    list_display = (
        "nombre",
        "tipo",
        "precio",
        "duracion_minutos",
        "activo"
    )

    # Permite filtrar los servicios por tipo y estado.
    list_filter = ("tipo", "activo")

    # Permite buscar servicios por su nombre.
    search_fields = ("nombre",)

    # Permite modificar el precio y el estado directamente desde el listado.
    list_editable = ("precio", "activo")


# ==========================================
# REGISTRO DE LOS MODELOS EN DJANGO ADMIN
# ==========================================

# Registra Categoria y le asigna su configuración administrativa.
admin.site.register(Categoria, CategoriaAdmin)

# Registra Producto y le asigna su configuración administrativa.
admin.site.register(Producto, ProductoAdmin)

# Registra Servicio y le asigna su configuración administrativa.
admin.site.register(Servicio, ServicioAdmin)