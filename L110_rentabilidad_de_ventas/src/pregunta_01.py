import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una cadena de suministros de oficina vende mucho, pero la gerencia
    sospecha que parte de esas ventas no deja utilidad. El archivo
    `data/superstore_orders.csv.gz` tiene una fila por línea de pedido, con
    el número de pedido (`Order ID`), las ventas (`Sales`), la utilidad
    (`Profit`), el descuento aplicado (`Discount`, como proporción), el
    segmento del cliente (`Customer Segment`) y la categoría del producto
    (`Product Category`). Una utilidad negativa significa que la línea se
    vendió con pérdida.

    Use estas definiciones:

    - Margen (`profit_margin`): utilidad sobre ventas.
    - Línea con pérdida: una línea cuya utilidad es negativa.
    - `loss_line_rate`: la proporción de líneas con pérdida.
    - `lost_profit`: la suma de las pérdidas de las líneas con pérdida,
      escrita como número positivo.
    - Rango de descuento (`discount_band`): `0%` si no hubo descuento,
      `1%-5%` si fue mayor que 0 y hasta 5 %, `6%-10%` si fue mayor que 5 % y
      hasta 10 %, y `más de 10%` en otro caso.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `profitability_summary.csv`, con una sola fila: `lines` (cantidad de
       líneas), `orders` (pedidos distintos), `sales`, `profit`,
       `profit_margin`, `loss_lines` (cantidad de líneas con pérdida),
       `loss_line_rate` y `lost_profit`.

    2. `discount_summary.csv`, con una fila por rango de descuento, en el
       orden en que se definieron arriba: `discount_band`, `lines`, `sales`,
       `profit`, `profit_margin`, `loss_line_rate` y `lost_profit`.

    3. `priority_segments.csv`, con los cinco segmentos segmento–categoría
       que más utilidad pierden: `Customer Segment`, `Product Category`,
       `lines`, `sales`, `profit`, `profit_margin` y `lost_profit`. Considere
       solamente segmentos con al menos 100 líneas y ordénelos por
       `lost_profit` de mayor a menor.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `discount_summary.csv`:

        discount_band,lines,sales,profit,profit_margin,loss_line_rate,...
        0%,166,170539.05,29472.3789,0.1728,0.488,...
        ...
    """

import os

import pandas as pd


def _resumen(grupo):
    """Calcula las medidas comunes de un grupo de líneas de pedido."""
    ventas = grupo["Sales"].sum()
    utilidad = grupo["Profit"].sum()
    con_perdida = grupo["Profit"] < 0
    return pd.Series(
        {
            "lines": len(grupo),
            "sales": round(ventas, 4),
            "profit": round(utilidad, 4),
            "profit_margin": round(utilidad / ventas, 4),
            "loss_lines": int(con_perdida.sum()),
            "loss_line_rate": round(con_perdida.mean(), 4),
            "lost_profit": round(-grupo.loc[con_perdida, "Profit"].sum(), 4),
        }
    )


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(
        "data/superstore_orders.csv.gz", sep=";", decimal=",", encoding="utf-8-sig"
    )

    # 1. Resumen general (una sola fila)
    general = _resumen(df)
    profitability = pd.DataFrame(
        [
            {
                "lines": int(general["lines"]),
                "orders": int(df["Order ID"].nunique()),
                "sales": general["sales"],
                "profit": general["profit"],
                "profit_margin": general["profit_margin"],
                "loss_lines": int(general["loss_lines"]),
                "loss_line_rate": general["loss_line_rate"],
                "lost_profit": general["lost_profit"],
            }
        ]
    )

    # 2. Resumen por rango de descuento
    def rango(d):
        if d == 0:
            return "0%"
        if d <= 0.05:
            return "1%-5%"
        if d <= 0.10:
            return "6%-10%"
        return "más de 10%"

    orden = ["0%", "1%-5%", "6%-10%", "más de 10%"]
    df["discount_band"] = df["Discount"].apply(rango)
    discount = (
        df.groupby("discount_band")[["Sales", "Profit"]]
        .apply(_resumen)
        .reindex(orden)
        .reset_index()
    )
    discount["lines"] = discount["lines"].astype(int)
    discount = discount[
        ["discount_band", "lines", "sales", "profit", "profit_margin",
         "loss_line_rate", "lost_profit"]
    ]

    # 3. Segmentos prioritarios (segmento x categoría, mínimo 100 líneas)
    claves = ["Customer Segment", "Product Category"]
    segmentos = (
        df.groupby(claves)[["Sales", "Profit"]]
        .apply(_resumen)
        .reset_index()
    )
    segmentos = segmentos[segmentos["lines"] >= 100]
    segmentos["lines"] = segmentos["lines"].astype(int)
    priority = (
        segmentos.sort_values("lost_profit", ascending=False)
        .head(5)[claves + ["lines", "sales", "profit", "profit_margin", "lost_profit"]]
        .reset_index(drop=True)
    )

    os.makedirs("submission", exist_ok=True)
    profitability.to_csv("submission/profitability_summary.csv", index=False)
    discount.to_csv("submission/discount_summary.csv", index=False)
    priority.to_csv("submission/priority_segments.csv", index=False)

    return profitability, discount, priority
