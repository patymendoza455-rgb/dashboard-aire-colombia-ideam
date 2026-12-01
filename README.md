# Análisis Exploratorio de la Calidad del Aire en Colombia - Promedio Anual (IDEAM)

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://TU-URL-DE-STREAMLIT.streamlit.app)

## Descripción del proyecto
Este proyecto presenta una aplicación interactiva desarrollada en Streamlit (Tarea 4) orientada al análisis exploratorio de datos (EDA) sobre la calidad del aire en Colombia entre 2011 y 2025. A través de visualizaciones interactivas y resúmenes estadísticos, la herramienta permite examinar el comportamiento de los contaminantes atmosféricos, identificar diferencias territoriales y temporales, y facilitar la lectura exploratoria de los datos ambientales.

Para el desarrollo se utilizó el conjunto de datos oficial del IDEAM *Calidad del Aire en Colombia (Promedio Anual)* (`Calidad_del_Aire_en_Colombia_(Promedio_Anual)_20261118.csv`, ~10,4 MB), compuesto por **30.665 registros y 28 variables**. Este dataset ofrece una cobertura histórica amplia y estandarizada de mediciones anuales en el país, lo que permite contrastar variaciones entre estaciones, periodos y magnitudes sin depender de consultas manuales aisladas.

Contar con un tablero interactivo resulta clave para convertir registros tabulares extensos en una exploración ágil y reproducible, apoyando el diagnóstico preliminar de calidad del aire y la validación de patrones antes de avanzar hacia etapas de modelado o toma de decisiones técnicas.

## Dashboard en funcionamiento
![Dashboard de Calidad del Aire en Colombia](captura_dashboard.png)

**Enlace directo a Streamlit Community Cloud:** [https://dashboard-aire-colombia-ideam-nddff8nvbecua6y6jll4tw.streamlit.app](https://dashboard-aire-colombia-ideam-nddff8nvbecua6y6jll4tw.streamlit.app)

## Hallazgos principales del EDA
- **Cobertura histórica y dimensionalidad:** El dataset reúne 30.665 observaciones y 28 variables correspondientes al periodo 2011–2025, con alta dispersión entre variables y estaciones de monitoreo.
- **Comportamiento temporal y variabilidad:** Las series anuales muestran fluctuaciones marcadas a lo largo del periodo analizado, acompañadas de diferencias en los niveles de dispersión y valores atípicos según el contaminante y la ubicación.
- **Diferencias territoriales y categóricas:** Los cruces por categorías y ubicaciones evidencian contrastes claros entre zonas y estaciones, reforzados por pruebas de independencia ($\alpha = 0,05$) y contrastes visuales.
- **Impacto del escalamiento y valores faltantes:** La presencia de datos ausentes y escalas heterogéneas exige revisar cuidadosamente el preprocesamiento y la estandarización (`StandardScaler` y `MinMaxScaler`) antes de interpretar comparaciones directas.

## Instalación y ejecución local
Sigue estos pasos en tu equipo para reproducir el proyecto localmente:

1. **Clonar o descargar el repositorio:**
   ```bash
   git clone [https://github.com/patymendoza455-rgb/dashboard-aire-colombia-ideam.git](https://github.com/patymendoza455-rgb/dashboard-aire-colombia-ideam.git)
   cd dashboard-aire-colombia-ideam

## Información académica
- **Nombre del estudiante:** Claudia Patricia Mendoza Paez
- **Curso:** Programación para el Análisis de Datos (Código: 203008069)
- **Grupo:** 203008069 - 17
- **Actividad:** Tarea 4 - Comunicación de resultados mediante dashboard interactivo
- **Tutor:** Marco Fidel Pechene Rodriguez
- **Escuela:** Escuela de Ciencias Básicas, Tecnología e Ingeniería (ECBTI)
- **Universidad:** Universidad Nacional Abierta y  a Distancia - UNAD
- **Fecha:** 30 de Noviembre de 2026
