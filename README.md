## Water Quality Potability — Cuadro de mandos comparativo (Streamlit)

Aplicación web interactiva construida con **Streamlit** y **Plotly** para auditar, comparar y explorar el dataset limpio de potabilidad del agua (`data/processed/water_potability_clean.csv`). Está pensada para revisión técnica rápida de registros, comparación estadística por clase y análisis visual de distribuciones y tendencias.

> **Aviso:** Dataset de práctica y auditoría; no apto para uso clínico, regulatorio ni toma de decisiones normativas.

## Funcionalidades principales

- **Filtro rápido global de potabilidad:** alterna entre *Todas*, *Potable (1)* y *No Potable (0)* sin depender de números de fila fijos.
- **1. Filtro de registros limpios:** selección de columnas, cantidad de filas a mostrar y filtro opcional por rango de fila inicial/final.
- **2. Tabla comparativa por clase:** resumen de media y mediana por variable (con selector de variables) y desplegable con estadísticos completos (*count, mean, median, std, min, max*).
- **3. Histograma y comparación de distribuciones:** histogramas (individuales o en cuadrícula con escalas independientes, modo *overlay/group* y normalización porcentual) y *box plots* por clase.
- **4. Tendencia por fila y dispersión:** gráficos de línea multi-variable (escala normalizada 0–100%, *Z-score* o valor real, con línea de referencia y secuencia continua opcional) y diagramas de dispersión `X vs Y` con metadatos al pasar el cursor.

## Convenciones visuales

- **Potable (1):** Azul.
- **No Potable (0):** Verde.
- **Variables en tendencias:** colores diferenciados por serie con trazos distinguibles por clase.

## Estructura del proyecto

```text
water-quality-potability/
├── app.py
├── data/
│   ├── processed/
│   │   └── water_potability_clean.csv
│   └── water_potability.csv
├── notebooks/
│   └── EDA.ipynb
├── requirements.txt
└── README.md 
```

## Enlace App
[Water Quality Potability en Render](https://water-quality-potability.onrender.com)