def pregunta_02():
    """
    Cuente cuántos registros hay para cada letra de la primera columna
    (`letter`). Retorne una lista de tuplas `(letra, cantidad)` ordenada
    alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 8), ("B", 7), ("C", 5), ...]
    """


import gzip
from collections import defaultdict


def pregunta_02():
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as f:
        lineas = [l.rstrip("\n").split("\t") for l in f if l.strip()]
    conteo = defaultdict(int)
    for c in lineas:
        conteo[c[0]] += 1
    return sorted(conteo.items())
