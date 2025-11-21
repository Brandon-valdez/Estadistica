from django.contrib import admin
from .models import DatasetEstadistica


@admin.register(DatasetEstadistica)
class DatasetEstadisticaAdmin(admin.ModelAdmin):
    list_display = [
        "nombre",
        "tipo_entrada",
        "cantidad_datos",
        "metodo_intervalos",
        "fecha_creacion",
    ]
    list_filter = ["tipo_entrada", "metodo_intervalos", "fecha_creacion"]
    search_fields = ["nombre", "descripcion"]
    readonly_fields = ["fecha_creacion", "fecha_modificacion"]

    fieldsets = (
        ("Información General", {"fields": ("nombre", "descripcion", "tipo_entrada")}),
        ("Datos", {"fields": ("datos_json", "archivo_csv")}),
        (
            "Configuración de Intervalos",
            {"fields": ("metodo_intervalos", "num_intervalos")},
        ),
        (
            "Fechas",
            {
                "fields": ("fecha_creacion", "fecha_modificacion"),
                "classes": ("collapse",),
            },
        ),
    )
