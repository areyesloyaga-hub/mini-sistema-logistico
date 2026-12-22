"""
Cálculo del costo de importación (landed cost) para Perú.

Idea principal:
    Costo puesto en almacén = valor CIF + ad valorem + gastos locales
    (el IGV + IPM no suma al costo porque la empresa lo recupera como crédito fiscal).

Los porcentajes y el tipo de cambio son valores de ejemplo: revísalos antes de usarlos
en una operación real.
"""

# Tasas de ejemplo (Perú). El IGV (16 %) + IPM (2 %) = 18 % se calcula sobre CIF + ad valorem.
TASA_IGV = 0.16
TASA_IPM = 0.02

# Valor de ejemplo: actualízalo con el tipo de cambio del día.
TIPO_CAMBIO_EJEMPLO = 3.70

# Qué costos ya están incluidos en el precio según el Incoterm.
# True = el vendedor ya los pagó (no se suman otra vez).
INCOTERMS = {
    "EXW": {"incluye_flete": False, "incluye_seguro": False},
    "FCA": {"incluye_flete": False, "incluye_seguro": False},
    "FOB": {"incluye_flete": False, "incluye_seguro": False},
    "CFR": {"incluye_flete": True, "incluye_seguro": False},
    "CIF": {"incluye_flete": True, "incluye_seguro": True},
    "CPT": {"incluye_flete": True, "incluye_seguro": False},
    "CIP": {"incluye_flete": True, "incluye_seguro": True},
}


def calcular_valor_cif(incoterm, valor_mercancia, flete, seguro):
    """Devuelve el valor CIF en USD según el Incoterm negociado."""
    incoterm = incoterm.upper().strip()
    if incoterm not in INCOTERMS:
        raise ValueError(f"Incoterm no soportado: {incoterm}. Usa uno de {list(INCOTERMS)}")

    reglas = INCOTERMS[incoterm]
    cif = valor_mercancia
    if not reglas["incluye_flete"]:
        cif += flete
    if not reglas["incluye_seguro"]:
        cif += seguro
    return cif


def calcular_costo_importacion(incoterm, cantidad, valor_mercancia, flete, seguro,
                               ad_valorem_pct, gastos_locales,
                               tipo_cambio=TIPO_CAMBIO_EJEMPLO):
    """
    Calcula el detalle del costo de una importación.

    Devuelve un diccionario con cada componente en USD, el costo total
    y el costo unitario en USD y en soles.
    """
    if cantidad <= 0:
        raise ValueError("La cantidad debe ser mayor que cero.")

    cif = calcular_valor_cif(incoterm, valor_mercancia, flete, seguro)
    ad_valorem = cif * ad_valorem_pct / 100
    igv_ipm = (cif + ad_valorem) * (TASA_IGV + TASA_IPM)  # recuperable, no suma al costo
    costo_total = cif + ad_valorem + gastos_locales

    return {
        "valor_cif_usd": round(cif, 2),
        "ad_valorem_usd": round(ad_valorem, 2),
        "gastos_locales_usd": round(gastos_locales, 2),
        "igv_ipm_recuperable_usd": round(igv_ipm, 2),
        "costo_total_usd": round(costo_total, 2),
        "costo_unitario_usd": round(costo_total / cantidad, 2),
        "costo_unitario_soles": round(costo_total / cantidad * tipo_cambio, 2),
        "factor_logistico": round(costo_total / valor_mercancia, 3),
    }


def resumen_importaciones(df_importaciones, tipo_cambio=TIPO_CAMBIO_EJEMPLO):
    """Aplica el cálculo a cada fila de una tabla de importaciones (pandas DataFrame)."""
    import pandas as pd

    filas = []
    for _, fila in df_importaciones.iterrows():
        detalle = calcular_costo_importacion(
            incoterm=fila["incoterm"],
            cantidad=fila["cantidad"],
            valor_mercancia=fila["valor_mercancia_usd"],
            flete=fila["flete_usd"],
            seguro=fila["seguro_usd"],
            ad_valorem_pct=fila["ad_valorem_pct"],
            gastos_locales=fila["gastos_locales_usd"],
            tipo_cambio=tipo_cambio,
        )
        filas.append({"orden_compra": fila["orden_compra"], "codigo": fila["codigo"],
                      "incoterm": fila["incoterm"], **detalle})
    return pd.DataFrame(filas)
