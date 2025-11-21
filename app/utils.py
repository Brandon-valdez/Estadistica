"""
Utilidades para cálculos estadísticos
Calcula intervalos de clase y frecuencias (absoluta, relativa y acumulada)
"""

import numpy as np
import math

def calcular_numero_intervalos(datos, metodo="sturges", num_manual=None):
    """
    Calcula el número de intervalos según diferentes métodos

    Args:
        datos: Array de numpy con los datos
        metodo: 'sturges', 'scott' o 'manual'
        num_manual: Número de intervalos si metodo='manual'

    Returns:
        Número de intervalos (entero)
    """
    n = len(datos)

    if metodo == "sturges":
        # Regla de Sturges: k = 1 + 3.322 * log10(n)
        k = math.ceil(1 + 3.322 * math.log10(n))
    elif metodo == "scott":
        # Regla de Scott: h = 3.5 * σ / n^(1/3)
        h = 3.5 * np.std(datos) / (n ** (1 / 3))
        rango = datos.max() - datos.min()
        k = math.ceil(rango / h) if h > 0 else 5
    else:  # manual
        k = num_manual or 5

    # Asegurar un mínimo de 2 intervalos y máximo razonable
    k = max(2, min(k, 20))

    return k


def calcular_distribucion_frecuencias(datos, num_intervalos=None, metodo="sturges"):
    """
    Calcula la tabla completa de distribución de frecuencias

    Args:
        datos: Lista o array con los datos numéricos
        num_intervalos: Número de intervalos (usado si metodo='manual')
        metodo: Método para calcular intervalos ('sturges', 'scott', 'manual')

    Returns:
        Diccionario con:
        - intervalos: Lista de diccionarios con información de cada intervalo
        - estadisticas: Estadísticas generales del dataset
    """
    # Convertir a numpy array y ORDENAR de menor a mayor
    datos_originales = np.array(datos, dtype=float)
    datos = np.sort(datos_originales)  # Ordenar datos
    n = len(datos)

    if n < 2:
        return {
            "intervalos": [],
            "estadisticas": {},
            "error": "Se necesitan al menos 2 datos",
        }

    # Determinar si los datos son todos enteros
    son_enteros = np.all(datos == np.floor(datos))

    # Calcular número de intervalos
    k = calcular_numero_intervalos(datos, metodo, num_intervalos)

    # Calcular límites
    min_val = float(datos.min())
    max_val = float(datos.max())

    # Amplitud de cada intervalo
    amplitud = (max_val - min_val) / k if max_val != min_val else 1

    # Si los datos son enteros, redondear la amplitud hacia arriba
    if son_enteros:
        amplitud = math.ceil(amplitud)

    # Construir intervalos
    intervalos = []
    frecuencia_acumulada_posterior = 0

    # Primer paso: calcular todas las frecuencias
    frecuencias_temp = []
    for i in range(k):
        lim_inf = min_val + i * amplitud
        lim_sup = min_val + (i + 1) * amplitud

        # Contar frecuencia absoluta
        if i == k - 1:  # Último intervalo incluye el límite superior
            frecuencia = int(np.sum((datos >= lim_inf) & (datos <= lim_sup)))
        else:
            frecuencia = int(np.sum((datos >= lim_inf) & (datos < lim_sup)))

        frecuencias_temp.append(frecuencia)

    # Segundo paso: construir intervalos con todas las frecuencias acumuladas
    for i in range(k):
        # Límites del intervalo
        lim_inf = min_val + i * amplitud
        lim_sup = min_val + (i + 1) * amplitud

        # Punto medio (marca de clase)
        punto_medio = (lim_inf + lim_sup) / 2

        # Frecuencia del intervalo actual
        frecuencia = frecuencias_temp[i]

        # Frecuencia relativa (sin porcentaje)
        frecuencia_relativa = frecuencia / n

        # Frecuencia acumulada anterior (menor que)
        frecuencia_acumulada_anterior = sum(frecuencias_temp[:i])

        # Frecuencia acumulada posterior (menor o igual que)
        frecuencia_acumulada_posterior = sum(frecuencias_temp[: i + 1])

        # Formatear valores según si son enteros o decimales
        if son_enteros:
            lim_inf_fmt = int(lim_inf)
            lim_sup_fmt = int(lim_sup)
            punto_medio_fmt = round(punto_medio, 2)  # Punto medio puede ser decimal
            amplitud_fmt = int(amplitud)
        else:
            lim_inf_fmt = round(lim_inf, 2)
            lim_sup_fmt = round(lim_sup, 2)
            punto_medio_fmt = round(punto_medio, 2)
            amplitud_fmt = round(amplitud, 2)

        intervalos.append(
            {
                "numero": i + 1,
                "limite_inferior": lim_inf_fmt,
                "limite_superior": lim_sup_fmt,
                "frecuencia": frecuencia,
                "punto_medio": punto_medio_fmt,
                "frecuencia_relativa": round(frecuencia_relativa, 4),  # Sin porcentaje
                "frecuencia_acumulada_anterior": frecuencia_acumulada_anterior,
                "frecuencia_acumulada_posterior": frecuencia_acumulada_posterior,
                # Mantener campos adicionales para compatibilidad
                "amplitud": amplitud_fmt,
                "marca_clase": punto_medio_fmt,
                "frecuencia_absoluta": frecuencia,
            }
        )

    # Estadísticas generales
    if son_enteros:
        estadisticas = {
            "total_datos": n,
            "minimo": int(min_val),
            "maximo": int(max_val),
            "rango": int(max_val - min_val),
            "amplitud_intervalo": int(amplitud),
            "num_intervalos": k,
            "media": round(float(np.mean(datos)), 2),
            "mediana": round(float(np.median(datos)), 2),
            "moda": calcular_moda(datos),
            "varianza": round(float(np.var(datos, ddof=1)), 2),  # Varianza muestral
            "desviacion_estandar": round(
                float(np.std(datos, ddof=1)), 2
            ),  # Desviación muestral
            "coeficiente_variacion": round(
                float(np.std(datos, ddof=1) / np.mean(datos) * 100), 2
            )
            if np.mean(datos) != 0
            else 0,
            "metodo_usado": metodo,
        }
    else:
        estadisticas = {
            "total_datos": n,
            "minimo": round(min_val, 2),
            "maximo": round(max_val, 2),
            "rango": round(max_val - min_val, 2),
            "amplitud_intervalo": round(amplitud, 2),
            "num_intervalos": k,
            "media": round(float(np.mean(datos)), 2),
            "mediana": round(float(np.median(datos)), 2),
            "moda": calcular_moda(datos),
            "varianza": round(float(np.var(datos, ddof=1)), 2),  # Varianza muestral
            "desviacion_estandar": round(
                float(np.std(datos, ddof=1)), 2
            ),  # Desviación muestral
            "coeficiente_variacion": round(
                float(np.std(datos, ddof=1) / np.mean(datos) * 100), 2
            )
            if np.mean(datos) != 0
            else 0,
            "metodo_usado": metodo,
        }

    return {"intervalos": intervalos, "estadisticas": estadisticas}


def calcular_moda(datos):
    """
    Calcula la moda de un conjunto de datos

    Returns:
        Valor de la moda o mensaje si no hay moda única
    """
    valores, frecuencias = np.unique(datos, return_counts=True)
    max_freq = frecuencias.max()

    if max_freq == 1:
        return "No hay moda (todos los valores son únicos)"

    modas = valores[frecuencias == max_freq]

    # Determinar si los valores son enteros
    son_enteros = np.all(modas == np.floor(modas))

    if len(modas) > 5:
        return "Multimodal (más de 5 modas)"
    elif len(modas) > 1:
        if son_enteros:
            return f"Multimodal: {', '.join(map(str, modas.astype(int)))}"
        else:
            return f"Multimodal: {', '.join(map(str, np.round(modas, 2)))}"
    else:
        if son_enteros:
            return int(modas[0])
        else:
            return round(float(modas[0]), 2)


def obtener_datos_para_grafico(distribucion):
    """
    Prepara los datos en formato adecuado para generar gráficos

    Args:
        distribucion: Resultado de calcular_distribucion_frecuencias()

    Returns:
        Diccionario con datos formateados para gráficos
    """
    intervalos = distribucion["intervalos"]

    # Etiquetas para los intervalos
    labels = []
    for intervalo in intervalos:
        lim_inf = intervalo["limite_inferior"]
        lim_sup = intervalo["limite_superior"]
        labels.append(f"[{lim_inf}, {lim_sup})")

    # Última etiqueta incluye el límite superior
    if labels:
        ultimo = intervalos[-1]
        labels[-1] = f"[{ultimo['limite_inferior']}, {ultimo['limite_superior']}]"

    return {
        "labels": labels,
        "marcas_clase": [i["punto_medio"] for i in intervalos],
        "frecuencias_absolutas": [i["frecuencia"] for i in intervalos],
        "frecuencias_relativas": [i["frecuencia_relativa"] for i in intervalos],
        "frecuencias_porcentuales": [
            i["frecuencia_relativa"] * 100 for i in intervalos
        ],
        "frecuencias_acumuladas": [
            i["frecuencia_acumulada_posterior"] for i in intervalos
        ],
    }
