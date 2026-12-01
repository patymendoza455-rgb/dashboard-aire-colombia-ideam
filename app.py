import matplotlib.pyplot as plt

import numpy as np

import pandas as pd

from scipy import stats

import seaborn as sns

import streamlit as st



st.set_page_config(

    page_title="Calidad del Aire en Colombia — IDEAM",

    layout="wide",

)



st.title(
    "Análisis Exploratorio de la Calidad del Aire en Colombia (Promedio Anual – IDEAM)"
)

st.caption("Tarea 4 - Comunicación de resultados mediante aplicación interactiva |Calidad_del_Aire_en_Colombia_(Promedio_Anual)_20261118.csv")


RUTA_CSV = "Calidad_del_Aire_en_Colombia_(Promedio_Anual)_20261118.csv"



COLS_NUMERICAS_CON_COMAS = [

    "Año",

    "Promedio",

    "Suma",

    "No. de datos",

    "Mediana",

    "Percentil 98",

    "Máximo",

    "Mínimo",

]





@st.cache_data

def cargar_datos(ruta: str) -> pd.DataFrame:

    df_cargado = pd.read_csv(ruta)

    df_cargado.columns = [c.strip() for c in df_cargado.columns]



    for col in COLS_NUMERICAS_CON_COMAS:

        if col in df_cargado.columns:

            limpia = (

                df_cargado[col]

                .astype(str)

                .str.replace(",", "", regex=False)

                .str.strip()

            )

            df_cargado[col] = pd.to_numeric(limpia, errors="coerce")



    return df_cargado





df = cargar_datos(RUTA_CSV)

st.success(f"Datos cargados correctamente: {df.shape[0]:,} filas y {df.shape[1]} columnas.")



# --- SIDEBAR: FILTROS INTERACTIVOS ---
st.sidebar.header("Filtros interactivos")

# 1. Variable monitoreada SIN opción "Todas" y con PM2.5 por defecto
opciones_variable = sorted(df["Variable"].dropna().unique().tolist())
indice_pm25 = next(
    (i for i, v in enumerate(opciones_variable) if "pm2.5" in str(v).lower() or "pm25" in str(v).lower()),
    0,
)

variable_sel = st.sidebar.selectbox(
    "Variable monitoreada",
    options=opciones_variable,
    index=indice_pm25,
    key="sb_variable_monitoreada",
)

# Filtrar primero por la variable elegida para no mezclar unidades
df_var = df[df["Variable"] == variable_sel].copy()

# Detectar unidad de medida de la variable seleccionada
col_unidad = next((c for c in ["Unidades", "Unidad", "Unidad de medida"] if c in df_var.columns), None)
unidad_sel = (
    str(df_var[col_unidad].dropna().iloc[0]).strip()
    if col_unidad and not df_var[col_unidad].dropna().empty
    else "unidad del reporte"
)

st.info(
    f"**Variable seleccionada:** {variable_sel} | **Unidad:** {unidad_sel} | "
    f"**Registros disponibles:** {len(df_var):,}"
)

# 2. Tipo de estación (adaptado a las estaciones disponibles para esa variable)
tipos_estacion = sorted(df_var["Tipo de Estación"].dropna().unique().tolist())
tipos_sel = st.sidebar.multiselect(
    "Tipo de estación",
    options=tipos_estacion,
    default=tipos_estacion,
    key="ms_tipo_estacion",
)

# 3. Rango de años (adaptado a la variable seleccionada)
anio_min = int(df_var["Año"].min())
anio_max = int(df_var["Año"].max())
rango_anios = st.sidebar.slider(
    "Rango de años",
    min_value=anio_min,
    max_value=anio_max,
    value=(anio_min, anio_max),
    key="sl_rango_anios",
)

# 4. Promedio anual máximo (calculado SOLO sobre la variable seleccionada y con su unidad)
prom_min = float(df_var["Promedio"].min())
prom_max = float(df_var["Promedio"].max())
prom_limite = st.sidebar.slider(
    f"Promedio anual máximo ({unidad_sel})",
    min_value=prom_min,
    max_value=prom_max,
    value=prom_max,
    key="sl_prom_limite",
)

# Aplicar filtros sobre df_var
df_filtrado = df_var[
    (df_var["Año"] >= rango_anios[0])
    & (df_var["Año"] <= rango_anios[1])
    & (df_var["Promedio"] <= prom_limite)
].copy()

if tipos_sel:
    df_filtrado = df_filtrado[df_filtrado["Tipo de Estación"].isin(tipos_sel)]
else:
    df_filtrado = df_filtrado.iloc[0:0]

st.sidebar.markdown("---")
st.sidebar.caption(f"Registros visibles: **{len(df_filtrado):,}** de {len(df_var):,} ({variable_sel})")

# --- SECCIÓN 1: EXPLORACIÓN DE DATOS ---
st.header("1. Exploración de datos")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Conteo de registros", f"{len(df_filtrado):,}")
col2.metric(
    f"Media ({unidad_sel})",
    f"{df_filtrado['Promedio'].mean():.2f}" if not df_filtrado.empty else "N/A",
)
col3.metric(
    f"Desviación estándar ({unidad_sel})",
    f"{df_filtrado['Promedio'].std():.2f}" if len(df_filtrado) > 1 else "N/A",
)
col4.metric("Estaciones únicas", f"{df_filtrado['Estación'].nunique():,}")

st.subheader("Tabla filtrable de registros")
st.dataframe(df_filtrado, use_container_width=True, height=320)


# --- SECCIÓN 2: VISUALIZACIONES ---

st.header("2. Visualizaciones")



if df_filtrado.empty:

    st.warning("No hay datos con los filtros actuales para dibujar los gráficos.")

else:

    g1, g2, g3 = st.columns(3)



    with g1:

        st.subheader("Top variables por promedio")

        top_vars = (

            df_filtrado.groupby("Variable", as_index=False)["Promedio"]

            .mean()

            .sort_values("Promedio", ascending=False)

            .head(8)

        )

        fig1, ax1 = plt.subplots(figsize=(5.5, 4))

        sns.barplot(data=top_vars, x="Promedio", y="Variable", hue="Variable", ax=ax1, palette="viridis", legend=False)

        ax1.set_title("Promedio por variable")

        ax1.set_xlabel("Promedio")

        ax1.set_ylabel("Variable")

        st.pyplot(fig1)

        plt.close(fig1)



    with g2:

        st.subheader("Evolución anual")

        serie_anual = (

            df_filtrado.groupby("Año", as_index=False)["Promedio"]

            .mean()

            .sort_values("Año")

        )

        fig2, ax2 = plt.subplots(figsize=(5.5, 4))

        sns.lineplot(

            data=serie_anual,

            x="Año",

            y="Promedio",

            marker="o",

            ax=ax2,

            color="#1f77b4",

        )

        ax2.set_title("Promedio anual")

        ax2.set_xlabel("Año")

        ax2.set_ylabel("Promedio")

        ax2.grid(True, linestyle="--", alpha=0.4)

        st.pyplot(fig2)

        plt.close(fig2)



    with g3:

        st.subheader("Distribución por tipo de estación")

        df_box = df_filtrado.dropna(subset=["Tipo de Estación", "Promedio"])

        fig3, ax3 = plt.subplots(figsize=(5.5, 4))

        if not df_box.empty:

            sns.boxplot(

                data=df_box,

                x="Tipo de Estación",

                y="Promedio",

                ax=ax3,

                palette="Set2",

            )

        ax3.set_title("Dispersión por tipo de estación")

        ax3.set_xlabel("Tipo de estación")

        ax3.set_ylabel("Promedio")

        st.pyplot(fig3)

        plt.close(fig3)



# --- SECCIÓN 3: VALIDACIÓN ESTADÍSTICA ---

st.header("3. Validación estadística")



df_test = df_filtrado.dropna(subset=["Tipo de Estación"]).copy()

df_test["Tiene_Excedencia"] = df_test["Excedencias limite actual"].fillna(0) > 0

tabla_contingencia = pd.crosstab(

    df_test["Tipo de Estación"], df_test["Tiene_Excedencia"]

)



if tabla_contingencia.shape == (2, 2):

    chi2_stat, p_val, dof, expected = stats.chi2_contingency(tabla_contingencia)

    st.write(

        f"**Prueba Chi-cuadrado (Tipo de estación vs. Presencia de excedencias):** "

        f"estadístico = `{chi2_stat:.2f}`, gl = `{dof}`, valor p = `{p_val:.4e}`."

    )

    if (expected < 5).any():

        st.caption(

            "Nota: alguna celda tiene frecuencia esperada menor a 5 en el filtro actual; "

            "interpreta el valor p con cautela."

        )

    cats = list(tabla_contingencia.index)

    if p_val < 0.05:

        st.info(

            f"En palabras sencillas: **sí existe una diferencia estadísticamente significativa** "

            f"en la frecuencia de excedencias entre Fija y Indicativa."

        )

    else:

        st.info(

            f"En palabras sencillas: **no se observa una diferencia estadísticamente significativa** "

            f"en la frecuencia de excedencias entre Fija y Indicativa."

        )

else:

    st.info(

        "No hay suficientes categorías completas (2x2) en la selección actual para ejecutar "

        "la prueba Chi-cuadrado."

    )

st.header("4. Hallazgos")

st.markdown("""
- **Cobertura amplia con fuertes contrastes:** El registro anual reúne un amplio volumen de mediciones en distintas variables y estaciones del país, con valores muy distintos según la magnitud de cada variable o contaminante.
- **El filtro cambia la lectura del panorama:** Al seleccionar una variable específica (como PM2.5, PM10 u O3) o un rango de años, las métricas y gráficos permiten distinguir comportamientos puntuales que quedan ocultos al mirar todo el conjunto junto.
- **Importancia del seguimiento continuo:** Revisar cómo cambian los promedios por año y qué estaciones presentan excedentes ayuda a priorizar zonas y períodos donde conviene reforzar el control ambiental.
""")


st.header("5. Narrativa analítica para audiencia no técnica")

st.markdown("""
#### ¿Qué analicé?
Se analizó el historial anual de calidad del aire en Colombia recopilado por el IDEAM, compuesto por 30.665 registros y 28 variables que documentan el comportamiento de distintos contaminantes y estaciones de monitoreo a lo largo del territorio nacional entre 2011 y 2025. El objetivo consistió en sintetizar el comportamiento general de los registros e identificar diferencias relevantes al comparar el panorama nacional frente a escenarios específicos por variable o período.

#### ¿Qué encontré?
La revisión de los registros evidencia una marcada heterogeneidad en los niveles reportados: determinadas variables y estaciones concentran valores elevados y episodios críticos, mientras que otras permanecen dentro de rangos considerablemente inferiores. Asimismo, el comportamiento varía de manera sustancial según el contaminante seleccionado y el año de observación, existiendo diferencias claras entre los tipos de estación respecto a la frecuencia con la que se registran superaciones o valores atípicos.

#### ¿Qué significa?
Evaluar únicamente un promedio agregado a escala nacional puede encubrir problemáticas locales o picos de contaminación ocurridos en zonas y períodos puntuales. Cuando un contaminante o una estación presenta superaciones reiteradas, ello refleja focos específicos de presión ambiental que demandan intervención diferenciada, dado que la exposición al riesgo no se distribuye de forma homogénea en todo el país.

#### ¿Qué se recomendaría?
Se recomienda focalizar la vigilancia ambiental y las medidas preventivas en aquellas estaciones, variables y períodos donde se observan los niveles más altos o recurrentes, evitando estrategias uniformes que diluyen los recursos de control. De igual manera, resulta pertinente mantener un seguimiento periódico de la evolución interanual y fortalecer el monitoreo continuo en los puntos de mayor sensibilidad para facilitar respuestas oportunas ante incrementos abruptos.
""")

st.subheader("Visualizaciones de apoyo para la toma de decisiones")

cols_numericas = df.select_dtypes(include="number").columns.tolist()

col_valor = next(
    (c for c in cols_numericas if any(k in c.lower() for k in ["promedio", "valor", "concentracion", "medicion"])),
    cols_numericas[0] if cols_numericas else None
)

col_anio = next(
    (c for c in df.columns if any(k in c.lower() for k in ["ano", "año", "year", "fecha"])),
    None
)

# Priorizar columnas categóricas legibles y excluir códigos/IDs
candidatas_categoria = [
    c for c in df.select_dtypes(exclude="number").columns.tolist()
    if c != col_anio and not any(bad in c.lower() for bad in ["codigo", "código", "id", "fecha", "hora"])
]

palabras_prioridad = ["tipo", "variable", "contaminante", "estacion", "estación", "departamento", "municipio", "ciudad"]
col_categoria = next(
    (c for p in palabras_prioridad for c in candidatas_categoria if p in c.lower()),
    candidatas_categoria[0] if candidatas_categoria else None
)

# Visualización 1: Comparación por categoría legible
st.markdown("**Comparación de niveles promedio según categoría de monitoreo**")
st.caption("Permite identificar qué categoría registra mayores valores promedio en el conjunto de datos.")

if col_categoria and col_valor:
    resumen_cat = (
        df.groupby(col_categoria, dropna=True)[col_valor]
        .mean()
        .sort_values(ascending=False)
        .head(10)
    )
    st.bar_chart(resumen_cat)

# Visualización 2: Tendencia a lo largo del tiempo
st.markdown("**Tendencia de las mediciones registradas a lo largo del tiempo**")
st.caption("Muestra cómo varía el promedio año tras año para detectar aumentos o descensos.")

if col_anio and col_valor:
    resumen_tiempo = (
        df.groupby(col_anio, dropna=True)[col_valor]
        .mean()
        .sort_index()
    )
    st.line_chart(resumen_tiempo)


