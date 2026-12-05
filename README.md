# Determinantes de la Esperanza de Vida Mundial (OMS, 2000–2015)

Dashboard interactivo en **Streamlit** construido a partir del Análisis Exploratorio de Datos (EDA) de la **Tarea 3** sobre el *Dataset E: Life Expectancy – WHO (OMS / Kaggle)* (2,938 registros, 22 columnas y 193 países). Su propósito es comunicar de forma visual, interactiva y libre de jerga técnica los principales patrones asociados a la longevidad poblacional para tomadores de decisiones.

El análisis integra normalización de encabezados, imputación jerárquica de valores faltantes (mediana por país y respaldo por nivel de desarrollo), métricas descriptivas dinámicas, tres visualizaciones interactivas del EDA, validación estadística mediante prueba *t* de Welch y una narrativa ejecutiva estructurada para audiencias no técnicas.

## Enlace al dashboard publicado
* **Streamlit Community Cloud:** [Esperanza de Vida Mundial (OMS 2000–2015) · Streamlit](https://unad-tarea4-dashboard-who-pqs9gn37rkds8e7duryd7y.streamlit.app/)

## Vista previa del dashboard
![Vista previa del dashboard](assets/dashboard_preview.png)

## Hallazgos principales del EDA
* **Brecha por nivel de desarrollo:** Los países desarrollados (`Developed`) presentan una esperanza de vida promedio significativamente superior a la de los países en desarrollo (`Developing`), diferencia respaldada por la prueba *t* de Welch.
* **Asociación con escolaridad y desarrollo de recursos:** Los años promedio de escolaridad (`Schooling`) y el índice de composición de recursos (`Income composition of resources`) muestran correlaciones positivas altas con la esperanza de vida.
* **Relación inversa con mortalidad adulta y VIH/SIDA:** Mayores niveles de mortalidad adulta (`Adult Mortality`) y de mortalidad por VIH/SIDA (`HIV/AIDS`) se asocian con menor esperanza de vida al nacer.
* **Alta dispersión en variables demográficas y sanitarias:** Indicadores como `Population`, `Measles`, `infant deaths` y `under-five deaths` exhiben coeficientes de variación elevados debido a las asimetrías entre países.

## Instalación y ejecución local
1. Clonar el repositorio:
   ```bash
   git clone https://github.com/nestorvanegas-del/unad-tarea4-dashboard-who.git
   cd unad-tarea4-dashboard-who