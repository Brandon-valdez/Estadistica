"""
Generación de gráficos para análisis estadístico
- Gráfico de barras
- Gráfico circular (pastel)
- Histograma
"""

import matplotlib

matplotlib.use("Agg")  # Backend sin interfaz gráfica para servidor
import matplotlib.pyplot as plt
import io
import base64
import numpy as np

# Configuración global de estilo
plt.style.use("seaborn-v0_8-darkgrid")
plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["axes.facecolor"] = "#f8f9fa"
plt.rcParams["axes.edgecolor"] = "#dee2e6"
plt.rcParams["axes.linewidth"] = 1.2
plt.rcParams["grid.color"] = "#dee2e6"
plt.rcParams["grid.linestyle"] = "--"
plt.rcParams["grid.linewidth"] = 0.8
plt.rcParams["font.size"] = 10
plt.rcParams["axes.labelsize"] = 12
plt.rcParams["axes.titlesize"] = 14
plt.rcParams["xtick.labelsize"] = 10
plt.rcParams["ytick.labelsize"] = 10


def generar_grafico_barras(distribucion):
    """
    Genera un gráfico de barras de frecuencias mejorado

    Args:
        distribucion: Diccionario con intervalos y estadísticas

    Returns:
        String en base64 de la imagen PNG
    """
    intervalos = distribucion["intervalos"]
    estadisticas = distribucion["estadisticas"]

    # Preparar datos
    etiquetas = [
        f"[{i['limite_inferior']}, {i['limite_superior']})" for i in intervalos
    ]
    etiquetas[-1] = (
        f"[{intervalos[-1]['limite_inferior']}, {intervalos[-1]['limite_superior']}]"
    )

    frecuencias = [i["frecuencia"] for i in intervalos]

    # Crear figura con mejor proporción
    fig, ax = plt.subplots(figsize=(14, 7))
    fig.patch.set_facecolor("white")

    # Crear gradiente de colores de azul
    colores = plt.cm.Blues(np.linspace(0.4, 0.8, len(etiquetas)))

    # Crear barras con sombra
    barras = ax.bar(
        range(len(etiquetas)),
        frecuencias,
        color=colores,
        edgecolor="#0d6efd",
        linewidth=2,
        alpha=0.9,
        zorder=3,
    )

    # Añadir valores sobre las barras con mejor formato
    for i, (barra, freq) in enumerate(zip(barras, frecuencias)):
        altura = barra.get_height()
        ax.text(
            barra.get_x() + barra.get_width() / 2.0,
            altura,
            f"{freq}",
            ha="center",
            va="bottom",
            fontsize=11,
            fontweight="bold",
            color="#0d6efd",
            bbox=dict(
                boxstyle="round,pad=0.3",
                facecolor="white",
                edgecolor="#0d6efd",
                linewidth=1.5,
                alpha=0.8,
            ),
        )

    # Añadir línea de frecuencia media
    media_freq = np.mean(frecuencias)
    ax.axhline(
        y=media_freq,
        color="red",
        linestyle="--",
        linewidth=2,
        alpha=0.7,
        label=f"Media: {media_freq:.1f}",
        zorder=4,
    )

    # Mejorar etiquetas y títulos
    ax.set_xlabel("Intervalos de Clase", fontsize=13, fontweight="bold", color="#333")
    ax.set_ylabel("Frecuencia Absoluta", fontsize=13, fontweight="bold", color="#333")
    ax.set_title(
        f"Gráfico de Barras - Distribución de Frecuencias\nN = {estadisticas['total_datos']} datos",
        fontsize=15,
        fontweight="bold",
        color="#0d6efd",
        pad=20,
    )

    ax.set_xticks(range(len(etiquetas)))
    ax.set_xticklabels(etiquetas, rotation=45, ha="right", fontsize=10)

    # Mejorar grid
    ax.grid(axis="y", alpha=0.3, linestyle="--", linewidth=1, zorder=0)
    ax.set_axisbelow(True)

    # Añadir leyenda
    ax.legend(loc="upper right", framealpha=0.9, edgecolor="#dee2e6")

    # Ajustar límites para mejor visualización
    ax.set_ylim(0, max(frecuencias) * 1.15)

    plt.tight_layout()

    # Convertir a base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format="png", dpi=120, bbox_inches="tight", facecolor="white")
    buffer.seek(0)
    imagen_base64 = base64.b64encode(buffer.getvalue()).decode()
    plt.close()

    return imagen_base64

def generar_grafico_circular(distribucion):
    """
    Genera un gráfico circular (pastel) mejorado de frecuencias

    Args:
        distribucion: Diccionario con intervalos y estadísticas

    Returns:
        String en base64 de la imagen PNG
    """
    intervalos = distribucion["intervalos"]

    # Preparar datos
    etiquetas = [
        f"[{i['limite_inferior']}, {i['limite_superior']})" for i in intervalos
    ]
    etiquetas[-1] = (
        f"[{intervalos[-1]['limite_inferior']}, {intervalos[-1]['limite_superior']}]"
    )

    frecuencias = [i["frecuencia"] for i in intervalos]
    porcentajes = [i["frecuencia_relativa"] * 100 for i in intervalos]

    # Colores atractivos con gradiente
    colores = plt.cm.Set3(np.linspace(0, 1, len(etiquetas)))

    # Explotar la sección con mayor frecuencia
    max_idx = frecuencias.index(max(frecuencias))
    explode = [0.08 if i == max_idx else 0.02 for i in range(len(frecuencias))]

    # Crear figura con mejor disposición
    fig, ax = plt.subplots(figsize=(14, 8))
    fig.patch.set_facecolor("white")

    # Crear gráfico circular con sombra
    wedges, texts, autotexts = ax.pie(
        frecuencias,
        labels=None,  # Las etiquetas irán en la leyenda
        autopct=lambda pct: f"{pct:.1f}%\n({int(pct / 100 * sum(frecuencias))})",
        colors=colores,
        startangle=90,
        explode=explode,
        shadow=True,
        textprops={"fontsize": 10, "fontweight": "bold"},
        wedgeprops={"edgecolor": "white", "linewidth": 2.5, "alpha": 0.9},
    )

    # Mejorar el estilo del texto de porcentajes
    for autotext in autotexts:
        autotext.set_color("white")
        autotext.set_fontsize(9)
        autotext.set_bbox(
            dict(
                boxstyle="round,pad=0.3", facecolor="black", alpha=0.4, edgecolor="none"
            )
        )

    # Añadir título
    ax.set_title(
        "Gráfico Circular - Distribución de Frecuencias\nPorcentaje por Intervalo",
        fontsize=15,
        fontweight="bold",
        color="#0d6efd",
        pad=20,
    )

    # Crear leyenda mejorada
    etiquetas_leyenda = [
        f"{etiq}: {freq} ({pct:.1f}%)"
        for etiq, freq, pct in zip(etiquetas, frecuencias, porcentajes)
    ]
    ax.legend(
        etiquetas_leyenda,
        loc="center left",
        bbox_to_anchor=(1, 0, 0.5, 1),
        fontsize=9,
        framealpha=0.95,
        edgecolor="#dee2e6",
        title="Intervalos de Clase",
        title_fontsize=11,
    )

    plt.axis("equal")  # Para que el círculo sea circular
    plt.tight_layout()

    # Convertir a base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format="png", dpi=120, bbox_inches="tight", facecolor="white")
    buffer.seek(0)
    imagen_base64 = base64.b64encode(buffer.getvalue()).decode()
    plt.close()

    return imagen_base64


def generar_histograma(distribucion, datos_originales):
    """
    Genera un histograma mejorado con los datos originales y los intervalos

    Args:
        distribucion: Diccionario con intervalos y estadísticas
        datos_originales: Lista con los datos originales del dataset

    Returns:
        String en base64 de la imagen PNG
    """
    intervalos = distribucion["intervalos"]
    estadisticas = distribucion["estadisticas"]

    # Preparar límites de los intervalos
    limites = [i["limite_inferior"] for i in intervalos]
    limites.append(intervalos[-1]["limite_superior"])

    # Crear figura con mejor proporción
    fig, ax = plt.subplots(figsize=(14, 7))
    fig.patch.set_facecolor("white")

    # Crear histograma con gradiente de colores
    n, bins, patches = ax.hist(
        datos_originales,
        bins=limites,
        color="#198754",
        alpha=0.75,
        edgecolor="#0d6efd",
        linewidth=2,
        zorder=3,
    )

    # Aplicar gradiente de colores a las barras
    colores_grad = plt.cm.Greens(np.linspace(0.4, 0.8, len(patches)))
    for patch, color in zip(patches, colores_grad):
        patch.set_facecolor(color)

    # Añadir valores sobre las barras con mejor formato
    for i, (patch, freq) in enumerate(zip(patches, n)):
        altura = patch.get_height()
        if altura > 0:
            ax.text(
                patch.get_x() + patch.get_width() / 2.0,
                altura,
                f"{int(altura)}",
                ha="center",
                va="bottom",
                fontsize=11,
                fontweight="bold",
                color="#198754",
                bbox=dict(
                    boxstyle="round,pad=0.3",
                    facecolor="white",
                    edgecolor="#198754",
                    linewidth=1.5,
                    alpha=0.8,
                ),
            )

    # Añadir polígono de frecuencias mejorado
    puntos_medios = [i["punto_medio"] for i in intervalos]
    frecuencias = [i["frecuencia"] for i in intervalos]

    ax.plot(
        puntos_medios,
        frecuencias,
        color="#dc3545",
        linewidth=3,
        markersize=10,
        marker="o",
        markerfacecolor="#ffc107",
        markeredgecolor="#dc3545",
        markeredgewidth=2,
        label="Polígono de Frecuencias",
        zorder=4,
    )

    # Añadir línea de media
    media = estadisticas["media"]
    ax.axvline(
        x=media,
        color="purple",
        linestyle="--",
        linewidth=2.5,
        alpha=0.8,
        label=f"Media: {media:.2f}",
        zorder=5,
    )

    # Mejorar etiquetas y títulos
    ax.set_xlabel("Valores", fontsize=13, fontweight="bold", color="#333")
    ax.set_ylabel("Frecuencia Absoluta", fontsize=13, fontweight="bold", color="#333")
    ax.set_title(
        f"Histograma de Frecuencias con Polígono\nN = {estadisticas['total_datos']} datos | Media = {media:.2f}",
        fontsize=15,
        fontweight="bold",
        color="#0d6efd",
        pad=20,
    )

    # Mejorar grid
    ax.grid(axis="y", alpha=0.3, linestyle="--", linewidth=1, zorder=0)
    ax.set_axisbelow(True)

    # Añadir leyenda mejorada
    ax.legend(loc="upper right", framealpha=0.95, edgecolor="#dee2e6", fontsize=10)

    # Ajustar límites para mejor visualización
    ax.set_ylim(0, max(frecuencias) * 1.15)

    plt.tight_layout()

    # Convertir a base64
    buffer = io.BytesIO()
    plt.savefig(buffer, format="png", dpi=120, bbox_inches="tight", facecolor="white")
    buffer.seek(0)
    imagen_base64 = base64.b64encode(buffer.getvalue()).decode()
    plt.close()

    return imagen_base64


def generar_todos_graficos(distribucion, datos_originales):
    """
    Genera todos los gráficos y los devuelve en un diccionario

    Args:
        distribucion: Diccionario con intervalos y estadísticas
        datos_originales: Lista con los datos originales del dataset

    Returns:
        Diccionario con las imágenes en base64 de cada gráfico
    """
    return {
        "grafico_barras": generar_grafico_barras(distribucion),
        "grafico_circular": generar_grafico_circular(distribucion),
        "histograma": generar_histograma(distribucion, datos_originales),
    }
