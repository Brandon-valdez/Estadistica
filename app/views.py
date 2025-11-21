from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib import messages
from .models import DatasetEstadistica
from .forms import EntradaManualForm, CargaCSVForm, CargaPDFForm, CargaExcelForm
from .utils import calcular_distribucion_frecuencias, obtener_datos_para_grafico
from .graficos import generar_todos_graficos
from .exportar import (
    exportar_a_pdf,
    exportar_a_excel,
    exportar_imagenes,
    exportar_a_csv,
)
import json


class IndexView(View):
    """Vista principal - lista de datasets"""

    def get(self, request):
        datasets = DatasetEstadistica.objects.all().order_by("-fecha_creacion")
        return render(request, "app/index.html", {"datasets": datasets})


class SeleccionarTipoEntradaView(View):
    """Vista para seleccionar el tipo de entrada de datos"""

    def get(self, request):
        return render(request, "app/seleccionar_tipo.html")


class EntradaManualView(View):
    """Vista para entrada manual de datos"""

    def get(self, request):
        form = EntradaManualForm()
        return render(request, "app/entrada_manual.html", {"form": form})

    def post(self, request):
        form = EntradaManualForm(request.POST)
        if form.is_valid():
            dataset = form.save()
            messages.success(
                request,
                f'Dataset "{dataset.nombre}" creado exitosamente con {dataset.cantidad_datos()} datos.',
            )
            return redirect("analizar_dataset", pk=dataset.pk)
        else:
            messages.error(request, "Por favor corrige los errores en el formulario.")
        return render(request, "app/entrada_manual.html", {"form": form})


class CargaCSVView(View):
    """Vista para carga de datos desde CSV"""

    def get(self, request):
        form = CargaCSVForm()
        return render(request, "app/carga_csv.html", {"form": form})

    def post(self, request):
        form = CargaCSVForm(request.POST, request.FILES)
        if form.is_valid():
            dataset = form.save()
            messages.success(
                request,
                f'Dataset "{dataset.nombre}" creado exitosamente con {dataset.cantidad_datos()} datos desde CSV.',
            )
            return redirect("analizar_dataset", pk=dataset.pk)
        else:
            messages.error(request, "Por favor corrige los errores en el formulario.")
        return render(request, "app/carga_csv.html", {"form": form})


class AnalizarDatasetView(View):
    """Vista para analizar y visualizar dataset con tabla de frecuencias"""

    def get(self, request, pk):
        dataset = get_object_or_404(DatasetEstadistica, pk=pk)
        datos = dataset.get_datos()

        # Calcular distribución de frecuencias
        distribucion = calcular_distribucion_frecuencias(
            datos,
            num_intervalos=dataset.num_intervalos,
            metodo=dataset.metodo_intervalos,
        )

        # Preparar datos para gráficos
        datos_grafico = obtener_datos_para_grafico(distribucion)

        # Generar gráficos
        graficos = generar_todos_graficos(distribucion, datos)

        context = {
            "dataset": dataset,
            "distribucion": distribucion,
            "datos_grafico": datos_grafico,
            "datos_json": json.dumps(datos),
            "datos_grafico_json": json.dumps(datos_grafico),
            "graficos": graficos,
        }

        return render(request, "app/analizar.html", context)


class EliminarDatasetView(View):
    """Vista para eliminar un dataset"""

    def post(self, request, pk):
        dataset = get_object_or_404(DatasetEstadistica, pk=pk)
        nombre = dataset.nombre
        dataset.delete()
        messages.success(request, f'Dataset "{nombre}" eliminado exitosamente.')
        return redirect("index")


class VerDatosView(View):
    """Vista para ver los datos crudos del dataset"""

    def get(self, request, pk):
        dataset = get_object_or_404(DatasetEstadistica, pk=pk)
        datos = dataset.get_datos()

        return render(
            request, "app/ver_datos.html", {"dataset": dataset, "datos": datos}
        )


class ExportarPDFView(View):
    """Vista para exportar análisis a PDF"""

    def get(self, request, pk):
        dataset = get_object_or_404(DatasetEstadistica, pk=pk)
        datos = dataset.get_datos()

        # Calcular distribución de frecuencias
        distribucion = calcular_distribucion_frecuencias(
            datos,
            num_intervalos=dataset.num_intervalos,
            metodo=dataset.metodo_intervalos,
        )

        # Generar gráficos
        graficos = generar_todos_graficos(distribucion, datos)

        # Exportar a PDF
        return exportar_a_pdf(distribucion, datos, graficos, dataset.nombre)


class ExportarExcelView(View):
    """Vista para exportar análisis a Excel"""

    def get(self, request, pk):
        dataset = get_object_or_404(DatasetEstadistica, pk=pk)
        datos = dataset.get_datos()

        # Calcular distribución de frecuencias
        distribucion = calcular_distribucion_frecuencias(
            datos,
            num_intervalos=dataset.num_intervalos,
            metodo=dataset.metodo_intervalos,
        )

        # Generar gráficos
        graficos = generar_todos_graficos(distribucion, datos)

        # Exportar a Excel
        return exportar_a_excel(distribucion, datos, graficos, dataset.nombre)


class ExportarImagenesView(View):
    """Vista para exportar gráficos como imágenes"""

    def get(self, request, pk):
        dataset = get_object_or_404(DatasetEstadistica, pk=pk)
        datos = dataset.get_datos()

        # Calcular distribución de frecuencias
        distribucion = calcular_distribucion_frecuencias(
            datos,
            num_intervalos=dataset.num_intervalos,
            metodo=dataset.metodo_intervalos,
        )

        # Generar gráficos
        graficos = generar_todos_graficos(distribucion, datos)

        # Exportar imágenes
        return exportar_imagenes(graficos)


class ExportarCSVView(View):
    """Vista para exportar análisis a CSV"""

    def get(self, request, pk):
        dataset = get_object_or_404(DatasetEstadistica, pk=pk)
        datos = dataset.get_datos()

        # Calcular distribución de frecuencias
        distribucion = calcular_distribucion_frecuencias(
            datos,
            num_intervalos=dataset.num_intervalos,
            metodo=dataset.metodo_intervalos,
        )

        # Generar gráficos (no se usan en CSV pero mantenemos compatibilidad)
        graficos = generar_todos_graficos(distribucion, datos)

        # Exportar a CSV
        return exportar_a_csv(distribucion, datos, graficos, dataset.nombre)


class CargaPDFView(View):
    """Vista para carga de datos desde PDF"""

    def get(self, request):
        form = CargaPDFForm()
        return render(request, "app/carga_pdf.html", {"form": form})

    def post(self, request):
        form = CargaPDFForm(request.POST, request.FILES)
        if form.is_valid():
            dataset = form.save()
            messages.success(
                request,
                f'Dataset "{dataset.nombre}" creado exitosamente con {dataset.cantidad_datos()} datos desde PDF.',
            )
            return redirect("analizar_dataset", pk=dataset.pk)
        else:
            messages.error(request, "Por favor corrige los errores en el formulario.")
        return render(request, "app/carga_pdf.html", {"form": form})


class CargaExcelView(View):
    """Vista para carga de datos desde Excel"""

    def get(self, request):
        form = CargaExcelForm()
        return render(request, "app/carga_excel.html", {"form": form})

    def post(self, request):
        form = CargaExcelForm(request.POST, request.FILES)
        if form.is_valid():
            dataset = form.save()
            messages.success(
                request,
                f'Dataset "{dataset.nombre}" creado exitosamente con {dataset.cantidad_datos()} datos desde Excel.',
            )
            return redirect("analizar_dataset", pk=dataset.pk)
        else:
            messages.error(request, "Por favor corrige los errores en el formulario.")
        return render(request, "app/carga_excel.html", {"form": form})
