from django.db import models
from django.core.validators import MinValueValidator
import json


class DatasetEstadistica(models.Model):
    """
    Modelo para almacenar datasets de datos numéricos
    Soporta entrada manual y desde archivo CSV
    """

    METODO_CHOICES = [
        ("sturges", "Regla de Sturges"),
        ("scott", "Regla de Scott"),
        ("manual", "Manual"),
    ]

    TIPO_ENTRADA_CHOICES = [
        ("manual", "Entrada Manual"),
        ("csv", "Archivo CSV"),
        ("pdf", "Archivo PDF"),
        ("excel", "Archivo Excel"),
    ]

    nombre = models.CharField(
        max_length=200, help_text="Nombre descriptivo del dataset"
    )
    descripcion = models.TextField(
        blank=True, null=True, help_text="Descripción opcional del dataset"
    )
    datos_json = models.TextField(help_text="Datos almacenados en formato JSON")
    tipo_entrada = models.CharField(
        max_length=10,
        choices=TIPO_ENTRADA_CHOICES,
        default="manual",
        help_text="Método de entrada de datos",
    )
    archivo_csv = models.FileField(
        upload_to="datasets/",
        blank=True,
        null=True,
        help_text="Archivo CSV cargado (si aplica)",
    )

    archivo_pdf = models.FileField(
        upload_to="datasets/",
        blank=True,
        null=True,
        help_text="Archivo PDF cargado (si aplica)",
    )

    archivo_excel = models.FileField(
        upload_to="datasets/",
        blank=True,
        null=True,
        help_text="Archivo Excel cargado (si aplica)",
    )

    # Configuración de intervalos
    num_intervalos = models.IntegerField(
        default=5,
        validators=[MinValueValidator(2)],
        help_text="Número de intervalos para la distribución de frecuencias",
    )
    metodo_intervalos = models.CharField(
        max_length=20,
        choices=METODO_CHOICES,
        default="sturges",
        help_text="Método para calcular el número de intervalos",
    )

    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Dataset Estadística"
        verbose_name_plural = "Datasets Estadística"
        ordering = ["-fecha_creacion"]

    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_entrada_display()})"

    def get_datos(self):
        """Retorna los datos como lista de Python"""
        try:
            return json.loads(self.datos_json)
        except json.JSONDecodeError:
            return []

    def set_datos(self, datos_list):
        """Guarda una lista de números como JSON"""
        self.datos_json = json.dumps(datos_list)

    def cantidad_datos(self):
        """Retorna la cantidad de datos en el dataset"""
        return len(self.get_datos())
