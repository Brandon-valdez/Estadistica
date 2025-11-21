from django.urls import path
from .views import (
    IndexView,
    SeleccionarTipoEntradaView,
    EntradaManualView,
    CargaCSVView,
    CargaPDFView,
    CargaExcelView,
    AnalizarDatasetView,
    EliminarDatasetView,
    VerDatosView,
    ExportarPDFView,
    ExportarExcelView,
    ExportarCSVView,
    ExportarImagenesView,
)

urlpatterns = [
    path("", IndexView.as_view(), name="index"),
    path(
        "seleccionar-tipo/",
        SeleccionarTipoEntradaView.as_view(),
        name="seleccionar_tipo",
    ),
    path("entrada-manual/", EntradaManualView.as_view(), name="entrada_manual"),
    path("carga-csv/", CargaCSVView.as_view(), name="carga_csv"),
    path("carga-pdf/", CargaPDFView.as_view(), name="carga_pdf"),
    path("carga-excel/", CargaExcelView.as_view(), name="carga_excel"),
    path("analizar/<int:pk>/", AnalizarDatasetView.as_view(), name="analizar_dataset"),
    path("eliminar/<int:pk>/", EliminarDatasetView.as_view(), name="eliminar_dataset"),
    path("ver-datos/<int:pk>/", VerDatosView.as_view(), name="ver_datos"),
    path("exportar-pdf/<int:pk>/", ExportarPDFView.as_view(), name="exportar_pdf"),
    path(
        "exportar-excel/<int:pk>/", ExportarExcelView.as_view(), name="exportar_excel"
    ),
    path("exportar-csv/<int:pk>/", ExportarCSVView.as_view(), name="exportar_csv"),
    path(
        "exportar-imagenes/<int:pk>/",
        ExportarImagenesView.as_view(),
        name="exportar_imagenes",
    ),
]
