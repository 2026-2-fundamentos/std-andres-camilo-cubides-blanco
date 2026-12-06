def pregunta_11():
    """
    La cuarta columna (`codes`) contiene letras minúsculas separadas por
    comas. Para cada una de esas letras, sume los valores de la segunda
    columna (`value`) de los registros en los que aparece. Retorne un
    diccionario `{letra: suma}` con las letras en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"a": 122, "b": 49, "c": 91, ...}
    """

import gzip
from collections import defaultdict


def pregunta_11():
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as f:
        lineas = [l.rstrip("\n").split("\t") for l in f if l.strip()]
    sumas = defaultdict(int)
    for c in lineas:
        for codigo in c[3].split(","):
            sumas[codigo] += int(c[1])
    return dict(sorted(sumas.items()))
