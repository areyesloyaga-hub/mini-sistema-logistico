# Mini sistema logístico 📦

Herramienta en **Python** para pequeñas y medianas empresas que importan y almacenan mercadería. En un solo lugar controla el **inventario**, calcula el **costo real de cada importación** según el Incoterm y mide los **KPIs logísticos** más usados (OTIF, lead time y rotación).

> **English summary:** A Python tool for small importers that tracks inventory, calculates landed cost by Incoterm (Peruvian import taxes) and reports logistics KPIs (OTIF, lead time, inventory turnover). Includes a Streamlit dashboard, an Excel report and automated tests.

![Dashboard](docs/dashboard.png)

## ¿Qué resuelve?

| Problema de la empresa | Qué hace la herramienta |
| --- | --- |
| No se sabe cuánto stock queda ni qué reponer | Calcula el stock a partir de entradas y salidas y alerta los productos bajo el mínimo |
| El precio del proveedor no es el costo real | Calcula el costo puesto en almacén según el Incoterm (FOB, CFR, CIF y otros), con ad valorem y gastos locales |
| No se mide el servicio al cliente | Calcula el OTIF: % de pedidos entregados a tiempo y completos |
| No se sabe cuánto demoran las importaciones | Calcula el lead time desde la orden de compra hasta la llegada |

## Resultados con los datos de ejemplo

- **OTIF:** 76.5 % (4 de 17 pedidos llegaron tarde o incompletos)
- **Lead time promedio de importación:** 50.7 días
- **Productos por reponer:** 2 de 5
- **Factor logístico:** entre 1.13 y 1.33 (por cada USD 1 de mercancía, el costo real llega hasta USD 1.33)

![Costo de importación](docs/costo_importacion.png)

## Cómo se calcula el costo de importación

1. **Valor CIF** = valor de la mercancía + flete + seguro (solo los que el Incoterm no incluye).
2. **Ad valorem** = CIF × tasa arancelaria del producto.
3. **Costo puesto en almacén** = CIF + ad valorem + gastos locales (agente de aduanas, almacén, transporte).
4. El **IGV + IPM (18 %)** se muestra aparte: la empresa lo recupera como crédito fiscal, por eso no suma al costo.

Las tasas y el tipo de cambio son referenciales: revísalos antes de usarlos en una operación real.

## Estructura del proyecto

```
mini-sistema-logistico/
├── app.py                  # Dashboard web (Streamlit)
├── reporte.py              # Reporte en la terminal + archivo Excel
├── src/
│   ├── inventario.py       # Stock, alertas de reposición y mermas
│   ├── costo_importacion.py# Costo de importación por Incoterm
│   └── kpis.py             # OTIF, lead time y rotación
├── data/                   # Datos de ejemplo en CSV (ficticios)
├── tests/                  # Pruebas automáticas
└── requirements.txt        # Librerías necesarias
```

## Cómo usarlo

```bash
# 1. Instalar las librerías
pip install -r requirements.txt

# 2. Generar el reporte (crea reporte_logistico.xlsx)
python reporte.py

# 3. Abrir el dashboard en el navegador
streamlit run app.py

# 4. Ejecutar las pruebas
python -m pytest
```

Para usar tus propios datos, reemplaza los archivos de la carpeta `data/` manteniendo los mismos nombres de columnas.

## Tecnologías

Python · pandas · Streamlit · openpyxl (Excel) · pytest

## Autora

**Ariana Reyes Loyaga** — Analista de negocios y operaciones | Comercio exterior y supply chain | IA y automatización de procesos
[LinkedIn](#) · [Upwork](#)

*Los datos de este repositorio son ficticios y se usan solo como ejemplo.*
