"""
Dashboard web del mini sistema logístico.

Uso:
    streamlit run app.py
"""

import pandas as pd
import streamlit as st

from reporte import cargar_datos
from src.costo_importacion import TIPO_CAMBIO_EJEMPLO, calcular_costo_importacion, resumen_importaciones
from src.inventario import reporte_inventario
from src.kpis import calcular_lead_time, calcular_otif, calcular_rotacion

st.set_page_config(page_title="Mini sistema logístico", layout="wide")
st.title("Mini sistema logístico")
st.caption("Inventario, costo de importación y KPIs. Datos de ejemplo (ficticios).")

datos = cargar_datos()
inventario = reporte_inventario(datos["productos"], datos["movimientos"])
otif_detalle, otif_pct = calcular_otif(datos["pedidos"])
lead_time, lead_time_prom = calcular_lead_time(datos["importaciones"])

# --- Indicadores principales ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("OTIF", f"{otif_pct}%")
col2.metric("Lead time promedio", f"{lead_time_prom} días")
col3.metric("Productos por reponer", int((inventario["estado"] == "REPONER").sum()))
col4.metric("Valor del inventario", f"S/ {inventario['valor_soles'].sum():,.0f}")

pestana_inv, pestana_costo, pestana_kpi = st.tabs(["Inventario", "Costo de importación", "KPIs"])

with pestana_inv:
    st.subheader("Stock actual")
    st.dataframe(inventario, width="stretch", hide_index=True)
    st.bar_chart(inventario.set_index("producto")[["stock_actual", "stock_minimo"]], stack=False, horizontal=True)

with pestana_costo:
    st.subheader("Importaciones registradas")
    tipo_cambio = st.number_input("Tipo de cambio (S/ por USD)", value=TIPO_CAMBIO_EJEMPLO, step=0.01)
    st.dataframe(resumen_importaciones(datos["importaciones"], tipo_cambio),
                 width="stretch", hide_index=True)

    st.subheader("Simulador de una nueva importación")
    c1, c2, c3 = st.columns(3)
    incoterm = c1.selectbox("Incoterm", ["EXW", "FCA", "FOB", "CFR", "CIF", "CPT", "CIP"], index=2)
    cantidad = c1.number_input("Cantidad", min_value=1, value=100)
    valor = c2.number_input("Valor de la mercancía (USD)", min_value=0.0, value=5000.0)
    flete = c2.number_input("Flete (USD)", min_value=0.0, value=900.0)
    seguro = c2.number_input("Seguro (USD)", min_value=0.0, value=50.0)
    ad_valorem = c3.number_input("Ad valorem (%)", min_value=0.0, value=6.0)
    gastos = c3.number_input("Gastos locales: agente, almacén, transporte (USD)", min_value=0.0, value=400.0)

    resultado = calcular_costo_importacion(incoterm, cantidad, valor, flete, seguro,
                                           ad_valorem, gastos, tipo_cambio)
    r1, r2, r3 = st.columns(3)
    r1.metric("Costo total", f"USD {resultado['costo_total_usd']:,.2f}")
    r2.metric("Costo unitario", f"S/ {resultado['costo_unitario_soles']:,.2f}")
    r3.metric("Factor logístico", resultado["factor_logistico"])
    st.caption(f"IGV + IPM recuperable como crédito fiscal: USD {resultado['igv_ipm_recuperable_usd']:,.2f} "
               "(no suma al costo). Tasas y tipo de cambio son referenciales.")

with pestana_kpi:
    st.subheader("OTIF por pedido")
    st.dataframe(otif_detalle, width="stretch", hide_index=True)
    st.subheader("Lead time de importación")
    st.dataframe(lead_time, width="stretch", hide_index=True)
    st.subheader("Rotación de inventario")
    st.dataframe(calcular_rotacion(datos["movimientos"], inventario), width="stretch", hide_index=True)
