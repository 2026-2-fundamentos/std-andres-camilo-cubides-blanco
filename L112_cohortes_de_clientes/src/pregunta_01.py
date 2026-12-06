import pandas as pd


def build_cohort_analysis() -> pd.DataFrame:
    """
    Una tienda quiere saber si sus clientes vuelven a comprar después de su
    primera compra. Para responder, agrupe a los clientes en cohortes según
    el mes de su primera compra y mida, mes a mes, qué proporción de cada
    cohorte vuelve a comprar. Use `data/sales.csv.gz`, que tiene una fila por
    orden con su cliente (`CustomerID`) y su fecha (`OrderDate`).

    Use estas definiciones:

    - `cohort_month`: el mes de la primera compra del cliente, escrito como
      `AAAA-MM`.
    - `period_index`: los meses transcurridos desde `cohort_month`; es 0 en el
      mes de la primera compra, 1 en el mes siguiente, y así sucesivamente.
    - `active_customers`: la cantidad de clientes distintos de la cohorte que
      compraron en ese período.
    - `cohort_size`: la cantidad de clientes de la cohorte, es decir, sus
      clientes activos en el período 0.
    - `retention_rate`: `active_customers` sobre `cohort_size`.

    Genere dos archivos en `submission/`:

    1. `cohort_retention.csv`, sin el índice de Pandas, con las columnas
       `cohort_month`, `period_index`, `active_customers`, `cohort_size` y
       `retention_rate`, y una fila por cada combinación cohorte–período
       observada, ordenadas por cohorte y período.

    2. `cohort_retention_heatmap.png`, un mapa de calor de `retention_rate`
       con una fila por cohorte (eje vertical) y una columna por período
       (eje horizontal). Muestre los valores como porcentajes. Los períodos
       que todavía no se pueden observar para una cohorte no significan
       retención cero: déjelos vacíos en el mapa.

    La función también debe retornar la tabla de retención.

    Ejemplo del formato de `cohort_retention.csv`:

        cohort_month,period_index,active_customers,cohort_size,retention_rate
        2022-01,0,100,100,1.0
        2022-01,1,26,100,0.26
        ...
    """

import os

import matplotlib

matplotlib.use("Agg")  # permite guardar la imagen sin pantalla
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def build_cohort_analysis() -> pd.DataFrame:
    df = pd.read_csv("data/sales.csv.gz", parse_dates=["OrderDate"])

    # Mes de cada orden y mes de la primera compra de cada cliente
    df["order_month"] = df["OrderDate"].dt.to_period("M")
    df["cohort_month"] = df.groupby("CustomerID")["order_month"].transform("min")

    # Meses transcurridos desde la primera compra
    df["period_index"] = (
        (df["order_month"].dt.year - df["cohort_month"].dt.year) * 12
        + (df["order_month"].dt.month - df["cohort_month"].dt.month)
    )

    # Clientes distintos activos por cohorte y período
    retention = (
        df.groupby(["cohort_month", "period_index"])["CustomerID"]
        .nunique()
        .reset_index(name="active_customers")
    )

    # Tamaño de la cohorte = clientes activos en el período 0
    tamanos = (
        retention[retention["period_index"] == 0]
        .set_index("cohort_month")["active_customers"]
        .rename("cohort_size")
    )
    retention = retention.merge(tamanos, left_on="cohort_month", right_index=True)
    retention["retention_rate"] = (
        retention["active_customers"] / retention["cohort_size"]
    )
    retention["cohort_month"] = retention["cohort_month"].astype(str)
    retention = retention.sort_values(["cohort_month", "period_index"]).reset_index(
        drop=True
    )[
        ["cohort_month", "period_index", "active_customers", "cohort_size",
         "retention_rate"]
    ]

    # --- Mapa de calor ---
    tabla = retention.pivot(
        index="cohort_month", columns="period_index", values="retention_rate"
    )

    # Un período sin compras de una cohorte ya observable es retención 0,
    # no un dato faltante: solo quedan vacíos los períodos aún no observables.
    ultimo_mes = df["order_month"].max()
    for cohorte in tabla.index:
        c = pd.Period(cohorte, freq="M")
        maximo = (ultimo_mes.year - c.year) * 12 + (ultimo_mes.month - c.month)
        for p in range(0, maximo + 1):
            if p in tabla.columns and pd.isna(tabla.loc[cohorte, p]):
                tabla.loc[cohorte, p] = 0.0

    valores = np.ma.masked_invalid(tabla.values.astype(float))
    cmap = plt.get_cmap("Blues").copy()
    cmap.set_bad("white")

    fig, ax = plt.subplots(figsize=(1.0 * len(tabla.columns) + 3, 0.6 * len(tabla) + 2))
    img = ax.imshow(valores, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(tabla.columns)))
    ax.set_xticklabels(tabla.columns)
    ax.set_yticks(range(len(tabla.index)))
    ax.set_yticklabels(tabla.index)
    ax.set_xlabel("Período (meses desde la primera compra)")
    ax.set_ylabel("Cohorte (mes de la primera compra)")
    ax.set_title("Retención de clientes por cohorte")
    for i in range(valores.shape[0]):
        for j in range(valores.shape[1]):
            if not valores.mask[i, j]:
                v = valores[i, j]
                ax.text(j, i, f"{v:.0%}", ha="center", va="center",
                        color="white" if v > 0.6 else "black", fontsize=8)
    fig.colorbar(img, ax=ax, label="Tasa de retención")
    fig.tight_layout()

    os.makedirs("submission", exist_ok=True)
    retention.to_csv("submission/cohort_retention.csv", index=False)
    fig.savefig("submission/cohort_retention_heatmap.png", dpi=150)
    plt.close(fig)

    return retention
