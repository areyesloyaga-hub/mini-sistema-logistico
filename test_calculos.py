"""Pruebas automáticas: verifican que los cálculos den el resultado esperado."""

import pandas as pd
import pytest

from src.costo_importacion import calcular_costo_importacion, calcular_valor_cif
from src.inventario import calcular_stock
from src.kpis import calcular_otif


def test_fob_suma_flete_y_seguro():
    assert calcular_valor_cif("FOB", 1000, 200, 10) == 1210


def test_cif_no_suma_flete_ni_seguro():
    assert calcular_valor_cif("CIF", 1000, 200, 10) == 1000


def test_cfr_solo_suma_seguro():
    assert calcular_valor_cif("CFR", 1000, 200, 10) == 1010


def test_incoterm_invalido():
    with pytest.raises(ValueError):
        calcular_valor_cif("XYZ", 1000, 0, 0)


def test_costo_total_sin_igv():
    r = calcular_costo_importacion("CIF", 10, 1000, 0, 0, ad_valorem_pct=6,
                                   gastos_locales=100, tipo_cambio=1)
    assert r["costo_total_usd"] == 1160  # 1000 + 60 + 100
    assert r["costo_unitario_usd"] == 116


def test_stock_entradas_menos_salidas():
    mov = pd.DataFrame({
        "codigo": ["A", "A", "A"],
        "tipo": ["entrada", "salida", "salida"],
        "cantidad": [100, 30, 20],
    })
    assert calcular_stock(mov).loc[0, "stock_actual"] == 50


def test_otif_cuenta_tarde_e_incompleto():
    pedidos = pd.DataFrame({
        "cantidad_pedida": [10, 10, 10, 10],
        "cantidad_entregada": [10, 8, 10, 10],
        "fecha_prometida": ["2026-01-05"] * 4,
        "fecha_entrega": ["2026-01-05", "2026-01-05", "2026-01-07", "2026-01-04"],
    })
    _, porcentaje = calcular_otif(pedidos)
    assert porcentaje == 50.0
