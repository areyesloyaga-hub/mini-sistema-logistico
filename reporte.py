"""
Genera el reporte logístico completo en la terminal y lo guarda en Excel.

Uso:
    python reporte.py
"""

from pathlib import Path

import pandas as pd

from src.costo_importacion import resumen_importaciones
from src.inventario import mermas, reporte_inventario
from src.kpis import calcular_lead_time, calcular_otif, calcular_rotacion

CARPETA_DATOS = Path(__file__).parent / "data"
ARCHIVO_SALIDA = Path(__file__).parent / "reporte_logistico.xlsx"


def cargar_datos():
    return {
        "productos": pd.read_csv(CARPETA_DATOS / "productos.csv"),
        "movimientos": pd.read_csv(CARPETA_DATOS / "movimientos.csv"),
        "importaciones": pd.read_csv(CARPETA_DATOS / "importaciones.csv"),
        "pedidos": pd.read_csv(CARPETA_DATOS / "pedidos.csv"),
    }


def main():
    datos = cargar_datos()

    inventario = reporte_inventario(datos["productos"], datos["movimientos"])
    costos = resumen_importaciones(datos["importaciones"])
    otif_detalle, otif_pct = calcular_otif(datos["pedidos"])
    lead_time, lead_time_prom = calcular_lead_time(datos["importaciones"])
    rotacion = calcular_rotacion(datos["movimientos"], inventario)

    print("\n=== INVENTARIO ===")
    print(inventario[["codigo", "producto", "stock_actual", "stock_minimo", "estado", "cantidad_a_reponer"]]
          .to_string(index=False))
    print(f"\nValor total del inventario: S/ {inventario['valor_soles'].sum():,.2f}")

    print("\n=== COSTO DE IMPORTACIÓN ===")
    print(costos[["orden_compra", "incoterm", "valor_cif_usd", "costo_total_usd",
                  "costo_unitario_soles", "factor_logistico"]].to_string(index=False))

    print("\n=== KPIs ===")
    print(f"OTIF: {otif_pct}%")
    print(f"Lead time promedio de importación: {lead_time_prom} días")
    print(f"Mermas registradas: {len(mermas(datos['movimientos']))}")

    with pd.ExcelWriter(ARCHIVO_SALIDA) as excel:
        inventario.to_excel(excel, sheet_name="Inventario", index=False)
        costos.to_excel(excel, sheet_name="Costo importacion", index=False)
        otif_detalle.to_excel(excel, sheet_name="OTIF", index=False)
        lead_time.to_excel(excel, sheet_name="Lead time", index=False)
        rotacion.to_excel(excel, sheet_name="Rotacion", index=False)

    print(f"\nReporte guardado en: {ARCHIVO_SALIDA.name}")


if __name__ == "__main__":
    main()
