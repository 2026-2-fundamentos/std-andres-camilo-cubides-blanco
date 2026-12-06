def pregunta_01():
    """
    El archivo `data/solicitudes_de_credito.csv.gz` contiene las solicitudes de
    un programa de crédito, pero llegó sucio: tiene una columna de índice que
    no pertenece a los datos, registros duplicados, registros incompletos y
    valores que representan lo mismo escritos de formas distintas en los
    campos de texto, las fechas, el estrato y el monto.

    Su tarea es limpiarlo y guardar el resultado en
    `submission/solicitudes_de_credito.csv`, usando punto y coma (`;`) como
    separador y sin el índice de Pandas.

    El archivo limpio debe cumplir lo siguiente:

    - Contiene solamente las nueve columnas `sexo`, `tipo_de_emprendimiento`,
      `idea_negocio`, `barrio`, `estrato`, `comuna_ciudadano`,
      `fecha_de_beneficio`, `monto_del_credito` y `línea_credito`, en ese
      orden.
    - Los campos de texto están en minúsculas y sus palabras separadas por
      espacios.
    - `estrato` y `monto_del_credito` son números enteros, sin símbolos ni
      separadores de miles.
    - Todas las fechas de `fecha_de_beneficio` usan un mismo formato, por
      ejemplo `AAAA-MM-DD`.
    - No hay registros incompletos. La única excepción es
      `comuna_ciudadano`: sus valores faltantes son parte de los datos
      originales y deben conservarse.
    - No hay registros duplicados.

    Ejemplo del formato del archivo:

        sexo;tipo_de_emprendimiento;idea_negocio;barrio;estrato;...
        femenino;comercio;almacen de ropa en;los cerros el vergel;2;...
        ...
    """

import os

import pandas as pd


def pregunta_01():
    df = pd.read_csv("data/solicitudes_de_credito.csv.gz", sep=";", index_col=0)

    # Texto: minúsculas, guiones y guiones bajos como espacios, sin espacios sobrantes
    columnas_texto = [
        "sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "línea_credito",
    ]
    for col in columnas_texto:
        df[col] = (
            df[col]
            .str.lower()
            .str.replace(r"[_\-]", " ", regex=True)
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )

    # Estrato: entero (ej. "02" -> 2)
    df["estrato"] = df["estrato"].astype(int)

    # Monto: quitar "$", comas, espacios y decimales ".00"; dejar entero
    df["monto_del_credito"] = (
        df["monto_del_credito"]
        .astype(str)
        .str.replace(r"[$\s,]", "", regex=True)
        .str.replace(r"\.00$", "", regex=True)
        .astype(int)
    )

    # Fechas: AAAA/MM/DD o DD/MM/AAAA (con o sin cero en el día) -> AAAA-MM-DD
    fechas = df["fecha_de_beneficio"].astype(str).str.strip()
    es_anio_primero = fechas.str.match(r"^\d{4}/")
    parte1 = pd.to_datetime(fechas[es_anio_primero], format="%Y/%m/%d")
    parte2 = pd.to_datetime(fechas[~es_anio_primero], format="%d/%m/%Y")
    df["fecha_de_beneficio"] = pd.concat([parte1, parte2]).sort_index().dt.strftime("%Y-%m-%d")

    # Eliminar registros incompletos, excepto por comuna_ciudadano
    obligatorias = [c for c in df.columns if c != "comuna_ciudadano"]
    df = df.dropna(subset=obligatorias)

    # Eliminar duplicados (después de normalizar)
    df = df.drop_duplicates()

    df = df[
        [
            "sexo",
            "tipo_de_emprendimiento",
            "idea_negocio",
            "barrio",
            "estrato",
            "comuna_ciudadano",
            "fecha_de_beneficio",
            "monto_del_credito",
            "línea_credito",
        ]
    ]

    os.makedirs("submission", exist_ok=True)
    df.to_csv("submission/solicitudes_de_credito.csv", sep=";", index=False)
