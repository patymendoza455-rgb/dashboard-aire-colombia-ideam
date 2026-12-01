# Análisis Exploratorio de la Calidad del Aire en Colombia - Promedio Anual (IDEAM)

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://dashboard-aire-colombia-ideam-nddff8nvbecua6y6jll4tw.streamlit.app)

## Descripción del proyecto
Este proyecto presenta una aplicación interactiva desarrollada en Streamlit (Tarea 4) orientada al análisis exploratorio de datos (EDA) sobre la calidad del aire en Colombia entre 2011 y 2025. A través de visualizaciones interactivas y resúmenes estadísticos, la herramienta permite examinar el comportamiento de cada variable monitoreada en su respectiva unidad, identificar diferencias territoriales y temporales, y facilitar la lectura exploratoria de los datos ambientales a partir de los filtros seleccionados.

Para el desarrollo se utilizó el conjunto de datos oficial del IDEAM *Calidad del Aire en Colombia (Promedio Anual)* (`Calidad_del_Aire_en_Colombia_(Promedio_Anual)_20261118.csv`, ~10,4 MB), compuesto por **30.665 registros y 28 variables**. Este dataset ofrece una cobertura histórica amplia de mediciones anuales en el país, lo que permite contrastar variaciones entre estaciones, periodos y magnitudes sin mezclar variables incompatibles.

Contar con un tablero interactivo resulta clave para convertir registros tabulares extensos en una exploración ágil y reproducible, apoyando el diagnóstico preliminar de calidad del aire y la validación de patrones antes de avanzar hacia etapas de modelado o toma de decisiones técnicas.

## Dashboard en funcionamiento
![Dashboard de Calidad del Aire en Colombia](captura_dashboard.png)

**Enlace directo a Streamlit Community Cloud:** [https://dashboard-aire-colombia-ideam-nddff8nvbecua6y6jll4tw.streamlit.app](https://dashboard-aire-colombia-ideam-nddff8nvbecua6y6jll4tw.streamlit.app)

### Hallazgos principales del EDA

* **Cobertura histórica y dimensionalidad:** El conjunto de datos reúne 30.665 observaciones y 28 variables correspondientes al período 2011–2025, con distintos rangos y unidades según cada variable o contaminante; al seleccionar **PM2.5** (`ugm3`) con el criterio de la Tarea 3 se obtienen **3.711 registros** y **393 estaciones únicas** (promedio de **16,84 ugm3**, desviación estándar de **7,04 ugm3** y **58,2 %** con excedencia en el filtro activo).
* **Comportamiento temporal y variabilidad:** Las series anuales entre 2011 y 2025 muestran variaciones a lo largo del período analizado y diferencias de dispersión según el contaminante, el año y el tipo de estación filtrados, por lo que cada variable debe evaluarse en su propia unidad.
* **Diferencias territoriales y categóricas:** Los contrastes por tipo de estación (`Fija` e `Indicativa`) y ubicación se evalúan mediante pruebas de independencia Chi-cuadrado ($\alpha = 0,05$) y gráficos comparativos; por ejemplo, en **PM2.5** (`ugm3`) con el filtro activo se observa asociación estadísticamente significativa ($\chi^2 = 95,57$, $gl = 1$, $p = 1,4283 \times 10^{-22}$), sin que ello demuestre causalidad directa a partir del porcentaje o de la prueba de asociación.
* **Impacto del escalamiento y valores faltantes:** En la base de origen se identifican **13.938 filas repetidas** frente a **30.665 filas** en la base activa, además de valores faltantes y escalas heterogéneas entre variables (`StandardScaler` y `MinMaxScaler`), lo que exige revisar cuidadosamente el preprocesamiento y filtrar por contaminante antes de comparar magnitudes.

## Instalación y ejecución local

Sigue estos pasos en tu equipo para reproducir el proyecto localmente:

**Clonar o descargar el repositorio:**

```bash
git clone https://github.com/patymendoza455-rgb/dashboard-aire-colombia-ideam.git
cd dashboard-aire-colombia-ideam
pip install -r requirements.txt
streamlit run app.py
```

## Información académica
- **Nombre del estudiante:** Claudia Patricia Mendoza Paez
- **Curso:** Programación para el Análisis de Datos (Código: 203008069)
- **Grupo:** 203008069 - 17
- **Actividad:** Tarea 4 - Comunicación de resultados mediante dashboard interactivo
- **Tutor:** Marco Fidel Pechene Rodriguez
- **Escuela:** Escuela de Ciencias Básicas, Tecnología e Ingeniería (ECBTI)
- **Universidad:** Universidad Nacional Abierta y  a Distancia - UNAD
- **Fecha:** 30 de Noviembre de 2026
