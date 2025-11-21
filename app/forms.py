"""
Formularios para entrada de datos (manual y CSV)
"""

from django import forms
from .models import DatasetEstadistica
import csv
import io
import re


class DatasetBaseForm(forms.ModelForm):
    """Formulario base para configuración del dataset"""

    class Meta:
        model = DatasetEstadistica
        fields = ["nombre", "descripcion", "num_intervalos", "metodo_intervalos"]
        widgets = {
            "nombre": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ej: Datos de ventas mensuales",
                    "required": True,
                }
            ),
            "descripcion": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Descripción opcional del dataset",
                }
            ),
            "num_intervalos": forms.NumberInput(
                attrs={"class": "form-control", "min": 2, "max": 20, "value": 5}
            ),
            "metodo_intervalos": forms.Select(attrs={"class": "form-select"}),
        }
        labels = {
            "nombre": "Nombre del Dataset",
            "descripcion": "Descripción",
            "num_intervalos": "Número de Intervalos (si es manual)",
            "metodo_intervalos": "Método para Calcular Intervalos",
        }


class EntradaManualForm(DatasetBaseForm):
    """Formulario para entrada manual de datos"""

    datos_input = forms.CharField(
        widget=forms.Textarea(
            attrs={
                "class": "form-control font-monospace",
                "rows": 10,
                "placeholder": "Ingresa los números separados por comas, espacios o saltos de línea.\n\nEjemplos válidos:\n12, 15, 18, 20, 22, 25, 28, 30, 33, 35\n\nO:\n12 15 18 20 22\n25 28 30 33 35\n\nTambién se aceptan números decimales:\n12.5, 15.3, 18.7, 20.1",
                "style": "font-family: monospace;",
            }
        ),
        label="Datos Numéricos",
        help_text="Puedes separar los números con comas, espacios o saltos de línea. Se aceptan números enteros y decimales.",
        required=True,
    )

    def clean_datos_input(self):
        """Valida y extrae números del texto ingresado"""
        datos_texto = self.cleaned_data["datos_input"]

        # Extraer todos los números (incluyendo negativos y decimales)
        # Patrón: opcionalmente un signo menos, seguido de dígitos, opcionalmente punto decimal y más dígitos
        patron = r"-?\d+\.?\d*"
        numeros_str = re.findall(patron, datos_texto)

        # Convertir a float, filtrando strings vacíos o solo signos
        datos = []
        for num_str in numeros_str:
            if num_str and num_str != "-" and num_str != ".":
                try:
                    datos.append(float(num_str))
                except ValueError:
                    pass

        # Validar cantidad mínima
        if len(datos) < 3:
            raise forms.ValidationError(
                f"Debes ingresar al menos 3 números. Solo se encontraron {len(datos)} número(s)."
            )

        return datos

    def clean_num_intervalos(self):
        """Valida el número de intervalos solo si el método es manual"""
        num_intervalos = self.cleaned_data.get("num_intervalos")
        metodo = self.data.get("metodo_intervalos", "sturges")

        if metodo == "manual" and (not num_intervalos or num_intervalos < 2):
            raise forms.ValidationError("Debes especificar al menos 2 intervalos")

        return num_intervalos

    def save(self, commit=True):
        """Guarda el dataset con los datos manuales"""
        instance = super().save(commit=False)
        instance.tipo_entrada = "manual"
        instance.set_datos(self.cleaned_data["datos_input"])

        if commit:
            instance.save()
        return instance


class CargaCSVForm(DatasetBaseForm):
    """Formulario para carga de datos desde archivo CSV"""

    archivo_csv = forms.FileField(
        widget=forms.FileInput(attrs={"class": "form-control", "accept": ".csv,.txt"}),
        label="Archivo CSV",
        help_text="Sube un archivo CSV o TXT con números. El archivo puede tener encabezados y múltiples columnas.",
        required=True,
    )

    columna_datos = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Ej: 0, 1, 2 o A, B, Ventas (opcional)",
            }
        ),
        label="Columna de Datos (opcional)",
        help_text="Especifica el índice numérico (0, 1, 2...) o nombre de la columna. Si se deja vacío, se tomarán todos los números.",
        required=False,
    )

    tiene_encabezado = forms.BooleanField(
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
        label="El archivo tiene encabezados (primera fila)",
        required=False,
        initial=True,
    )

    separador = forms.ChoiceField(
        choices=[
            (",", "Coma (,)"),
            (";", "Punto y coma (;)"),
            ("\t", "Tabulador"),
            (" ", "Espacio"),
            ("auto", "Detectar automáticamente"),
        ],
        widget=forms.Select(attrs={"class": "form-select"}),
        label="Separador de Columnas",
        initial="auto",
        required=False,
    )

    def clean_archivo_csv(self):
        """Valida el archivo"""
        archivo = self.cleaned_data["archivo_csv"]

        # Validar tamaño (máximo 5MB)
        if archivo.size > 5 * 1024 * 1024:
            raise forms.ValidationError("El archivo es muy grande. Tamaño máximo: 5MB")

        # Validar extensión
        nombre_archivo = archivo.name.lower()
        if not (nombre_archivo.endswith(".csv") or nombre_archivo.endswith(".txt")):
            raise forms.ValidationError("El archivo debe tener extensión .csv o .txt")

        return archivo

    def clean(self):
        """Procesa el archivo CSV y extrae los datos"""
        cleaned_data = super().clean()

        if "archivo_csv" not in cleaned_data:
            return cleaned_data

        archivo = cleaned_data["archivo_csv"]
        columna = cleaned_data.get("columna_datos", "").strip()
        tiene_encabezado = cleaned_data.get("tiene_encabezado", True)
        separador = cleaned_data.get("separador", "auto")

        try:
            # Leer el archivo
            archivo.seek(0)

            # Intentar diferentes codificaciones
            contenido = None
            for encoding in ["utf-8-sig", "utf-8", "latin-1", "cp1252"]:
                try:
                    contenido = archivo.read().decode(encoding)
                    break
                except UnicodeDecodeError:
                    archivo.seek(0)
                    continue

            if contenido is None:
                raise forms.ValidationError(
                    "No se pudo decodificar el archivo. Usa codificación UTF-8."
                )

            archivo.seek(0)  # Resetear para guardar después

            # Detectar separador si es automático
            if separador == "auto":
                try:
                    sniffer = csv.Sniffer()
                    muestra = "\n".join(contenido.split("\n")[:5])
                    separador = sniffer.sniff(muestra).delimiter
                except Exception:
                    separador = ","

            # Parsear CSV
            lector = csv.reader(io.StringIO(contenido), delimiter=separador)
            filas = list(lector)

            if not filas:
                raise forms.ValidationError("El archivo está vacío")

            # Saltar encabezado si existe
            inicio = 1 if tiene_encabezado else 0
            filas_datos = filas[inicio:]

            datos = []

            # Si se especificó una columna
            if columna:
                # Intentar como índice numérico
                try:
                    col_idx = int(columna)
                    for fila in filas_datos:
                        if len(fila) > col_idx:
                            try:
                                valor = fila[col_idx].strip().replace(",", ".")
                                datos.append(float(valor))
                            except (ValueError, IndexError):
                                pass
                except ValueError:
                    # Es un nombre de columna
                    if tiene_encabezado and filas:
                        encabezados = filas[0]
                        if columna in encabezados:
                            col_idx = encabezados.index(columna)
                            for fila in filas_datos:
                                if len(fila) > col_idx:
                                    try:
                                        valor = fila[col_idx].strip().replace(",", ".")
                                        datos.append(float(valor))
                                    except ValueError:
                                        pass
                        else:
                            raise forms.ValidationError(
                                f'No se encontró la columna "{columna}" en el archivo'
                            )
            else:
                # Tomar todos los números del archivo
                for fila in filas_datos:
                    for valor in fila:
                        try:
                            # Reemplazar coma por punto para decimales
                            valor_limpio = valor.strip().replace(",", ".")
                            if valor_limpio:
                                datos.append(float(valor_limpio))
                        except ValueError:
                            pass

            # Validar cantidad de datos
            if len(datos) < 3:
                raise forms.ValidationError(
                    f"No se encontraron suficientes datos numéricos en el archivo. "
                    f"Se requieren al menos 3 números, se encontraron {len(datos)}. "
                    f"Verifica el separador de columnas y que el archivo contenga números válidos."
                )

            cleaned_data["datos_procesados"] = datos

        except csv.Error as e:
            raise forms.ValidationError(f"Error al leer el archivo CSV: {str(e)}")
        except Exception as e:
            raise forms.ValidationError(f"Error procesando el archivo: {str(e)}")

        return cleaned_data

    def save(self, commit=True):
        """Guarda el dataset con los datos del CSV"""
        instance = super().save(commit=False)
        instance.tipo_entrada = "csv"
        instance.archivo_csv = self.cleaned_data["archivo_csv"]
        instance.set_datos(self.cleaned_data["datos_procesados"])

        if commit:
            instance.save()
        return instance


class CargaPDFForm(DatasetBaseForm):
    """Formulario para carga de datos desde archivo PDF

    Extrae texto del PDF y busca números en él. Requiere `PyPDF2`.
    """

    archivo_pdf = forms.FileField(
        widget=forms.FileInput(attrs={"class": "form-control", "accept": ".pdf"}),
        label="Archivo PDF",
        help_text="Sube un archivo PDF que contenga números (tablas o texto). Se intentará extraer los números automáticamente.",
        required=True,
    )

    def clean_archivo_pdf(self):
        archivo = self.cleaned_data["archivo_pdf"]

        # Validar tamaño (máximo 10MB)
        if archivo.size > 10 * 1024 * 1024:
            raise forms.ValidationError("El archivo es muy grande. Tamaño máximo: 10MB")

        nombre = archivo.name.lower()
        if not nombre.endswith(".pdf"):
            raise forms.ValidationError("El archivo debe tener extensión .pdf")

        return archivo

    def clean(self):
        cleaned_data = super().clean()

        if "archivo_pdf" not in cleaned_data:
            return cleaned_data

        archivo = cleaned_data["archivo_pdf"]

        try:
            # Leer contenido del PDF e intentar extraer texto
            archivo.seek(0)
            from PyPDF2 import PdfReader

            reader = PdfReader(archivo)
            texto = []
            for page in reader.pages:
                try:
                    texto.append(page.extract_text() or "")
                except Exception:
                    # Si una página falla, continuar
                    texto.append("")

            contenido = "\n".join(texto)

            # Buscar números en el texto
            import re

            patron = r"-?\d+\.?\d*"
            numeros_str = re.findall(patron, contenido)

            datos = []
            for num_str in numeros_str:
                if num_str and num_str != "-" and num_str != ".":
                    try:
                        datos.append(float(num_str))
                    except ValueError:
                        pass

            if len(datos) < 3:
                raise forms.ValidationError(
                    f"No se encontraron suficientes números en el PDF. Se requieren al menos 3, se encontraron {len(datos)}."
                )

            cleaned_data["datos_procesados"] = datos

        except Exception as e:
            raise forms.ValidationError(f"Error procesando el PDF: {str(e)}")

        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.tipo_entrada = "pdf"
        instance.archivo_pdf = self.cleaned_data["archivo_pdf"]
        instance.set_datos(self.cleaned_data["datos_procesados"])

        if commit:
            instance.save()
        return instance


class CargaExcelForm(DatasetBaseForm):
    """Formulario para carga de datos desde archivo Excel"""

    archivo_excel = forms.FileField(
        widget=forms.FileInput(
            attrs={"class": "form-control", "accept": ".xlsx,.xls"}
        ),
        label="Archivo Excel",
        help_text="Sube un archivo Excel (.xlsx o .xls) con números. El archivo puede tener encabezados y múltiples hojas.",
        required=True,
    )

    hoja = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Ej: 0, 1, Hoja1, Datos (opcional)",
            }
        ),
        label="Hoja de Cálculo (opcional)",
        help_text="Especifica el índice numérico (0, 1, 2...) o nombre de la hoja. Si se deja vacío, se usará la primera hoja.",
        required=False,
    )

    columna_datos = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Ej: 0, 1, 2 o A, B, Ventas (opcional)",
            }
        ),
        label="Columna de Datos (opcional)",
        help_text="Especifica el índice numérico (0, 1, 2...) o nombre de la columna. Si se deja vacío, se tomarán todos los números.",
        required=False,
    )

    tiene_encabezado = forms.BooleanField(
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
        label="La hoja tiene encabezados (primera fila)",
        required=False,
        initial=True,
    )

    def clean_archivo_excel(self):
        """Valida el archivo"""
        archivo = self.cleaned_data["archivo_excel"]

        # Validar tamaño (máximo 10MB)
        if archivo.size > 10 * 1024 * 1024:
            raise forms.ValidationError(
                "El archivo es muy grande. Tamaño máximo: 10MB"
            )

        # Validar extensión
        nombre_archivo = archivo.name.lower()
        if not (nombre_archivo.endswith(".xlsx") or nombre_archivo.endswith(".xls")):
            raise forms.ValidationError(
                "El archivo debe tener extensión .xlsx o .xls"
            )

        return archivo

    def clean(self):
        """Procesa el archivo Excel y extrae los datos"""
        cleaned_data = super().clean()

        if "archivo_excel" not in cleaned_data:
            return cleaned_data

        archivo = cleaned_data["archivo_excel"]
        hoja_nombre = cleaned_data.get("hoja", "").strip()
        columna = cleaned_data.get("columna_datos", "").strip()
        tiene_encabezado = cleaned_data.get("tiene_encabezado", True)

        try:
            # Leer el archivo Excel
            archivo.seek(0)
            import pandas as pd

            # Determinar qué hoja leer
            if hoja_nombre:
                # Intentar como índice numérico primero
                try:
                    hoja_idx = int(hoja_nombre)
                    df = pd.read_excel(
                        archivo, sheet_name=hoja_idx, header=0 if tiene_encabezado else None
                    )
                except ValueError:
                    # Es un nombre de hoja
                    df = pd.read_excel(
                        archivo, sheet_name=hoja_nombre, header=0 if tiene_encabezado else None
                    )
            else:
                # Usar la primera hoja
                df = pd.read_excel(archivo, sheet_name=0, header=0 if tiene_encabezado else None)

            archivo.seek(0)  # Resetear para guardar después

            datos = []

            # Si se especificó una columna
            if columna:
                # Intentar como índice numérico
                try:
                    col_idx = int(columna)
                    if col_idx < len(df.columns):
                        columna_datos = df.iloc[:, col_idx]
                        datos = columna_datos.dropna().tolist()
                    else:
                        raise forms.ValidationError(
                            f"El índice de columna {col_idx} está fuera de rango"
                        )
                except ValueError:
                    # Es un nombre de columna
                    if columna in df.columns:
                        datos = df[columna].dropna().tolist()
                    else:
                        raise forms.ValidationError(
                            f'No se encontró la columna "{columna}" en la hoja'
                        )
            else:
                # Tomar todos los números de todas las columnas
                for col in df.columns:
                    try:
                        # Intentar convertir la columna a numérico
                        columna_numerica = pd.to_numeric(df[col], errors="coerce")
                        valores = columna_numerica.dropna().tolist()
                        datos.extend(valores)
                    except Exception:
                        pass

            # Convertir todos los valores a float y filtrar
            datos_limpios = []
            for valor in datos:
                try:
                    datos_limpios.append(float(valor))
                except (ValueError, TypeError):
                    pass

            # Validar cantidad de datos
            if len(datos_limpios) < 3:
                raise forms.ValidationError(
                    f"No se encontraron suficientes datos numéricos en el archivo. "
                    f"Se requieren al menos 3 números, se encontraron {len(datos_limpios)}. "
                    f"Verifica que el archivo contenga números válidos."
                )

            cleaned_data["datos_procesados"] = datos_limpios

        except ImportError:
            raise forms.ValidationError(
                "No se puede procesar archivos Excel. Instala openpyxl: pip install openpyxl"
            )
        except ValueError as e:
            raise forms.ValidationError(f"Error al leer el archivo Excel: {str(e)}")
        except Exception as e:
            raise forms.ValidationError(f"Error procesando el archivo: {str(e)}")

        return cleaned_data

    def save(self, commit=True):
        """Guarda el dataset con los datos del Excel"""
        instance = super().save(commit=False)
        instance.tipo_entrada = "excel"
        instance.archivo_excel = self.cleaned_data["archivo_excel"]
        instance.set_datos(self.cleaned_data["datos_procesados"])

        if commit:
            instance.save()
        return instance
