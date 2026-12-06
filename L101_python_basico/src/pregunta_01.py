

import gzip


def pregunta_01():
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as f:
        lineas = [l.rstrip("\n").split("\t") for l in f if l.strip()]
    return sum(int(c[1]) for c in lineas)
