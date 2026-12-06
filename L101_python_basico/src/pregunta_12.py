def pregunta_12():
    """
    Para cada letra de la primera columna (`letter`), sume todos los valores
    numéricos de los pares `clave:valor` de la quinta columna (`metrics`).
    Retorne un diccionario `{letra: suma}` con las letras en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"A": 177, "B": 187, "C": 114, ...}
    """

import gzip
from collections import defaultdict


def pregunta_12():
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as f:
        lineas = [l.rstrip("\n").split("\t") for l in f if l.strip()]
    sumas = defaultdict(int)
    for c in lineas:
        for par in c[4].split(","):
            sumas[c[0]] += int(par.split(":")[1])
    return dict(sorted(sumas.items()))
