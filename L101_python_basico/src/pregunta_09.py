def pregunta_09():
    """
    Cuente cuántas veces aparece cada clave en la quinta columna (`metrics`)
    de todo el archivo. Retorne un diccionario `{clave: cantidad}` con las
    claves en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"aaa": 13, "bbb": 16, "ccc": 23, ...}
    """

import gzip
from collections import defaultdict


def pregunta_09():
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as f:
        lineas = [l.rstrip("\n").split("\t") for l in f if l.strip()]
    conteo = defaultdict(int)
    for c in lineas:
        for par in c[4].split(","):
            conteo[par.split(":")[0]] += 1
    return dict(sorted(conteo.items()))
