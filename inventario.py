"""
Control de inventario: stock actual, alertas de stock mínimo y valorización.
"""

import pandas as pd


def calcular_stock(df_movimientos):
    """Suma las entradas y resta las salidas de cada producto."""
    df = df_movimientos.copy()
    # Las salidas cuentan en negativo
    df["cantidad_firmada"] = df.apply(
        lambda fila: fila["cantidad"] if fila["tipo"] == "entrada" else -fila["cantidad"],
        axis=1,
    )
    stock = df.groupby("codigo")["cantidad_firmada"].sum().reset_index()
    return stock.rename(columns={"cantidad_firmada": "stock_actual"})


def reporte_inventario(df_productos, df_movimientos):
    """Une el catálogo con el stock y marca qué productos hay que reponer."""
    stock = calcular_stock(df_movimientos)
    reporte = df_productos.merge(stock, on="codigo", how="left").fillna({"stock_actual": 0})
    reporte["valor_soles"] = (reporte["stock_actual"] * reporte["costo_unitario_soles"]).round(2)
    reporte["estado"] = reporte.apply(
        lambda fila: "REPONER" if fila["stock_actual"] < fila["stock_minimo"] else "OK",
        axis=1,
    )
    reporte["cantidad_a_reponer"] = (
        (reporte["stock_minimo"] * 2 - reporte["stock_actual"]).clip(lower=0)
        .where(reporte["estado"] == "REPONER", 0)
    )
    return reporte


def mermas(df_movimientos):
    """Lista las salidas registradas como merma (rotura, vencimiento, pérdida)."""
    es_merma = df_movimientos["referencia"].str.contains("merma", case=False, na=False)
    return df_movimientos[es_merma]
