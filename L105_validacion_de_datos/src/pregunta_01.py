def main():
    """
    Antes de limpiar o analizar un conjunto de datos, un analista debe
    documentar qué problemas tiene. En este laboratorio usted no va a limpiar
    `data/ventas.csv.gz`: va a construir un reporte de calidad que deje evidencia
    de sus problemas, tal como están en el archivo.

    Lea `data/ventas.csv.gz` sin modificar sus valores. Para trabajar con los
    encabezados, normalícelos: páselos a minúsculas, elimine los espacios al
    inicio y al final (y cualquier marca BOM) y reemplace los espacios
    internos por `_`. Las columnas requeridas son `supplier_id`, `supplier`,
    `country`, `city`, `purchase_date`, `amount`, `discount`, `weight`,
    `units`, `unit_price` y `contact_email`.

    Escriba el reporte en `submission/data_quality_report.json` con estas
    claves:

    - `row_count`: cantidad de filas de datos.
    - `column_count`: cantidad de columnas.
    - `missing_required_columns`: lista ordenada de columnas requeridas que no
      están en el archivo.
    - `unexpected_columns`: lista ordenada de columnas del archivo que no son
      requeridas.
    - `duplicate_row_count`: cantidad de filas idénticas a una fila anterior.
    - `duplicate_supplier_id_row_count`: cantidad de filas cuyo `supplier_id`
      aparece más de una vez (cuente todas esas filas, no solo las
      repetidas).
    - `missing_value_count_by_column`: diccionario con la cantidad de valores
      faltantes de cada columna. Considere faltantes las celdas vacías y las
      que contienen `N/A`.
    - `invalid_email_count`: cantidad de valores de `contact_email` que no
      tienen la forma `usuario@dominio.extension`.
    - `invalid_unit_count`: cantidad de valores numéricos de `units` que no son
      enteros positivos. Los valores faltantes no se cuentan aquí.
    - `country_values`: lista ordenada de los valores distintos de `country`,
      escritos exactamente como aparecen en el archivo.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "row_count": 103,
          "column_count": 11,
          "missing_required_columns": [],
          ...
          "country_values": [" Colombia ", "CO", ...]
        }
    """

import csv
import gzip
import json
import os
import re

REQUIRED = [
    "supplier_id", "supplier", "country", "city", "purchase_date",
    "amount", "discount", "weight", "units", "unit_price", "contact_email",
]


def _normalizar(nombre):
    nombre = nombre.replace("\ufeff", "").strip().lower()
    return nombre.replace(" ", "_")


def _es_faltante(valor):
    return valor.strip() in ("", "N/A")


def main():
    # utf-8-sig elimina el BOM; csv maneja las comillas y las comas internas
    with gzip.open("data/ventas.csv.gz", "rt", encoding="utf-8-sig", newline="") as f:
        filas = list(csv.reader(f))

    columnas = [_normalizar(c) for c in filas[0]]
    datos = filas[1:]
    pos = {c: i for i, c in enumerate(columnas)}

    # Filas idénticas a una fila anterior
    vistas = set()
    duplicadas = 0
    for fila in datos:
        clave = tuple(fila)
        if clave in vistas:
            duplicadas += 1
        vistas.add(clave)

    # Filas cuyo supplier_id aparece más de una vez
    duplicados_id = 0
    if "supplier_id" in pos:
        conteo = {}
        for fila in datos:
            v = fila[pos["supplier_id"]]
            conteo[v] = conteo.get(v, 0) + 1
        duplicados_id = sum(n for n in conteo.values() if n > 1)

    # Faltantes por columna
    faltantes = {
        c: sum(1 for fila in datos if _es_faltante(fila[i]))
        for c, i in pos.items()
    }

    # Correos inválidos
    patron = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    emails_invalidos = 0
    if "contact_email" in pos:
        emails_invalidos = sum(
            1 for fila in datos if not patron.match(fila[pos["contact_email"]].strip())
        )

    # Units numéricos que no son enteros positivos
    unidades_invalidas = 0
    if "units" in pos:
        for fila in datos:
            v = fila[pos["units"]].strip()
            if _es_faltante(v):
                continue
            try:
                n = float(v)
            except ValueError:
                continue
            if n <= 0 or n != int(n):
                unidades_invalidas += 1

    paises = []
    if "country" in pos:
        paises = sorted({fila[pos["country"]] for fila in datos})

    reporte = {
        "row_count": len(datos),
        "column_count": len(columnas),
        "missing_required_columns": sorted(set(REQUIRED) - set(columnas)),
        "unexpected_columns": sorted(set(columnas) - set(REQUIRED)),
        "duplicate_row_count": duplicadas,
        "duplicate_supplier_id_row_count": duplicados_id,
        "missing_value_count_by_column": faltantes,
        "invalid_email_count": emails_invalidos,
        "invalid_unit_count": unidades_invalidas,
        "country_values": paises,
    }

    os.makedirs("submission", exist_ok=True)
    with open("submission/data_quality_report.json", "w", encoding="utf-8") as f:
        json.dump(reporte, f, ensure_ascii=False, indent=2)

    return reporte
