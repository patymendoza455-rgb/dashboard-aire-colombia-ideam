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
st.caption(
    "Tarea 4 - Comunicación de resultados mediante aplicación interactiva | "
    "Calidad_del_Aire_en_Colombia_(Promedio_Anual)_20261118.csv"
)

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

VARIABLES_METEOROLOGICAS = {
    "temperatura",
    "presión",
    "presion",
    "lluvia",
    "precipitación",
    "precipitacion",
    "humedad",
    "velocidad del viento",
    "dirección del viento",
    "direccion del viento",
    "radiación solar",
    "radiacion solar",
}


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


df_raw = cargar_datos(RUTA_CSV)
filas_repetidas_total = int(df_raw.duplicated().sum())

# --- SIDEBAR: FILTROS INTERACTIVOS ---
st.sidebar.header("Filtros interactivos")

# Tratamiento de filas repetidas (13.938 en origen): ajusta según tu criterio exacto en Tarea 3
criterio_duplicados = st.sidebar.selectbox(
    "Filas repetidas (criterio Tarea 3)",
    options=["Conservar como en Tarea 3", "Eliminar duplicados exactos"],
    index=0,
    key="sb_criterio_duplicados",
)

if criterio_duplicados == "Eliminar duplicados exactos":
    df = df_raw.drop_duplicates().copy()
else:
    df = df_raw.copy()

st.sidebar.caption(
    f"Filas repetidas en origen: **{filas_repetidas_total:,}** | "
    f"Filas en base activa: **{len(df):,}** ({df.shape[1]} columnas)."
)

# 1. Contaminante obligatorio SIN opción "Todas" y con PM2.5 por defecto
todas_variables = sorted(df["Variable"].dropna().unique().tolist())
contaminantes_disponibles = [
    v for v in todas_variables if str(v).strip().lower() not in VARIABLES_METEOROLOGICAS
]
opciones_variable = contaminantes_disponibles if contaminantes_disponibles else todas_variables

indice_pm25 = next(
    (
        i
        for i, v in enumerate(opciones_variable)
        if "pm2.5" in str(v).lower() or "pm25" in str(v).lower()
    ),
    0,
)

variable_sel = st.sidebar.selectbox(
    "Contaminante monitoreado",
    options=opciones_variable,
    index=indice_pm25,
    key="sb_variable_monitoreada",
)

# Filtrar primero por el contaminante elegido para no mezclar unidades
df_var = df[df["Variable"] == variable_sel].copy()

col_unidad = next(
    (c for c in ["Unidades", "Unidad", "Unidad de medida"] if c in df_var.columns),
    None,
)
unidad_sel = (
    str(df_var[col_unidad].dropna().iloc[0]).strip()
    if col_unidad and not df_var[col_unidad].dropna().empty
    else "unidad del reporte"
)

st.info(
    f"**Contaminante activo:** {variable_sel} | **Unidad:** {unidad_sel} | "
    f"**Registros del contaminante:** {len(df_var):,}"
)

# 2. Tipo de estación
tipos_estacion = sorted(df_var["Tipo de Estación"].dropna().unique().tolist())
tipos_sel = st.sidebar.multiselect(
    "Tipo de estación",
    options=tipos_estacion,
    default=tipos_estacion,
    key="ms_tipo_estacion",
)

# 3. Rango de años
anio_min = int(df_var["Año"].min())
anio_max = int(df_var["Año"].max())
rango_anios = st.sidebar.slider(
    "Rango de años",
    min_value=anio_min,
    max_value=anio_max,
    value=(anio_min, anio_max),
    key="sl_rango_anios",
)

# 4. Límite máximo de promedio anual (en la unidad del contaminante seleccionado)
prom_min = float(df_var["Promedio"].min())
prom_max = float(df_var["Promedio"].max())
prom_limite = st.sidebar.slider(
    f"Límite de promedio anual ({unidad_sel})",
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
st.sidebar.caption(
    f"Registros filtrados: **{len(df_filtrado):,}** de {len(df_var):,} ({variable_sel})"
)

# --- SECCIÓN 1: EXPLORACIÓN DE DATOS ---
st.header("1. Exploración de datos")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Registros filtrados", f"{len(df_filtrado):,}")
col2.metric(
    f"Promedio ({unidad_sel})",
    f"{df_filtrado['Promedio'].mean():.2f}" if not df_filtrado.empty else "N/A",
)
col3.metric(
    f"Desviación estándar ({unidad_sel})",
    f"{df_filtrado['Promedio'].std():.2f}" if len(df_filtrado) > 1 else "N/A",
)
col4.metric(
    "Estaciones únicas",
    f"{df_filtrado['Estación'].nunique():,}" if "Estación" in df_filtrado.columns else "N/A",
)

st.subheader("Tabla filtrable de registros")
st.dataframe(df_filtrado, use_container_width=True, height=300)

# --- SECCIÓN 2: VISUALIZACIONES ESENCIALES ---
st.header("2. Visualizaciones esenciales")

col_territorio = next(
    (
        c
        for c in [
            "Departamento",
            "Municipio",
            "Autoridad Ambiental",
            "Área Metropolitana",
            "Area Metropolitana",
        ]
        if c in df_filtrado.columns and df_filtrado[c].notna().any()
    ),
    None,
)

if df_filtrado.empty:
    st.warning("No hay datos con los filtros actuales para dibujar las visualizaciones.")
else:
    num_cols_principales = 3 if col_territorio else 2
    cols_graf = st.columns(num_cols_principales)

    # 1. Evolución anual
    with cols_graf[0]:
        st.subheader("Evolución anual")
        serie_anual = (
            df_filtrado.groupby("Año", as_index=False)["Promedio"]
            .mean()
            .sort_values("Año")
        )
        fig1, ax1 = plt.subplots(figsize=(5.5, 4))
        sns.lineplot(
            data=serie_anual,
            x="Año",
            y="Promedio",
            marker="o",
            ax=ax1,
            color="#1f77b4",
        )
        ax1.set_title(f"{variable_sel}: promedio anual")
        ax1.set_xlabel("Año")
        ax1.set_ylabel(f"Promedio ({unidad_sel})")
        ax1.grid(True, linestyle="--", alpha=0.4)
        st.pyplot(fig1)
        plt.close(fig1)
        st.caption(
            f"Conclusión: Muestra cómo varía el promedio anual de {variable_sel} ({unidad_sel}) "
            f"entre {rango_anios[0]} y {rango_anios[1]} según los filtros activos."
        )

    # 2. Porcentaje de excedencias por tipo de estación
    with cols_graf[1]:
        st.subheader("% de excedencias por tipo de estación")
        df_exc = df_filtrado.dropna(subset=["Tipo de Estación"]).copy()
        if "Excedencias limite actual" in df_exc.columns and not df_exc.empty:
            df_exc["Tiene_Excedencia"] = df_exc["Excedencias limite actual"].fillna(0) > 0
            pct_tipo = (
                df_exc.groupby("Tipo de Estación", as_index=False)["Tiene_Excedencia"]
                .mean()
            )
            pct_tipo["Porcentaje"] = pct_tipo["Tiene_Excedencia"] * 100

            fig2, ax2 = plt.subplots(figsize=(5.5, 4))
            sns.barplot(
                data=pct_tipo,
                x="Tipo de Estación",
                y="Porcentaje",
                hue="Tipo de Estación",
                ax=ax2,
                palette="Set2",
                legend=False,
            )
            ax2.set_title(f"Excedencias (%) — {variable_sel}")
            ax2.set_xlabel("Tipo de estación")
            ax2.set_ylabel("Registros con excedencia (%)")
            ax2.set_ylim(0, 100)
            st.pyplot(fig2)
            plt.close(fig2)
            st.caption(
                "Conclusión: Compara el porcentaje de registros con excedencia por tipo de estación "
                "para el contaminante filtrado; este porcentaje no demuestra que el tipo de estación sea la causa."
            )
        else:
            st.info("No está disponible la columna de excedencias para este filtro.")

    # 3. Comparación territorial (si forma parte del dataset y responde a df_filtrado)
    if col_territorio:
        with cols_graf[2]:
            st.subheader(f"Comparación por {col_territorio.lower()}")
            top_terr = (
                df_filtrado.groupby(col_territorio, as_index=False)["Promedio"]
                .mean()
                .sort_values("Promedio", ascending=False)
                .head(8)
            )
            fig3, ax3 = plt.subplots(figsize=(5.5, 4))
            sns.barplot(
                data=top_terr,
                x="Promedio",
                y=col_territorio,
                hue=col_territorio,
                ax=ax3,
                palette="viridis",
                legend=False,
            )
            ax3.set_title(f"Top {col_territorio} — {variable_sel}")
            ax3.set_xlabel(f"Promedio ({unidad_sel})")
            ax3.set_ylabel(col_territorio)
            st.pyplot(fig3)
            plt.close(fig3)
            st.caption(
                f"Conclusión: Contrasta el promedio de {variable_sel} ({unidad_sel}) en las principales "
                f"unidades de {col_territorio.lower()} dentro del filtro actual."
            )

# --- SECCIÓN 3: VALIDACIÓN ESTADÍSTICA POR CONTAMINANTE ---
st.header("3. Validación estadística")

df_test = df_filtrado.dropna(subset=["Tipo de Estación"]).copy()
if "Excedencias limite actual" in df_test.columns and not df_test.empty:
    df_test["Tiene_Excedencia"] = df_test["Excedencias limite actual"].fillna(0) > 0
    tabla_contingencia = pd.crosstab(
        df_test["Tipo de Estación"], df_test["Tiene_Excedencia"]
    )
    tabla_pct = (
        pd.crosstab(
            df_test["Tipo de Estación"], df_test["Tiene_Excedencia"], normalize="index"
        )
 * 100
    )

    st.caption(
        f"Prueba aplicada sobre **{variable_sel}** ({unidad_sel}) con el filtro activo actual."
    )
    if True in tabla_pct.columns:
        resumen_pct = tabla_pct.get(True, pd.Series(0.0, index=tabla_pct.index)).to_frame(name="% con excedencia")
    else:
        resumen_pct = tabla_pct.assign(**{"% con excedencia": 0.0})[["% con excedencia"]]

    if tabla_contingencia.shape == (2, 2):
        chi2_stat, p_val, dof, expected = stats.chi2_contingency(tabla_contingencia)
        st.write(
            f"**Prueba Chi-cuadrado ({variable_sel} — Tipo de estación vs. Presencia de excedencias):** "
            f"estadístico = `{chi2_stat:.2f}`, gl = `{dof}`, valor p = `{p_val:.4e}`."
        )
        if (expected < 5).any():
            st.caption(
                "Nota: alguna celda tiene frecuencia esperada menor a 5 en el filtro actual; "
                "interpreta el valor p con cautela."
            )
        if p_val < 0.05:
            st.info(
                f"Lectura estadística: para **{variable_sel}** en la selección actual, **existe una asociación "
                "estadísticamente significativa** entre el tipo de estación y la presencia de excedencias. "
                "Esto no demuestra que el tipo de estación sea la causa de las excedencias."
            )
        else:
            st.info(
                f"Lectura estadística: para **{variable_sel}** en la selección actual, **no se observa una "
                "asociación estadísticamente significativa** entre el tipo de estación y la presencia de excedencias."
            )
    else:
        st.info(
            "No hay suficientes categorías completas (2x2) en la selección actual para ejecutar "
            "la prueba Chi-cuadrado."
        )
else:
    st.info("No hay datos o columna de excedencias suficientes para la prueba estadística.")

# --- SECCIÓN 4: HALLAZGOS ---
st.header("4. Hallazgos")

total_visibles = len(df_filtrado)
prom_visible = df_filtrado["Promedio"].mean() if total_visibles > 0 else np.nan
pct_exc_global = (
    (df_filtrado["Excedencias limite actual"].fillna(0) > 0).mean() * 100
    if ("Excedencias limite actual" in df_filtrado.columns and total_visibles > 0)
    else np.nan
)

hallazgo_1 = (
    f"**Evaluación por contaminante y unidad:** Analizar **{variable_sel}** ({unidad_sel}) por separado "
    "evita promediar variables de distinta naturaleza o unidad, como contaminantes y mediciones meteorológicas."
)
hallazgo_2 = (
    f"**Cifras del filtro activo:** Se analizan **{total_visibles:,}** registros en el período "
    f"**{rango_anios[0]}–{rango_anios[1]}**, con un promedio de **{prom_visible:.2f} {unidad_sel}**"
    + (f" y **{pct_exc_global:.1f} %** con excedencia." if pd.notna(pct_exc_global) else ".")
    if total_visibles > 0
    else "**Sin registros en el filtro activo:** Ajusta los filtros para obtener métricas del subconjunto."
)
hallazgo_3 = (
    "**Alcance de los resultados:** Las diferencias observadas entre años, territorios o tipos de estación "
    "corresponden al subconjunto filtrado y no prueban causalidad directa a partir del porcentaje o la "
    "prueba de asociación."
)

st.markdown(f"- {hallazgo_1}\n- {hallazgo_2}\n- {hallazgo_3}")

# --- SECCIÓN 5: NARRATIVA ANALÍTICA PARA AUDIENCIA NO TÉCNICA ---
st.header("5. Narrativa analítica para audiencia no técnica")

detalle_excedencia = (
    f" y **{pct_exc_global:.1f} %** de registros con excedencia."
    if pd.notna(pct_exc_global)
    else "."
)

st.markdown(f"""
#### ¿Qué analicé?
Se examinaron los registros anuales de calidad del aire del IDEAM (2011–2025; base original de 30.665 filas y 28 columnas), enfocando la lectura en **{variable_sel}** ({unidad_sel}) para el rango **{rango_anios[0]}–{rango_anios[1]}** y tratando cada contaminante en su propia unidad.

#### ¿Qué encontré?
En la selección actual de **{variable_sel}** ({unidad_sel}), se reúnen **{total_visibles:,}** registros con un promedio de **{prom_visible:.2f} {unidad_sel}**{detalle_excedencia} Los valores y porcentajes cambian según el contaminante, el rango de años, el límite de promedio y el tipo de estación filtrados, lo que permite observar diferencias sin mezclar variables incompatibles.

#### ¿Qué significa?
Mezclar variables con distintas unidades o mirar solo un valor agregado sin filtrar puede distorsionar la lectura de los datos. Revisar **{variable_sel}** con su unidad y los filtros activos permite identificar dónde se concentran mayores promedios o porcentajes de excedencia, sabiendo que una diferencia o asociación estadística no establece por sí sola una relación de causa y efecto.

#### ¿Qué se recomendaría?
Conviene analizar cada contaminante con su unidad y criterio de referencia correspondientes, concentrando la revisión y el seguimiento en las estaciones, territorios o períodos que presenten mayores promedios o porcentajes de excedencia dentro del filtro seleccionado, y complementar esta lectura con información operativa y de cobertura de las estaciones.
""")

# --- SECCIÓN 6: GRÁFICOS DE APOYO (RESPONDIENDO A LOS FILTROS ACTIVOS) ---
with st.expander("Gráficos de apoyo de la Tarea 3 (responden a los filtros activos)"):
    if df_filtrado.empty:
        st.info("No hay registros filtrados para mostrar gráficos de apoyo.")
    else:
        ap1, ap2 = st.columns(2)

        with ap1:
            st.markdown(f"**Dispersión por tipo de estación ({variable_sel})**")
            df_box_apoyo = df_filtrado.dropna(subset=["Tipo de Estación", "Promedio"])
            fig_ap1, ax_ap1 = plt.subplots(figsize=(5.5, 3.8))
            if not df_box_apoyo.empty:
                sns.boxplot(
                    data=df_box_apoyo,
                    x="Tipo de Estación",
                    y="Promedio",
                    ax=ax_ap1,
                    palette="Set2",
                )
            ax_ap1.set_title(f"Dispersión ({unidad_sel})")
            ax_ap1.set_xlabel("Tipo de estación")
            ax_ap1.set_ylabel(f"Promedio ({unidad_sel})")
            st.pyplot(fig_ap1)
            plt.close(fig_ap1)

        with ap2:
            st.markdown(f"**Distribución de promedios filtrados ({variable_sel})**")
            fig_ap2, ax_ap2 = plt.subplots(figsize=(5.5, 3.8))
            sns.histplot(
                data=df_filtrado,
                x="Promedio",
                bins=20,
                kde=True,
                ax=ax_ap2,
                color="#2b8cbe",
            )
            ax_ap2.set_title(f"Histograma — {variable_sel}")
            ax_ap2.set_xlabel(f"Promedio ({unidad_sel})")
            ax_ap2.set_ylabel("Frecuencia")
            st.pyplot(fig_ap2)
            plt.close(fig_ap2)
