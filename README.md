# Sistema de Análisis Estadístico - Distribución de Frecuencias

## 📊 Descripción del Proyecto

Aplicación web desarrollada en Django que permite analizar datos numéricos y generar automáticamente tablas de distribución de frecuencias por intervalos de clase.

## ✨ Objetivos Cumplidos

### ✅ Objetivo 1: Entrada de Datos
- **Entrada Manual**: Ingresa datos escribiéndolos directamente (separados por comas, espacios o saltos de línea)
- **Carga de CSV**: Importa datos desde archivos CSV con opciones avanzadas:
  - Detección automática de separadores
  - Selección de columnas específicas
  - Soporte para encabezados
  - Múltiples formatos de separación (coma, punto y coma, tabulador)
- **Carga de Excel**: Importa datos desde archivos Excel (.xlsx, .xls) con opciones avanzadas:
  - Selección de hojas de cálculo (por índice o nombre)
  - Selección de columnas específicas
  - Soporte para encabezados
  - Múltiples hojas en un mismo archivo

### ✅ Objetivo 2: Cálculos Automáticos
El sistema calcula automáticamente:
- **Intervalos de Clase**: Usando reglas de Sturges, Scott o manual
- **Frecuencia Absoluta (f)**: Cantidad de datos en cada intervalo
- **Frecuencia Relativa (fr)**: Proporción de datos en cada intervalo
- **Frecuencia Porcentual (%)**: Porcentaje de datos en cada intervalo
- **Frecuencia Acumulada (F)**: Suma acumulativa de frecuencias
- **Frecuencia Relativa Acumulada**: Suma acumulativa de frecuencias relativas

### 📈 Estadísticas Adicionales
- Media, mediana y moda
- Varianza y desviación estándar
- Coeficiente de variación
- Rango, mínimo y máximo
- Marca de clase y amplitud de intervalos

## 🛠️ Tecnologías Utilizadas

### Backend
- **Django 5.2.7**: Framework web principal
- **Python 3.13**: Lenguaje de programación
- **NumPy**: Cálculos numéricos y estadísticos
- **Pandas**: Análisis de datos
- **SQLite**: Base de datos

### Frontend
- **Bootstrap 5**: Framework CSS responsive
- **Bootstrap Icons**: Iconos
- **HTML5/CSS3**: Estructura y estilos

## 📦 Instalación y Configuración

### Requisitos Previos
- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Windows PowerShell

### ⚠️ Importante
Este proyecto **DEBE ejecutarse dentro de un entorno virtual** para evitar conflictos de dependencias. Todos los comandos utilizan `.\venv\Scripts\python.exe` para garantizar el uso del entorno virtual correcto.

### Pasos de Instalación

1. **Navegar al directorio del proyecto**
   ```powershell
   cd "c: tu ruta del proyecto"
   ```

2. **Configurar política de ejecución** (si es necesario)
   ```powershell
   # En Windows PowerShell - Solo ejecutar si hay problemas con scripts
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force
   ```

3. **Crear entorno virtual**
   ```powershell
   # Crear nuevo entorno virtual
   python -m venv venv
   ```

4. **Activar el entorno virtual**
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

5. **Instalar dependencias**
   ```powershell
   # Actualizar pip
   .\venv\Scripts\python.exe -m pip install --upgrade pip
   
   # Instalar todas las dependencias desde requirements.txt
   .\venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

5. **Aplicar migraciones**
   ```powershell
   .\venv\Scripts\python.exe manage.py makemigrations
   .\venv\Scripts\python.exe manage.py migrate
   ```

6. **Iniciar el servidor**
   ```powershell
   .\venv\Scripts\python.exe manage.py runserver
   ```

7. **Abrir en el navegador**
   ```
   http://127.0.0.1:8000/
   ```

### Comandos Rápidos para Uso Diario

Una vez configurado el proyecto, para uso diario solo necesitas:

```powershell
# 1. Navegar al directorio del proyecto
cd "tu ruta\a\Estadistica"

# 2. Iniciar el servidor (usando el entorno virtual)
.\venv\Scripts\python.exe manage.py runserver

# 3. Abrir en navegador: http://127.0.0.1:8000/
```

**Para detener el servidor:** Presiona `Ctrl+C` en la terminal.

### 🔧 Solución de Problemas Comunes

#### Error: "cannot be loaded. The file is not digitally signed"
```powershell
# Ejecutar este comando para permitir scripts locales:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force
```

#### Error: "ModuleNotFoundError"
```powershell
# Asegúrate de usar el entorno virtual correcto:
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

#### El servidor no inicia
```powershell
# Verifica que estés en el directorio correcto:
cd "c:\Users\admin\Desktop\Estadistica"

# Verifica las migraciones:
.\venv\Scripts\python.exe manage.py migrate
```

### Comandos de Administración

```powershell
# Crear superusuario para el admin
.\venv\Scripts\python.exe manage.py createsuperuser

# Hacer migraciones (si modificas models.py)
.\venv\Scripts\python.exe manage.py makemigrations
.\venv\Scripts\python.exe manage.py migrate

# Recopilar archivos estáticos (para producción)
.\venv\Scripts\python.exe manage.py collectstatic
```

## 🚀 Uso de la Aplicación

### 1. Crear un Dataset

#### Opción A: Entrada Manual
1. Click en "Crear Nuevo Dataset"
2. Selecciona "Ingresar Manualmente"
3. Ingresa el nombre del dataset
4. Escribe los números en el área de texto (ejemplos):
   ```
   12, 15, 18, 20, 22, 25, 28, 30, 33, 35
   ```
   O en líneas separadas:
   ```
   12
   15
   18
   20
   ```
5. Selecciona el método para calcular intervalos
6. Click en "Crear Dataset y Analizar"

#### Opción B: Cargar CSV
1. Click en "Crear Nuevo Dataset"
2. Selecciona "Cargar Archivo CSV"
3. Sube tu archivo CSV (se incluye `datos_ejemplo.csv` para pruebas)
4. Configura las opciones:
   - Separador de columnas
   - Columna específica (opcional)
   - Si tiene encabezados
5. Click en "Cargar y Analizar"

#### Opción C: Cargar Excel
1. Click en "Crear Nuevo Dataset"
2. Selecciona "Cargar Archivo Excel"
3. Sube tu archivo Excel (.xlsx o .xls)
4. Configura las opciones:
   - Hoja de cálculo (índice o nombre)
   - Columna específica (opcional)
   - Si tiene encabezados
5. Click en "Cargar y Analizar"

### 2. Ver Resultados

La página de análisis muestra:
- **Estadísticas Descriptivas**: Media, mediana, moda, desviación estándar, etc.
- **Tabla de Distribución de Frecuencias** completa con todos los cálculos
- Opciones para ver datos originales, imprimir o eliminar

### 3. Métodos de Cálculo de Intervalos

- **Sturges**: `k = 1 + 3.322 × log₁₀(n)` - Recomendado para la mayoría de casos
- **Scott**: Basado en la desviación estándar - Para datos con distribución normal
- **Manual**: Tú eliges el número de intervalos - Para control total

## 📁 Estructura del Proyecto

```
Estadistica/
├── app/
│   ├── models.py          # Modelo DatasetEstadistica
│   ├── forms.py           # Formularios de entrada
│   ├── views.py           # Vistas de la aplicación
│   ├── urls.py            # Rutas de la aplicación
│   ├── utils.py           # Funciones de cálculo estadístico
│   ├── admin.py           # Configuración del admin
│   ├── templates/app/     # Plantillas HTML
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── seleccionar_tipo.html
│   │   ├── entrada_manual.html
│   │   ├── carga_csv.html
│   │   ├── analizar.html
│   │   └── ver_datos.html
│   └── migrations/
├── estadistica/
│   ├── settings.py        # Configuración de Django
│   ├── urls.py            # URLs principales
│   └── wsgi.py
├── media/                 # Archivos CSV subidos
├── db.sqlite3            # Base de datos
├── manage.py
├── datos_ejemplo.csv     # Archivo CSV de ejemplo
└── README.md
```

## 📊 Ejemplo de Tabla de Frecuencias

Para los datos: 12, 15, 18, 20, 22, 25, 28, 30, 33, 35

| Intervalo | Lím. Inf | Lím. Sup | Marca Clase | f | fr | % | F |
|-----------|----------|----------|-------------|---|-----|-----|---|
| 1 | 12.0 | 17.6 | 14.8 | 2 | 0.20 | 20% | 2 |
| 2 | 17.6 | 23.2 | 20.4 | 3 | 0.30 | 30% | 5 |
| 3 | 23.2 | 28.8 | 26.0 | 2 | 0.20 | 20% | 7 |
| 4 | 28.8 | 34.4 | 31.6 | 2 | 0.20 | 20% | 9 |
| 5 | 34.4 | 40.0 | 37.2 | 1 | 0.10 | 10% | 10 |
| **TOTAL** | | | | **10** | **1.00** | **100%** | |

## 🔍 Características Técnicas

### Modelo de Datos
- Almacenamiento en JSON de datos numéricos
- Soporte para archivos CSV con FileField
- Validación de datos en formularios
- Métodos para cálculos estadísticos

### Formularios Inteligentes
- Validación de entrada de datos
- Detección automática de formato CSV
- Soporte para múltiples separadores
- Manejo de errores amigable

### Cálculos Estadísticos
- Implementación de reglas de Sturges y Scott
- Cálculo preciso de frecuencias
- Estadísticas descriptivas completas
- Manejo de datos con NumPy

## 🎨 Interfaz de Usuario

- Diseño responsive (móvil, tablet, desktop)
- Bootstrap 5 para estilos modernos
- Iconos de Bootstrap Icons
- Navegación intuitiva
- Mensajes de feedback al usuario
- Función de impresión

## 📝 Notas Adicionales

- Los archivos CSV deben estar en formato UTF-8
- Tamaño máximo de archivo: 5MB
- Se requieren mínimo 3 datos para análisis
- Los datos pueden ser enteros o decimales
- Soporta números negativos

## 🔧 Administración

Accede al panel de administración en: `http://127.0.0.1:8000/admin/`

Para crear un superusuario:
```powershell
.\venv\Scripts\python.exe manage.py createsuperuser
```

## 📄 Licencia

Proyecto educativo para análisis estadístico.

## 👨‍💻 Desarrollo

Desarrollado con Django siguiendo las mejores prácticas:
- Class-based views
- Template inheritance
- Form validation
- Model relationships
- Clean architecture

---

**¡El proyecto está completo y listo para usar!** 🎉

Visita http://127.0.0.1:8000/ para comenzar a analizar tus datos.
