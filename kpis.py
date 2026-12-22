"""
Indicadores logísticos (KPIs): OTIF, lead time de importación y rotación de inventario.
"""

import pandas as pd


def calcular_otif(df_pedidos):
    """
    OTIF (On Time In Full): % de pedidos entregados a tiempo Y completos.
    Devuelve el detalle por pedido y el porcentaje total.
    """
    df = df_pedidos.copy()
    df["fecha_prometida"] = pd.to_datetime(df["fecha_prometida"])
    df["fecha_entrega"] = pd.to_datetime(df["fecha_entrega"])
    df["a_tiempo"] = df["fecha_entrega"] <= df["fecha_prometida"]
    df["completo"] = df["cantidad_entregada"] >= df["cantidad_pedida"]
    df["otif"] = df["a_tiempo"] & df["completo"]
    porcentaje = round(df["otif"].mean() * 100, 1)
    return df, porcentaje


def calcular_lead_time(df_importaciones):
    """Días entre la orden de compra y la llegada de la mercadería."""
    df = df_importaciones.copy()
    df["fecha_orden"] = pd.to_datetime(df["fecha_orden"])
    df["fecha_llegada"] = pd.to_datetime(df["fecha_llegada"])
    df["lead_time_dias"] = (df["fecha_llegada"] - df["fecha_orden"]).dt.days
    promedio = round(df["lead_time_dias"].mean(), 1)
    return df[["orden_compra", "codigo", "pais_origen", "lead_time_dias"]], promedio


def calcular_rotacion(df_movimientos, df_reporte_inventario):
    """
    Rotación = unidades vendidas en el periodo / stock actual.
    Una rotación alta significa que el producto se mueve rápido.
    """
    ventas = (
        df_movimientos[(df_movimientos["tipo"] == "salida")
                       & ~df_movimientos["referencia"].str.contains("merma", case=False, na=False)]
        .groupby("codigo")["cantidad"].sum()
        .rename("unidades_vendidas")
        .reset_index()
    )
    df = df_reporte_inventario[["codigo", "producto", "stock_actual"]].merge(ventas, on="codigo", how="left")
    df["unidades_vendidas"] = df["unidades_vendidas"].fillna(0)
    df["rotacion"] = (df["unidades_vendidas"] / df["stock_actual"].where(df["stock_actual"] > 0)).round(2)
    return df
