"""
Módulo para exportar resultados estadísticos a diferentes formatos
Soporta exportación a PDF, Excel e imágenes
"""

import io
import base64
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
    Image as RLImage,
    PageBreak,
)
from reportlab.lib.enums import TA_CENTER
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.drawing.image import Image as XLImage
from django.http import HttpResponse


def exportar_a_pdf(distribucion, datos_originales, graficos, dataset_nombre="Dataset"):
    """
    Exporta los resultados a un archivo PDF completo

    Args:
        distribucion: Diccionario con intervalos y estadísticas
        datos_originales: Lista con los datos originales
        graficos: Diccionario con imágenes en base64 de los gráficos
        dataset_nombre: Nombre del dataset

    Returns:
        HttpResponse con el PDF
    """
    buffer = io.BytesIO()

    # Crear el documento PDF
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30,
    )

    # Contenedor para los elementos del PDF
    elementos = []

    # Estilos
    estilos = getSampleStyleSheet()
    estilo_titulo = ParagraphStyle(
        "CustomTitle",
        parent=estilos["Heading1"],
        fontSize=24,
        textColor=colors.HexColor("#0d6efd"),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName="Helvetica-Bold",
    )

    estilo_subtitulo = ParagraphStyle(
        "CustomSubtitle",
        parent=estilos["Heading2"],
        fontSize=16,
        textColor=colors.HexColor("#0d6efd"),
        spaceAfter=12,
        spaceBefore=12,
        fontName="Helvetica-Bold",
    )

    estilo_normal = estilos["Normal"]

    # Título principal
    elementos.append(
        Paragraph("Análisis Estadístico de Distribución de Frecuencias", estilo_titulo)
    )
    elementos.append(Spacer(1, 12))

    # Información del dataset
    elementos.append(Paragraph(f"<b>Dataset:</b> {dataset_nombre}", estilo_normal))
    elementos.append(
        Paragraph(
            f"<b>Fecha de generación:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}",
            estilo_normal,
        )
    )
    elementos.append(Spacer(1, 20))

    # Estadísticas generales
    elementos.append(Paragraph("Estadísticas Descriptivas", estilo_subtitulo))

    estadisticas = distribucion["estadisticas"]
    datos_stats = [
        ["Estadística", "Valor"],
        ["Total de datos", str(estadisticas["total_datos"])],
        ["Mínimo", str(estadisticas["minimo"])],
        ["Máximo", str(estadisticas["maximo"])],
        ["Rango", str(estadisticas["rango"])],
        ["Media", str(estadisticas["media"])],
        ["Mediana", str(estadisticas["mediana"])],
        ["Moda", str(estadisticas["moda"])],
        ["Varianza", str(estadisticas["varianza"])],
        ["Desviación Estándar", str(estadisticas["desviacion_estandar"])],
        ["Coeficiente de Variación", f"{estadisticas['coeficiente_variacion']}%"],
        ["Número de Intervalos", str(estadisticas["num_intervalos"])],
        ["Amplitud de Intervalo", str(estadisticas["amplitud_intervalo"])],
        ["Método Usado", estadisticas["metodo_usado"].capitalize()],
    ]

    tabla_stats = Table(datos_stats, colWidths=[3 * inch, 2 * inch])
    tabla_stats.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0d6efd")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 12),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                ("BACKGROUND", (0, 1), (-1, -1), colors.beige),
                ("TEXTCOLOR", (0, 1), (-1, -1), colors.black),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 1), (-1, -1), 10),
                ("GRID", (0, 0), (-1, -1), 1, colors.black),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
            ]
        )
    )

    elementos.append(tabla_stats)
    elementos.append(Spacer(1, 20))

    # Datos originales (primeros 50 para no sobrecargar)
    elementos.append(Paragraph("Datos Originales", estilo_subtitulo))
    datos_texto = ", ".join([str(d) for d in datos_originales[:50]])
    if len(datos_originales) > 50:
        datos_texto += f"... ({len(datos_originales) - 50} más)"
    elementos.append(Paragraph(datos_texto, estilo_normal))
    elementos.append(Spacer(1, 20))

    # Tabla de distribución de frecuencias
    elementos.append(PageBreak())
    elementos.append(
        Paragraph("Tabla de Distribución de Frecuencias", estilo_subtitulo)
    )

    intervalos = distribucion["intervalos"]
    datos_tabla = [
        [
            "N°",
            "Lím. Inf.",
            "Lím. Sup.",
            "Frecuencia",
            "Punto Medio",
            "Frec. Relativa",
            "Frec. Acum. Ant.",
            "Frec. Acum. Post.",
        ]
    ]

    for intervalo in intervalos:
        datos_tabla.append(
            [
                str(intervalo["numero"]),
                str(intervalo["limite_inferior"]),
                str(intervalo["limite_superior"]),
                str(intervalo["frecuencia"]),
                str(intervalo["punto_medio"]),
                f"{intervalo['frecuencia_relativa']:.4f}",
                str(intervalo["frecuencia_acumulada_anterior"]),
                str(intervalo["frecuencia_acumulada_posterior"]),
            ]
        )

    tabla_freq = Table(datos_tabla, colWidths=[0.5 * inch] * 8)
    tabla_freq.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0d6efd")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 9),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                ("BACKGROUND", (0, 1), (-1, -1), colors.beige),
                ("TEXTCOLOR", (0, 1), (-1, -1), colors.black),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 1), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 1, colors.black),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
            ]
        )
    )

    elementos.append(tabla_freq)
    elementos.append(Spacer(1, 20))

    # Gráficos
    elementos.append(PageBreak())
    elementos.append(Paragraph("Gráficos de Frecuencia", estilo_subtitulo))

    for nombre, grafico_b64 in graficos.items():
        if grafico_b64:
            # Decodificar imagen base64
            img_data = base64.b64decode(grafico_b64)
            img_buffer = io.BytesIO(img_data)

            # Crear imagen para ReportLab
            img = RLImage(img_buffer, width=5 * inch, height=2.5 * inch)
            elementos.append(img)
            elementos.append(Spacer(1, 15))

    # Construir PDF
    doc.build(elementos)

    # Preparar respuesta HTTP
    buffer.seek(0)
    response = HttpResponse(buffer, content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="analisis_estadistico_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf"'
    )

    return response


def exportar_a_excel(
    distribucion, datos_originales, graficos, dataset_nombre="Dataset"
):
    """
    Exporta los resultados a un archivo Excel completo

    Args:
        distribucion: Diccionario con intervalos y estadísticas
        datos_originales: Lista con los datos originales
        graficos: Diccionario con imágenes en base64 de los gráficos
        dataset_nombre: Nombre del dataset

    Returns:
        HttpResponse con el archivo Excel
    """
    # Crear libro de Excel
    wb = openpyxl.Workbook()

    # Estilos
    encabezado_fill = PatternFill(
        start_color="0D6EFD", end_color="0D6EFD", fill_type="solid"
    )
    encabezado_font = Font(bold=True, color="FFFFFF", size=12)
    titulo_font = Font(bold=True, size=14, color="0D6EFD")
    borde = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    # Hoja 1: Estadísticas y Datos
    ws1 = wb.active
    ws1.title = "Estadísticas y Datos"

    # Título
    ws1["A1"] = "ANÁLISIS ESTADÍSTICO DE DISTRIBUCIÓN DE FRECUENCIAS"
    ws1["A1"].font = Font(bold=True, size=16, color="0D6EFD")
    ws1.merge_cells("A1:D1")
    ws1["A1"].alignment = Alignment(horizontal="center")

    # Información del dataset
    ws1["A3"] = "Dataset:"
    ws1["B3"] = dataset_nombre
    ws1["A4"] = "Fecha:"
    ws1["B4"] = datetime.now().strftime("%d/%m/%Y %H:%M")

    # Estadísticas descriptivas
    ws1["A6"] = "ESTADÍSTICAS DESCRIPTIVAS"
    ws1["A6"].font = titulo_font
    ws1.merge_cells("A6:B6")

    estadisticas = distribucion["estadisticas"]
    stats_data = [
        ["Estadística", "Valor"],
        ["Total de datos", estadisticas["total_datos"]],
        ["Mínimo", estadisticas["minimo"]],
        ["Máximo", estadisticas["maximo"]],
        ["Rango", estadisticas["rango"]],
        ["Media", estadisticas["media"]],
        ["Mediana", estadisticas["mediana"]],
        ["Moda", str(estadisticas["moda"])],
        ["Varianza", estadisticas["varianza"]],
        ["Desviación Estándar", estadisticas["desviacion_estandar"]],
        ["Coeficiente de Variación (%)", estadisticas["coeficiente_variacion"]],
        ["Número de Intervalos", estadisticas["num_intervalos"]],
        ["Amplitud de Intervalo", estadisticas["amplitud_intervalo"]],
        ["Método Usado", estadisticas["metodo_usado"].capitalize()],
    ]

    for i, fila in enumerate(stats_data, start=7):
        ws1[f"A{i}"] = fila[0]
        ws1[f"B{i}"] = fila[1]
        ws1[f"A{i}"].border = borde
        ws1[f"B{i}"].border = borde

        if i == 7:  # Encabezado
            ws1[f"A{i}"].fill = encabezado_fill
            ws1[f"B{i}"].fill = encabezado_fill
            ws1[f"A{i}"].font = encabezado_font
            ws1[f"B{i}"].font = encabezado_font

    # Datos originales
    fila_datos = len(stats_data) + 9
    ws1[f"A{fila_datos}"] = "DATOS ORIGINALES"
    ws1[f"A{fila_datos}"].font = titulo_font
    ws1.merge_cells(f"A{fila_datos}:D{fila_datos}")

    fila_datos += 1
    ws1[f"A{fila_datos}"] = "Datos"
    ws1[f"A{fila_datos}"].fill = encabezado_fill
    ws1[f"A{fila_datos}"].font = encabezado_font

    for i, dato in enumerate(datos_originales, start=fila_datos + 1):
        ws1[f"A{i}"] = dato

    # Ajustar anchos de columna
    ws1.column_dimensions["A"].width = 30
    ws1.column_dimensions["B"].width = 20

    # Hoja 2: Tabla de Distribución de Frecuencias
    ws2 = wb.create_sheet("Tabla de Frecuencias")

    ws2["A1"] = "TABLA DE DISTRIBUCIÓN DE FRECUENCIAS"
    ws2["A1"].font = Font(bold=True, size=16, color="0D6EFD")
    ws2.merge_cells("A1:H1")
    ws2["A1"].alignment = Alignment(horizontal="center")

    # Encabezados
    encabezados = [
        "N°",
        "Límite Inferior",
        "Límite Superior",
        "Frecuencia",
        "Punto Medio",
        "Frec. Relativa",
        "Frec. Acum. Anterior",
        "Frec. Acum. Posterior",
    ]

    for col, encabezado in enumerate(encabezados, start=1):
        celda = ws2.cell(row=3, column=col)
        celda.value = encabezado
        celda.fill = encabezado_fill
        celda.font = encabezado_font
        celda.border = borde
        celda.alignment = Alignment(horizontal="center")

    # Datos de intervalos
    intervalos = distribucion["intervalos"]
    for i, intervalo in enumerate(intervalos, start=4):
        ws2.cell(row=i, column=1, value=intervalo["numero"]).border = borde
        ws2.cell(row=i, column=2, value=intervalo["limite_inferior"]).border = borde
        ws2.cell(row=i, column=3, value=intervalo["limite_superior"]).border = borde
        ws2.cell(row=i, column=4, value=intervalo["frecuencia"]).border = borde
        ws2.cell(row=i, column=5, value=intervalo["punto_medio"]).border = borde
        ws2.cell(row=i, column=6, value=intervalo["frecuencia_relativa"]).border = borde
        ws2.cell(
            row=i, column=7, value=intervalo["frecuencia_acumulada_anterior"]
        ).border = borde
        ws2.cell(
            row=i, column=8, value=intervalo["frecuencia_acumulada_posterior"]
        ).border = borde

        # Centrar valores
        for col in range(1, 9):
            ws2.cell(row=i, column=col).alignment = Alignment(horizontal="center")

    # Ajustar anchos
    for col in range(1, 9):
        ws2.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 18

    # Hoja 3: Gráficos
    ws3 = wb.create_sheet("Gráficos")

    ws3["A1"] = "GRÁFICOS DE FRECUENCIA"
    ws3["A1"].font = Font(bold=True, size=16, color="0D6EFD")
    ws3.merge_cells("A1:F1")
    ws3["A1"].alignment = Alignment(horizontal="center")

    # Insertar gráficos
    fila_actual = 3
    for nombre, grafico_b64 in graficos.items():
        if grafico_b64:
            # Decodificar imagen base64
            img_data = base64.b64decode(grafico_b64)
            img_buffer = io.BytesIO(img_data)

            # Guardar temporalmente como imagen
            img = XLImage(img_buffer)
            img.width = 600
            img.height = 300

            # Insertar en Excel
            ws3.add_image(img, f"A{fila_actual}")
            fila_actual += 18  # Espacio para la siguiente imagen

    # Guardar en buffer
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    # Preparar respuesta HTTP
    response = HttpResponse(
        buffer,
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = (
        f'attachment; filename="analisis_estadistico_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx"'
    )

    return response


def exportar_imagenes(graficos):
    """
    Exporta los gráficos como imágenes PNG en un archivo ZIP

    Args:
        graficos: Diccionario con imágenes en base64 de los gráficos

    Returns:
        HttpResponse con archivo ZIP conteniendo las imágenes
    """
    import zipfile

    buffer = io.BytesIO()

    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for nombre, grafico_b64 in graficos.items():
            if grafico_b64:
                # Decodificar imagen base64
                img_data = base64.b64decode(grafico_b64)

                # Agregar al ZIP
                nombre_archivo = (
                    f"{nombre}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                )
                zip_file.writestr(nombre_archivo, img_data)

    buffer.seek(0)

    # Preparar respuesta HTTP
    response = HttpResponse(buffer, content_type="application/zip")
    response["Content-Disposition"] = (
        f'attachment; filename="graficos_{datetime.now().strftime("%Y%m%d_%H%M%S")}.zip"'
    )

    return response


def exportar_a_csv(distribucion, datos_originales, graficos, dataset_nombre="Dataset"):
    """
    Exporta los resultados a CSV (texto plano). Incluye estadísticas y la tabla de frecuencias.

    Returns:
        HttpResponse con el CSV
    """
    import csv

    buffer = io.StringIO()
    writer = csv.writer(buffer)

    # Cabecera
    writer.writerow(["ANALISIS ESTADISTICO DE DISTRIBUCION DE FRECUENCIAS"])
    writer.writerow(["Dataset:", dataset_nombre])
    writer.writerow(["Fecha de generación:", datetime.now().strftime("%d/%m/%Y %H:%M")])
    writer.writerow([])

    # Estadísticas
    writer.writerow(["ESTADISTICAS DESCRIPTIVAS"])
    estadisticas = distribucion["estadisticas"]
    writer.writerow(["Estadística", "Valor"])
    writer.writerow(["Total de datos", estadisticas["total_datos"]])
    writer.writerow(["Mínimo", estadisticas["minimo"]])
    writer.writerow(["Máximo", estadisticas["maximo"]])
    writer.writerow(["Rango", estadisticas["rango"]])
    writer.writerow(["Media", estadisticas["media"]])
    writer.writerow(["Mediana", estadisticas["mediana"]])
    writer.writerow(["Moda", estadisticas["moda"]])
    writer.writerow(["Varianza", estadisticas["varianza"]])
    writer.writerow(["Desviación Estándar", estadisticas["desviacion_estandar"]])
    writer.writerow(["Coeficiente de Variación (%)", estadisticas["coeficiente_variacion"]])
    writer.writerow(["Número de Intervalos", estadisticas["num_intervalos"]])
    writer.writerow(["Amplitud de Intervalo", estadisticas["amplitud_intervalo"]])
    writer.writerow(["Método Usado", estadisticas["metodo_usado"].capitalize()])
    writer.writerow([])

    # Datos originales (primeros 200 caracteres)
    writer.writerow(["DATOS ORIGINALES (parcial)"])
    datos_texto = ", ".join([str(d) for d in datos_originales[:200]])
    if len(datos_originales) > 200:
        datos_texto += f"... ({len(datos_originales) - 200} más)"
    writer.writerow([datos_texto])
    writer.writerow([])

    # Tabla de distribución
    writer.writerow(["TABLA DE DISTRIBUCION DE FRECUENCIAS"])
    encabezados = [
        "N°",
        "Lím. Inf.",
        "Lím. Sup.",
        "Frecuencia",
        "Punto Medio",
        "Frec. Relativa",
        "Frec. Acum. Ant.",
        "Frec. Acum. Post.",
    ]
    writer.writerow(encabezados)

    for intervalo in distribucion["intervalos"]:
        writer.writerow([
            intervalo["numero"],
            intervalo["limite_inferior"],
            intervalo["limite_superior"],
            intervalo["frecuencia"],
            intervalo["punto_medio"],
            f"{intervalo['frecuencia_relativa']:.6f}",
            intervalo["frecuencia_acumulada_anterior"],
            intervalo["frecuencia_acumulada_posterior"],
        ])

    # Preparar respuesta
    contenido = buffer.getvalue()
    response = HttpResponse(contenido, content_type="text/csv")
    response["Content-Disposition"] = (
        f'attachment; filename="analisis_estadistico_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'
    )
    return response
