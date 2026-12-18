from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

st.set_page_config(page_title="Water Quality Potability", layout="wide")

st.header("Calidad del agua — Cuadro de mandos comparativo")
st.caption(
    "Dataset de práctica y auditoría: no apto para uso clínico ni normativo."
)

st.markdown(
    """
    <style>
    .audit-table-wrap {
        overflow-x: auto;
        border: 1px solid rgba(49, 51, 63, 0.2);
        border-radius: 8px;
        margin-bottom: 12px;
    }
    table.audit-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.9rem;
    }
    table.audit-table th {
        text-align: center !important;
        font-weight: 700 !important;
        background-color: rgba(49, 51, 63, 0.06);
        padding: 8px 10px;
        border-bottom: 1px solid rgba(49, 51, 63, 0.2);
        white-space: nowrap;
    }
    table.audit-table td {
        padding: 6px 10px;
        border-bottom: 1px solid rgba(49, 51, 63, 0.1);
        white-space: nowrap;
    }
    table.audit-table td:first-child {
        font-weight: 600;
        text-align: left;
    }
    table.audit-table td:not(:first-child) {
        text-align: right;
    }
    .ctrl-compact [data-testid="stSelectbox"],
    .ctrl-compact [data-testid="stNumberInput"] {
        max-width: 220px;
    }
    .ctrl-compact-vars [data-testid="stMultiSelect"] {
        max-width: 460px;
    }
    .expander-compact [data-testid="stExpander"] {
        max-width: 440px;
    }
    .btn-compact [data-testid="stButton"] > button {
        width: auto;
        padding: 0.35rem 0.9rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

data_path = Path("data/processed/water_potability_clean.csv")
df_potability = pd.read_csv(data_path).reset_index(drop=True)
df_potability["Fila"] = df_potability.index + 1

color_map = {"No Potable (0)": "green", "Potable (1)": "blue"}
df_potability["Clase"] = df_potability["Potability"].map(
    {0: "No Potable (0)", 1: "Potable (1)"}
)

numeric_cols = [
    c
    for c in df_potability.select_dtypes(include="number").columns
    if c not in {"Potability", "Fila"}
]

palette = (
    px.colors.qualitative.Plotly
    + px.colors.qualitative.D3
    + px.colors.qualitative.Dark24
)
var_color_map = {col: palette[i % len(palette)] for i, col in enumerate(numeric_cols)}

# --- Filtro rápido global de clase ---
st.subheader("Filtro rápido de potabilidad")
filtro_rapido = st.radio(
    "Seleccionar clase",
    options=["Todas", "Potable (1)", "No Potable (0)"],
    horizontal=True,
)

if filtro_rapido == "Todas":
    clases_sel = ["No Potable (0)", "Potable (1)"]
else:
    clases_sel = [filtro_rapido]

df_filtered = df_potability[df_potability["Clase"].isin(clases_sel)].copy()

# --- 1. Filtro de registros limpios ---
st.subheader("1. Filtro de registros limpios")
st.markdown('<div class="ctrl-compact">', unsafe_allow_html=True)
col_r1, col_r2 = st.columns([1.3, 2.7])
with col_r1:
    usar_rango_filas = st.checkbox("Filtrar por rango de filas", value=False)
    cantidad_muestra = st.selectbox(
        "Filas a mostrar", options=[50, 100, 200, 500], index=0
    )
with col_r2:
    cols_tabla = st.multiselect(
        "Columnas a mostrar",
        options=["Fila", "Clase"] + numeric_cols,
        default=["Fila", "Clase", "pH"],
    )

df_registros = df_filtered.copy()
if usar_rango_filas and len(df_registros) > 0:
    min_f = int(df_registros["Fila"].min())
    max_f = int(df_registros["Fila"].max())
    r_col1, r_col2, _ = st.columns([1, 1, 2.5])
    with r_col1:
        fila_inicio = st.number_input(
            "Fila inicial", min_value=min_f, max_value=max_f, value=min_f, step=1
        )
    with r_col2:
        fila_fin = st.number_input(
            "Fila final",
            min_value=fila_inicio,
            max_value=max_f,
            value=min(max_f, fila_inicio + 49),
            step=1,
        )
    df_registros = df_registros[
        (df_registros["Fila"] >= fila_inicio) & (df_registros["Fila"] <= fila_fin)
    ]
st.markdown("</div>", unsafe_allow_html=True)

if cols_tabla:
    st.caption(
        f"Mostrando {min(len(df_registros), cantidad_muestra)} de "
        f"{len(df_registros)} registros para el filtro actual."
    )
    st.dataframe(
        df_registros[cols_tabla].head(cantidad_muestra),
        width="stretch",
        hide_index=True,
    )

# --- 2. Tabla comparativa por clase ---
st.subheader("2. Tabla comparativa por clase")
st.markdown('<div class="ctrl-compact-vars">', unsafe_allow_html=True)
cols_comp = st.multiselect(
    "Variables para tabla comparativa",
    options=numeric_cols,
    default=numeric_cols,
    key="cols_comp_sec2",
)
st.markdown("</div>", unsafe_allow_html=True)

if cols_comp:
    medianas = df_filtered.groupby("Clase")[cols_comp].median().T
    medias = df_filtered.groupby("Clase")[cols_comp].mean().T

    comp_df = pd.DataFrame(index=cols_comp)
    if "No Potable (0)" in medianas.columns:
        comp_df["Mediana No Potable"] = medianas["No Potable (0)"].round(3)
        comp_df["Media No Potable"] = medias["No Potable (0)"].round(3)
    if "Potable (1)" in medianas.columns:
        comp_df["Mediana Potable"] = medianas["Potable (1)"].round(3)
        comp_df["Media Potable"] = medias["Potable (1)"].round(3)

    comp_html = (
        comp_df.reset_index()
        .rename(columns={"index": "Variable"})
        .to_html(index=False, classes="audit-table")
    )
    st.markdown(
        f'<div class="audit-table-wrap">{comp_html}</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="expander-compact">', unsafe_allow_html=True)
    with st.expander("Ver resumen completo (count, mean, median, std, min, max)"):
        resumen = df_filtered.groupby("Clase")[cols_comp].agg(
            ["count", "mean", "median", "std", "min", "max"]
        )
        st.dataframe(resumen, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)

# --- 3. Histograma y Box plot ---
st.subheader("3. Histograma y comparación de distribuciones")
st.markdown('<div class="ctrl-compact btn-compact">', unsafe_allow_html=True)
col_h1, col_h2, col_h3, col_h4, col_h5 = st.columns([2.8, 1.1, 1.1, 1.0, 0.9])
with col_h1:
    vars_dist = st.multiselect(
        "Variables a comparar",
        options=numeric_cols,
        default=["Turbidity", "Solids"],
        key="vars_sec3",
    )
with col_h2:
    tipo_dist = st.selectbox(
        "Tipo de gráfico",
        options=["Histograma", "Box plot"],
        key="tipo_sec3",
    )
with col_h3:
    clase_grafico = st.selectbox(
        "Clase (potabilidad)",
        options=["Todas", "Potable (1)", "No Potable (0)"],
        key="clase_sec3",
    )
with col_h4:
    bins_val = st.slider(
        "Bins", min_value=10, max_value=80, value=30, step=5, key="bins_sec3"
    )
with col_h5:
    norm_hist = st.checkbox("Normalizar (%)", value=False, key="norm_sec3")

col_a1, col_a2, _ = st.columns([1.0, 1.2, 4.8])
with col_a1:
    if tipo_dist == "Histograma":
        barmode_val = st.selectbox(
            "Modo histograma",
            options=["overlay", "group"],
            key="barmode_sec3",
        )
    else:
        barmode_val = "overlay"
with col_a2:
    st.write("")
    if st.button("Construir gráfico de sección 3", key="btn_sec3"):
        st.session_state["show_sec3"] = True
st.markdown("</div>", unsafe_allow_html=True)

if st.session_state.get("show_sec3", False):
    clases_sec3 = (
        ["No Potable (0)", "Potable (1)"]
        if clase_grafico == "Todas"
        else [clase_grafico]
    )
    df_sec3 = df_potability[df_potability["Clase"].isin(clases_sec3)]

    if not vars_dist:
        st.warning("Selecciona al menos una variable.")
    elif tipo_dist == "Histograma":
        if len(vars_dist) == 1:
            var = vars_dist[0]
            fig_hist = go.Figure()
            for clase in clases_sec3:
                subset = df_sec3[df_sec3["Clase"] == clase]
                fig_hist.add_trace(
                    go.Histogram(
                        x=subset[var],
                        name=clase,
                        nbinsx=bins_val,
                        histnorm="percent" if norm_hist else "",
                        marker_color=color_map[clase],
                        opacity=0.65,
                    )
                )
            fig_hist.update_layout(
                barmode=barmode_val,
                title_text=f"Histograma de {var} — {clase_grafico}",
                xaxis_title=var,
                yaxis_title="Porcentaje (%)" if norm_hist else "Frecuencia",
            )
            st.plotly_chart(fig_hist, width="stretch")
        else:
            n_vars = len(vars_dist)
            cols_grid = 2
            rows_grid = (n_vars + cols_grid - 1) // cols_grid

            fig_hist_multi = make_subplots(
                rows=rows_grid,
                cols=cols_grid,
                subplot_titles=vars_dist,
            )

            for idx, var in enumerate(vars_dist):
                r = idx // cols_grid + 1
                c = idx % cols_grid + 1
                for clase in clases_sec3:
                    subset = df_sec3[df_sec3["Clase"] == clase]
                    fig_hist_multi.add_trace(
                        go.Histogram(
                            x=subset[var],
                            name=clase,
                            nbinsx=bins_val,
                            histnorm="percent" if norm_hist else "",
                            marker_color=color_map[clase],
                            opacity=0.65,
                            showlegend=(idx == 0),
                        ),
                        row=r,
                        col=c,
                    )

            fig_hist_multi.update_layout(
                barmode=barmode_val,
                title_text=f"Comparación de histogramas — {clase_grafico}",
            )
            st.plotly_chart(fig_hist_multi, width="stretch")
    else:
        df_melt = df_sec3.melt(
            id_vars=["Clase"],
            value_vars=vars_dist,
            var_name="Variable",
            value_name="Valor",
        )
        fig_box = px.box(
            df_melt,
            x="Variable",
            y="Valor",
            color="Clase",
            color_discrete_map=color_map,
            title=f"Box plot por variable — {clase_grafico}",
        )
        st.plotly_chart(fig_box, width="stretch")

# --- 4. Tendencia por fila y Dispersión ---
st.subheader("4. Tendencia por fila y Dispersión")
st.markdown('<div class="ctrl-compact btn-compact">', unsafe_allow_html=True)
col_m1, col_m2 = st.columns([2.4, 1.2])
with col_m1:
    modo_grafico = st.radio(
        "Selecciona el modo",
        options=["Línea por fila (tendencia)", "Dispersión (X vs Y)"],
        horizontal=True,
    )
with col_m2:
    clase_sec4 = st.selectbox(
        "Clase para sección 4",
        options=["Todas", "Potable (1)", "No Potable (0)"],
        key="clase_sec4",
    )

clases_sec4 = (
    ["No Potable (0)", "Potable (1)"] if clase_sec4 == "Todas" else [clase_sec4]
)
df_sec4 = df_potability[df_potability["Clase"].isin(clases_sec4)]

if modo_grafico == "Dispersión (X vs Y)":
    col_s1, col_s2, col_s3 = st.columns([1.4, 1.4, 1.2])
    with col_s1:
        x_var = st.selectbox(
            "Eje X",
            options=numeric_cols,
            index=numeric_cols.index("pH") if "pH" in numeric_cols else 0,
        )
    with col_s2:
        y_var = st.selectbox(
            "Eje Y",
            options=numeric_cols,
            index=numeric_cols.index("Solids") if "Solids" in numeric_cols else 0,
        )
    with col_s3:
        opacity_val = st.slider(
            "Opacidad", min_value=0.2, max_value=1.0, value=0.75, step=0.05
        )

    st.caption(
        "Cada punto es una muestra (fila): su color indica si la muestra completa "
        "es Potable (azul) o No Potable (verde); ambos ejes pertenecen a esa misma fila."
    )

    if st.button("Construir gráfico de dispersión"):
        st.session_state["show_scatter"] = True
    st.markdown("</div>", unsafe_allow_html=True)

    if st.session_state.get("show_scatter", False):
        fig_scatter = px.scatter(
            df_sec4,
            x=x_var,
            y=y_var,
            color="Clase",
            color_discrete_map=color_map,
            opacity=opacity_val,
            hover_data=["Fila", "Clase"],
            title=f"{y_var} vs. {x_var} — {clase_sec4}",
        )
        st.plotly_chart(fig_scatter, width="stretch")
else:
    col_l1, col_l2, col_l3 = st.columns([2.6, 1.1, 1.2])
    with col_l1:
        vars_linea = st.multiselect(
            "Variables para tendencia por fila",
            options=numeric_cols,
            default=["pH", "Sulfate", "Solids"],
        )
    with col_l2:
        escala_linea = st.selectbox(
            "Escala Y",
            options=["Normalizada (0-100%)", "Z-score", "Valor real"],
            key="escala_sec4",
        )
    with col_l3:
        muestra_max = st.slider(
            "Filas por clase en tendencia",
            min_value=25,
            max_value=500,
            value=125,
            step=25,
        )

    col_opt1, col_opt2, col_opt3 = st.columns([1.0, 2.0, 1.5])
    with col_opt1:
        mostrar_ref_linea = st.checkbox(
            "Línea de referencia", value=True, key="ref_sec4"
        )
    with col_opt2:
        eje_secuencial = st.checkbox(
            "Unir sin hueco (secuencia 1..N al elegir 'Todas')",
            value=True,
            key="seq_sec4",
        )
    with col_opt3:
        if st.button("Construir gráfico de líneas"):
            st.session_state["show_line"] = True
    st.markdown("</div>", unsafe_allow_html=True)

    if st.session_state.get("show_line", False):
        if not vars_linea:
            st.warning("Selecciona al menos una variable para graficar.")
        else:
            partes = []
            for c in clases_sec4:
                sub = df_potability[df_potability["Clase"] == c].head(muestra_max).copy()
                sub["Muestra_Seq"] = range(1, len(sub) + 1)
                partes.append(sub)
            df_linea = pd.concat(partes, ignore_index=True)

            if escala_linea == "Normalizada (0-100%)":
                for col in vars_linea:
                    min_v, max_v = df_potability[col].min(), df_potability[col].max()
                    df_linea[col] = (
                        (df_linea[col] - min_v) / (max_v - min_v) * 100
                        if max_v != min_v
                        else 0.0
                    )
                ref_y, y_label = 50.0, "Valor normalizado (0-100%)"
            elif escala_linea == "Z-score":
                for col in vars_linea:
                    std_v = df_potability[col].std()
                    df_linea[col] = (
                        (df_linea[col] - df_potability[col].mean()) / std_v
                        if std_v != 0
                        else 0.0
                    )
                ref_y, y_label = 0.0, "Desviaciones estándar (Z-score)"
            else:
                ref_y, y_label = None, "Valor real"

            fig_line = go.Figure()
            for c in clases_sec4:
                sub_c = df_linea[df_linea["Clase"] == c]
                x_vals = (
                    sub_c["Muestra_Seq"]
                    if (clase_sec4 == "Todas" and eje_secuencial)
                    else sub_c["Fila"]
                )
                for col in vars_linea:
                    fig_line.add_trace(
                        go.Scatter(
                            x=x_vals,
                            y=sub_c[col],
                            mode="lines+markers",
                            name=f"{col} ({'P' if c == 'Potable (1)' else 'NP'})",
                            legendgroup=col,
                            line={
                                "color": var_color_map[col],
                                "dash": "solid" if c == "Potable (1)" else "dash",
                            },
                            marker={"size": 4, "color": var_color_map[col]},
                            customdata=sub_c[["Fila", "Clase"]],
                            hovertemplate=(
                                f"<b>{col}</b><br>"
                                "Fila original: %{customdata[0]}<br>"
                                "Clase: %{customdata[1]}<br>"
                                "Valor: %{y:.2f}<extra></extra>"
                            ),
                        )
                    )

            if mostrar_ref_linea and ref_y is not None:
                fig_line.add_hline(
                    y=ref_y,
                    line_dash="dot",
                    line_color="red",
                    annotation_text=f"Ref ({ref_y})",
                )

            x_title = (
                "Secuencia de muestra (1..N)"
                if (clase_sec4 == "Todas" and eje_secuencial)
                else "Número de fila"
            )
            fig_line.update_layout(
                title_text=f"Tendencia conjunta por fila ({escala_linea}) — {clase_sec4}",
                xaxis_title=x_title,
                yaxis_title=y_label,
            )
            st.plotly_chart(fig_line, width="stretch")