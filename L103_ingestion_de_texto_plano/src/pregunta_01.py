def pregunta_01():
    """
    El archivo `data/clusters_report.txt` es un reporte de clústeres de
    palabras clave pensado para ser leído por una persona, no por un programa:
    los encabezados ocupan varias líneas, las columnas están alineadas con
    espacios y la lista de palabras clave de un clúster continúa en las líneas
    siguientes.

    Su tarea es convertir ese reporte en un DataFrame de Pandas con una fila
    por clúster y las columnas:

    - `cluster`: número del clúster, como entero.
    - `cantidad_de_palabras_clave`: como entero.
    - `porcentaje_de_palabras_clave`: como número decimal; por ejemplo, el
      texto `15,9 %` debe quedar como `15.9`.
    - `principales_palabras_clave`: todas las palabras clave del clúster en un
      solo texto, separadas por una coma y un único espacio.

    Retorne el DataFrame.

    Ejemplo del formato de la respuesta (se omite la última columna):

           cluster  cantidad_de_palabras_clave  porcentaje_de_palabras_clave
        0        1                         105                          15.9
        1        2                         102                          15.4
        ...
    """

import re

import pandas as pd


def pregunta_01():
    with open("data/clusters_report.txt", encoding="utf-8") as f:
        lineas = f.read().splitlines()

    registros = []
    for linea in lineas:
        # Una línea nueva de clúster empieza con el número del clúster,
        # la cantidad y el porcentaje (ej. "1  105  15,9 %  texto...")
        m = re.match(r"^\s*(\d+)\s+(\d+)\s+(\d+,\d+)\s*%\s*(.*)$", linea)
        if m:
            cluster, cantidad, porcentaje, texto = m.groups()
            registros.append(
                {
                    "cluster": int(cluster),
                    "cantidad_de_palabras_clave": int(cantidad),
                    "porcentaje_de_palabras_clave": float(porcentaje.replace(",", ".")),
                    "principales_palabras_clave": texto.strip(),
                }
            )
        elif registros and linea.strip() and not set(linea.strip()) <= {"-"}:
            # Línea de continuación: pertenece al último clúster leído
            registros[-1]["principales_palabras_clave"] += " " + linea.strip()

    for r in registros:
        texto = re.sub(r"\s+", " ", r["principales_palabras_clave"]).strip()
        texto = texto.rstrip(".")
        # Una coma y un único espacio entre palabras clave
        r["principales_palabras_clave"] = ", ".join(
            p.strip() for p in texto.split(",") if p.strip()
        )

    return pd.DataFrame(registros)
