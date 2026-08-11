import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------------------------
# CONFIGURACIÓN
# --------------------------------------------------

st.set_page_config(
    page_title="Tablero de Control Organizacional",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Tablero de control organizacional")

st.caption(
    "Análisis exploratorio construido exclusivamente a partir "
    "de la evidencia disponible en el dataset."
)

st.info(
    "El tablero presenta patrones y diferencias observables en los datos. "
    "No se dispone de información adicional sobre el contexto de la organización "
    "ni de un diccionario de datos."
)

# --------------------------------------------------
# CARGA Y PREPARACIÓN DE DATOS
# --------------------------------------------------

df = pd.read_csv("data/operacion_organizacion.csv")

# Convertimos Fecha
df["Fecha"] = pd.to_datetime(
    df["Fecha"],
    errors="coerce"
)

# Eliminamos duplicados completos
df = df.drop_duplicates()

# --------------------------------------------------
# FILTROS
# --------------------------------------------------

st.sidebar.title("Filtros")

# Región
regiones = sorted(
    df["Region"]
    .dropna()
    .unique()
)

region_seleccionada = st.sidebar.multiselect(
    "Región",
    regiones,
    default=regiones
)

# Unidad
unidades = sorted(
    df["Unidad"]
    .dropna()
    .unique()
)

unidad_seleccionada = st.sidebar.multiselect(
    "Unidad",
    unidades,
    default=unidades
)

# Fecha
fecha_min = df["Fecha"].min().date()
fecha_max = df["Fecha"].max().date()

rango_fecha = st.sidebar.date_input(
    "Período",
    value=(fecha_min, fecha_max),
    min_value=fecha_min,
    max_value=fecha_max
)

# --------------------------------------------------
# APLICACIÓN DE FILTROS
# --------------------------------------------------

df_filtrado = df[
    (df["Region"].isin(region_seleccionada))
    &
    (df["Unidad"].isin(unidad_seleccionada))
]

if len(rango_fecha) == 2:

    fecha_inicio = pd.to_datetime(rango_fecha[0])
    fecha_fin = pd.to_datetime(rango_fecha[1])

    df_filtrado = df_filtrado[
        (df_filtrado["Fecha"] >= fecha_inicio)
        &
        (df_filtrado["Fecha"] <= fecha_fin)
    ]

# --------------------------------------------------
# CONTROL DE FILTRO VACÍO
# --------------------------------------------------

if df_filtrado.empty:

    st.warning(
        "No existen registros para la combinación de filtros seleccionada."
    )

    st.stop()

# --------------------------------------------------
# INDICADORES PRINCIPALES
# --------------------------------------------------

st.subheader("Indicadores principales")

col1, col2, col3, col4 = st.columns(4)

costo_total = df_filtrado["Costo"].sum()

calidad_promedio = df_filtrado["Calidad"].mean()

incidentes_promedio = df_filtrado["Incidentes"].mean()

resultado_promedio = df_filtrado["Resultado"].mean()

col1.metric(
    "Costo total",
    f"{costo_total:,.2f}"
)

col2.metric(
    "Calidad promedio",
    f"{calidad_promedio:.2f}"
)

col3.metric(
    "Incidentes promedio por registro",
    f"{incidentes_promedio:.2f}"
)

col4.metric(
    "Resultado promedio",
    f"{resultado_promedio:.2f} unidades"
)

st.caption(
    f"Registros incluidos en el análisis actual: {len(df_filtrado)}"
)

st.divider()

# --------------------------------------------------
# VISUALIZACIONES
# --------------------------------------------------

st.subheader("Análisis comparativo")

# ==================================================
# FILA 1
# ==================================================

col_graf1, col_graf2 = st.columns(2)

# 1. INCIDENTES PROMEDIO POR REGIÓN

incidentes_region = (
    df_filtrado
    .groupby("Region", as_index=False)
    .agg(
        Incidentes_promedio=("Incidentes", "mean")
    )
)

fig1 = px.bar(
    incidentes_region,
    x="Region",
    y="Incidentes_promedio",
    text_auto=".2f",
    title="Incidentes promedio por región",
    labels={
        "Region": "Región",
        "Incidentes_promedio": "Incidentes promedio"
    }
)

fig1.update_layout(
    xaxis_title="Región",
    yaxis_title="Incidentes promedio"
)

col_graf1.plotly_chart(
    fig1,
    use_container_width=True
)

# 2. INCIDENTES PROMEDIO POR UNIDAD

incidentes_unidad = (
    df_filtrado
    .groupby("Unidad", as_index=False)
    .agg(
        Incidentes_promedio=("Incidentes", "mean")
    )
)

fig2 = px.bar(
    incidentes_unidad,
    x="Unidad",
    y="Incidentes_promedio",
    text_auto=".2f",
    title="Incidentes promedio por unidad",
    labels={
        "Incidentes_promedio": "Incidentes promedio"
    }
)

fig2.update_layout(
    xaxis_title="Unidad",
    yaxis_title="Incidentes promedio"
)

col_graf2.plotly_chart(
    fig2,
    use_container_width=True
)

# ==================================================
# FILA 2
# ==================================================

col_graf3, col_graf4 = st.columns(2)

# 3. RELACIÓN ENTRE INCIDENTES Y CALIDAD

fig3 = px.scatter(
    df_filtrado,
    x="Incidentes",
    y="Calidad",
    color="Region",
    hover_data=[
        "Unidad",
        "Fecha"
    ],
    title="Relación observada entre incidentes y calidad",
    labels={
        "Region": "Región"
    }
)

fig3.update_layout(
    xaxis_title="Incidentes",
    yaxis_title="Calidad"
)

col_graf3.plotly_chart(
    fig3,
    use_container_width=True
)

# 4. RESULTADO PROMEDIO POR UNIDAD

resultado_unidad = (
    df_filtrado
    .groupby("Unidad", as_index=False)
    .agg(
        Resultado_promedio=("Resultado", "mean")
    )
)

fig4 = px.bar(
    resultado_unidad,
    x="Unidad",
    y="Resultado_promedio",
    text_auto=".1f",
    title="Resultado promedio por unidad",
    labels={
        "Resultado_promedio": "Resultado promedio"
    }
)

fig4.update_layout(
    xaxis_title="Unidad",
    yaxis_title="Resultado promedio (unidades físicas)"
)

col_graf4.plotly_chart(
    fig4,
    use_container_width=True
)

# ==================================================
# FILA 3
# ==================================================

col_graf5, col_graf6 = st.columns(2)

# 5. COSTO VS. RESULTADO

fig5 = px.scatter(
    df_filtrado,
    x="Costo",
    y="Resultado",
    color="Unidad",
    hover_data=[
        "Region",
        "Fecha"
    ],
    title="Relación observada entre costo y resultado"
)

fig5.update_layout(
    xaxis_title="Costo",
    yaxis_title="Resultado (unidades físicas)"
)

col_graf5.plotly_chart(
    fig5,
    use_container_width=True
)

# 6. DISTRIBUCIÓN DEL COSTO POR UNIDAD

fig6 = px.box(
    df_filtrado,
    x="Unidad",
    y="Costo",
    points="outliers",
    title="Distribución del costo por unidad"
)

fig6.update_layout(
    xaxis_title="Unidad",
    yaxis_title="Costo"
)

col_graf6.plotly_chart(
    fig6,
    use_container_width=True
)

# --------------------------------------------------
# EVOLUCIÓN TEMPORAL
# --------------------------------------------------

st.subheader("Evolución temporal")

evolucion = (
    df_filtrado
    .set_index("Fecha")
    .resample("ME")
    .agg(
        Costo_promedio=("Costo", "mean"),
        Incidentes_promedio=("Incidentes", "mean"),
        Resultado_promedio=("Resultado", "mean")
    )
    .reset_index()
)

fig7 = px.line(
    evolucion,
    x="Fecha",
    y="Resultado_promedio",
    markers=True,
    title="Evolución mensual del resultado promedio",
    labels={
        "Resultado_promedio": "Resultado promedio"
    }
)

fig7.update_layout(
    xaxis_title="Fecha",
    yaxis_title="Resultado promedio (unidades físicas)"
)

st.plotly_chart(
    fig7,
    use_container_width=True
)

# --------------------------------------------------
# INTERPRETACIÓN
# --------------------------------------------------

st.divider()

st.subheader("Interpretación del tablero")

st.markdown(
    """
El tablero permite:

- comparar los valores de los indicadores entre **regiones y unidades**;
- identificar diferencias en la frecuencia de **incidentes**;
- observar la distribución de **costos**;
- analizar los valores de **calidad y resultado**;
- explorar relaciones entre variables numéricas;
- estudiar la evolución de los indicadores durante el período disponible.

Las visualizaciones presentan **asociaciones y diferencias observadas en los datos**.
No permiten, por sí mismas, establecer relaciones de causa y efecto.
"""
)

# --------------------------------------------------
# LIMITACIONES Y SUPUESTOS
# --------------------------------------------------

with st.expander(
    "⚠️ Limitaciones y supuestos del análisis",
    expanded=True
):

    st.markdown(
        """
### Limitaciones

- No se dispone de información sobre el sector o actividad de la organización.
- No se proporcionó un diccionario de datos.
- Se desconoce el significado operacional exacto de algunas variables.
- Se desconocen las unidades de medida de algunas variables.
- El dataset contiene valores faltantes en determinadas columnas.
- Se detectaron registros duplicados, que fueron eliminados para el tablero.
- Las relaciones observadas entre variables no permiten establecer causalidad.
- La variable `Actividad`, aunque está almacenada como numérica, no puede
  interpretarse con certeza como una magnitud cuantitativa o como un código.
  Por este motivo no se utiliza para establecer relaciones numéricas.

### Supuestos utilizados

- `Unidad` y `Region` se consideran variables categóricas para segmentar los datos.
- `Fecha` se interpreta como la fecha asociada a cada registro.
- `Incidentes`, `Calidad` y `Costo` se tratan como variables cuantitativas
  de acuerdo con la estructura disponible en el dataset.
- La variable `Resultado` se interpreta, como supuesto de trabajo,
  como un volumen físico expresado en unidades.
- El dataset no permite determinar qué unidad física específica representa `Resultado`.
- Cada fila se considera un registro individual del conjunto de datos.
  No se afirma que represente necesariamente una operación específica.
"""
    )

# --------------------------------------------------
# DATOS ANALIZADOS
# --------------------------------------------------

with st.expander("📋 Ver datos utilizados"):

    st.write(
        f"Cantidad de registros seleccionados: **{len(df_filtrado)}**"
    )

    st.dataframe(
        df_filtrado,
        use_container_width=True
    )