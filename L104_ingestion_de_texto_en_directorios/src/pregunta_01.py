def pregunta_01():
    """
    Las frases de este laboratorio no están en una tabla, sino en miles de
    archivos de texto organizados en carpetas. Dentro de `data/` hay dos
    carpetas, `train/` y `test/`, y cada una contiene las carpetas
    `negative/`, `neutral/` y `positive/`. Cada archivo `.txt` contiene una
    frase, y la carpeta donde se encuentra indica su sentimiento.

    Su tarea es construir un dataset para cada división y guardarlo en:

    - `submission/train_dataset.csv`
    - `submission/test_dataset.csv`

    Cada archivo debe tener dos columnas: `phrase`, con el texto de la frase,
    y `target`, con el nombre de la carpeta de sentimiento (`negative`,
    `neutral` o `positive`). Recorra las carpetas y los archivos en orden
    alfabético, de modo que el resultado sea siempre el mismo. No guarde el
    índice de Pandas en el CSV.

    Ejemplo del formato de cada archivo:

        phrase,target
        "The real estate company posted a net loss ...",negative
        ...
        "Cardona slowed her vehicle , turned around ...",neutral
        ...
    """

import os

import pandas as pd


def pregunta_01():
    os.makedirs("submission", exist_ok=True)

    for division in ["train", "test"]:
        frases = []
        targets = []

        ruta_division = os.path.join("data", division)
        for sentimiento in sorted(os.listdir(ruta_division)):
            ruta_sentimiento = os.path.join(ruta_division, sentimiento)
            if not os.path.isdir(ruta_sentimiento):
                continue

            for nombre in sorted(os.listdir(ruta_sentimiento)):
                if not nombre.endswith(".txt"):
                    continue
                ruta_archivo = os.path.join(ruta_sentimiento, nombre)
                with open(ruta_archivo, encoding="utf-8") as f:
                    frases.append(f.read().strip())
                targets.append(sentimiento)

        df = pd.DataFrame({"phrase": frases, "target": targets})
        df.to_csv(f"submission/{division}_dataset.csv", index=False)
