import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una entidad pública recibe peticiones, quejas, reclamos y sugerencias
    (PQRS) por dos canales, la página web y las cartas, y la ley le da 15 días
    hábiles para responder cada una. Su tarea es medir si la entidad cumple
    ese plazo.

    Los archivos `data/historical_requests_web.csv.gz` y
    `data/historical_requests_letter.csv.gz` tienen una fila por solicitud
    recibida entre 2016 y 2021 por cada canal, con su identificador
    (`record_id`), la fecha de entrada (`in_date`), el día de la semana de
    entrada (`day_name`) y la fecha de respuesta (`out_date`). Si `out_date`
    está vacía, la solicitud todavía no ha sido respondida.

    Tenga en cuenta lo siguiente:

    - Algunas solicitudes aparecen repetidas: elimine las filas idénticas
      dentro de cada canal, para contar cada solicitud una sola vez. Las
      filas sin `record_id` son solicitudes válidas.
    - Llame `letter` al canal de las cartas y `web` al de la página web.
    - Los días hábiles de respuesta son los días de lunes a viernes
      posteriores a la fecha de entrada, hasta la fecha de respuesta
      incluida. Por ejemplo, una solicitud que entra un viernes y se responde
      el lunes siguiente tardó 1 día hábil. No considere los festivos.
    - Los días calendario de respuesta son la diferencia entre la fecha de
      respuesta y la de entrada.
    - Una solicitud cumple el plazo si fue respondida en 15 días hábiles o
      menos. Una solicitud pendiente no ha cumplido el plazo.
    - `on_time_rate` es la proporción de solicitudes que cumplen el plazo,
      sobre el total de solicitudes, incluidas las pendientes.
    - Las medianas de días se calculan solamente con las solicitudes
      respondidas.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `channel_summary.csv`, con una fila por canal, en orden alfabético:
       `channel`, `requests`, `answered`, `pending`,
       `median_business_days` y `on_time_rate`.

    2. `yearly_summary.csv`, con una fila por año de entrada y canal,
       ordenada por año y luego por canal: `year`, `channel`, `requests`,
       `pending` y `on_time_rate`.

    3. `entry_day_summary.csv`, con una fila por día de entrada, de lunes a
       domingo, con los dos canales juntos: `day_name`, `requests`,
       `median_calendar_days` y `median_business_days`.

    Observe en el tercer archivo cómo cambia la lectura del tiempo de
    respuesta según se cuenten días calendario o días hábiles.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `channel_summary.csv`:

        channel,requests,answered,pending,median_business_days,on_time_rate
        letter,28138,...
        ...
    """

import os

import numpy as np
import pandas as pd

DIAS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    # Leer cada canal, quitar filas idénticas y etiquetar el canal
    canales = {"letter": "letter", "web": "web"}
    partes = []
    for canal in canales:
        df = pd.read_csv(
            f"data/historical_requests_{canal}.csv.gz",
            parse_dates=["in_date", "out_date"],
        )
        df = df.drop_duplicates()
        df["channel"] = canal
        partes.append(df)
    df = pd.concat(partes, ignore_index=True)

    # Días calendario y días hábiles (lunes a viernes, después de la entrada
    # y hasta la respuesta incluida) solo para las solicitudes respondidas
    respondida = df["out_date"].notna()
    df["calendar_days"] = (df["out_date"] - df["in_date"]).dt.days

    business = pd.Series(np.nan, index=df.index)
    inicio = (df.loc[respondida, "in_date"] + pd.Timedelta(days=1)).values.astype(
        "datetime64[D]"
    )
    fin = (df.loc[respondida, "out_date"] + pd.Timedelta(days=1)).values.astype(
        "datetime64[D]"
    )
    business[respondida] = np.busday_count(inicio, fin)
    df["business_days"] = business

    # Cumple el plazo: respondida en 15 días hábiles o menos (pendiente = no cumple)
    df["on_time"] = df["business_days"] <= 15
    df["pending"] = ~respondida
    df["year"] = df["in_date"].dt.year

    # 1. Resumen por canal
    channel = (
        df.groupby("channel")
        .agg(
            requests=("channel", "size"),
            pending=("pending", "sum"),
            median_business_days=("business_days", "median"),
            on_time_rate=("on_time", "mean"),
        )
        .reset_index()
    )
    channel["pending"] = channel["pending"].astype(int)
    channel["answered"] = channel["requests"] - channel["pending"]
    channel = channel[
        ["channel", "requests", "answered", "pending",
         "median_business_days", "on_time_rate"]
    ]

    # 2. Resumen por año de entrada y canal
    yearly = (
        df.groupby(["year", "channel"])
        .agg(
            requests=("channel", "size"),
            pending=("pending", "sum"),
            on_time_rate=("on_time", "mean"),
        )
        .reset_index()
        .sort_values(["year", "channel"])
        .reset_index(drop=True)
    )
    yearly["pending"] = yearly["pending"].astype(int)

    # 3. Resumen por día de entrada (ambos canales juntos)
    entry_day = (
        df.groupby("day_name")
        .agg(
            requests=("day_name", "size"),
            median_calendar_days=("calendar_days", "median"),
            median_business_days=("business_days", "median"),
        )
        .reindex(DIAS)
        .reset_index()
    )

    os.makedirs("submission", exist_ok=True)
    channel.to_csv("submission/channel_summary.csv", index=False)
    yearly.to_csv("submission/yearly_summary.csv", index=False)
    entry_day.to_csv("submission/entry_day_summary.csv", index=False)

    return channel, yearly, entry_day
