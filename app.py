from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import streamlit as st

st.set_page_config(
    page_title="Esperanza de Vida Mundial (OMS 2000-2015)",
    page_icon="🌍",
    layout="wide",
)

sns.set_theme(style="whitegrid", context="notebook")
PALETA_ESTATUS = {"Developed": "#1B4F72", "Developing": "#D35400"}
ETIQUETAS_ESTATUS = {
    "Developed": "Países desarrollados",
    "Developing": "Países en desarrollo",
}


@st.cache_data(show_spinner="Cargando y preparando datos de la OMS...")
def cargar_datos() -> pd.DataFrame:
    ruta = Path("Life Expectancy Data.csv")
    if not ruta.exists():
        raise FileNotFoundError("No se encontró 'Life Expectancy Data.csv' en la carpeta del proyecto.")

    df = pd.read_csv(ruta)
    df.columns = [" ".join(c.strip().split()) for c in df.columns]

    cols_num = df.select_dtypes(include=[np.number]).columns.tolist()
    for col in cols_num:
        df[col] = df[col].fillna(df.groupby("Country")[col].transform("median"))
        df[col] = df[col].fillna(df.groupby("Status")[col].transform("median"))
        if df[col].isna().any():
            df[col] = df[col].fillna(df[col].median())

    df["Estatus_ES"] = df["Status"].map(ETIQUETAS_ESTATUS)
    return df


try:
    df_base = cargar_datos()
except FileNotFoundError as exc:
    st.error(str(exc))
    st.stop()

st.title("🌍 Determinantes de la Esperanza de Vida Mundial (OMS, 2000–2015)")
st.caption("Dashboard interactivo del EDA (Tarea 3) — Dataset E: Life Expectancy (WHO / Kaggle)")

# Sidebar con filtros interactivos
with st.sidebar:
    st.header("Filtros interactivos")

    estatus_opts = sorted(df_base["Status"].unique().tolist())
    estatus_sel = st.multiselect(
        "Nivel de desarrollo (Status):",
        options=estatus_opts,
        default=estatus_opts,
        format_func=lambda x: f"{ETIQUETAS_ESTATUS.get(x, x)} ({x})",
    )

    anio_min, anio_max = int(df_base["Year"].min()), int(df_base["Year"].max())
    rango_anio = st.slider(
        "Rango de años (Year):",
        min_value=anio_min,
        max_value=anio_max,
        value=(anio_min, anio_max),
        step=1,
    )

    esc_min = float(np.floor(df_base["Schooling"].min()))
    esc_max = float(np.ceil(df_base["Schooling"].max()))
    rango_esc = st.slider(
        "Años de escolaridad (Schooling):",
        min_value=esc_min,
        max_value=esc_max,
        value=(esc_min, esc_max),
        step=0.5,
    )

df_filt = df_base[
    (df_base["Status"].isin(estatus_sel))
    & (df_base["Year"].between(rango_anio[0], rango_anio[1]))
    & (df_base["Schooling"].between(rango_esc[0], rango_esc[1]))
].copy()

if df_filt.empty:
    st.warning("No hay registros con los filtros seleccionados. Ajusta al menos un filtro en el panel lateral.")
    st.stop()

# 1. Exploración de datos
st.header("1. Exploración de datos")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Conteo de registros", f"{len(df_filt):,}")
c2.metric("Esperanza de vida media", f"{df_filt['Life expectancy'].mean():.2f} años")
c3.metric("Desviación estándar", f"{df_filt['Life expectancy'].std():.2f} años" if len(df_filt) > 1 else "0.00 años")
c4.metric("Países representados", f"{df_filt['Country'].nunique()}")

cols_tabla = [
    "Country",
    "Year",
    "Estatus_ES",
    "Life expectancy",
    "Schooling",
    "Adult Mortality",
    "GDP",
    "HIV/AIDS",
]
st.dataframe(
    df_filt[cols_tabla].rename(
        columns={
            "Country": "País",
            "Year": "Año",
            "Estatus_ES": "Nivel de desarrollo",
            "Life expectancy": "Esperanza de vida (años)",
            "Schooling": "Escolaridad (años)",
            "Adult Mortality": "Mortalidad adulta",
            "GDP": "PIB (GDP)",
            "HIV/AIDS": "Mortalidad VIH/SIDA",
        }
    ),
    use_container_width=True,
    height=320,
)

# 2. Visualizaciones interactivas (3 gráficos heredados de Tarea 3 Parte 3)
st.header("2. Visualizaciones interactivas")
v1, v2, v3 = st.columns(3)

with v1:
    fig1, ax1 = plt.subplots(figsize=(5.2, 3.8))
    sns.histplot(data=df_filt, x="Life expectancy", kde=True, bins=22, color="#2E86C1", ax=ax1)
    ax1.set_title("Distribución de esperanza de vida")
    ax1.set_xlabel("Años de vida al nacer")
    ax1.set_ylabel("Registros país-año")
    st.pyplot(fig1)
    plt.close(fig1)

with v2:
    fig2, ax2 = plt.subplots(figsize=(5.2, 3.8))
    sns.boxplot(
        data=df_filt,
        x="Status",
        y="Life expectancy",
        hue="Status",
        palette=PALETA_ESTATUS,
        legend=False,
        ax=ax2,
    )
    ax2.set_title("Esperanza de vida por estatus")
    ax2.set_xlabel("Estatus del país")
    ax2.set_ylabel("Años de vida al nacer")
    st.pyplot(fig2)
    plt.close(fig2)

with v3:
    fig3, ax3 = plt.subplots(figsize=(5.2, 3.8))
    sns.scatterplot(
        data=df_filt,
        x="Schooling",
        y="Life expectancy",
        hue="Status",
        palette=PALETA_ESTATUS,
        alpha=0.65,
        ax=ax3,
    )
    ax3.set_title("Escolaridad vs. esperanza de vida")
    ax3.set_xlabel("Años promedio de escolaridad")
    ax3.set_ylabel("Años de vida al nacer")
    st.pyplot(fig3)
    plt.close(fig3)

# 3. Validación estadística (Prueba t de Welch de Tarea 3 Parte 1 en lenguaje claro)
st.header("3. Validación estadística")
g_dev = df_base[df_base["Status"] == "Developed"]["Life expectancy"]
g_ing = df_base[df_base["Status"] == "Developing"]["Life expectancy"]
t_stat, p_val = stats.ttest_ind(g_dev, g_ing, equal_var=False)
brecha = g_dev.mean() - g_ing.mean()

st.write(
    f"Al comparar los países desarrollados (promedio de **{g_dev.mean():.2f} años**) frente a los países "
    f"en desarrollo (promedio de **{g_ing.mean():.2f} años**) en todo el historial de la OMS, existe una "
    f"diferencia promedio de **{brecha:.2f} años**. El contraste estadístico (prueba *t* de Welch: "
    f"estadístico = `{t_stat:.2f}`, valor *p* = `{p_val:.2e}`) confirma que esta brecha es real y no "
    f"responde a simple casualidad muestral."
)

# 4. Hallazgos / Narrativa para audiencia no técnica
st.header("4. Hallazgos para toma de decisiones")

st.markdown(
    """
**¿Qué analicé?**  
Analicé los registros anuales de salud y desarrollo de 193 países entre 2000 y 2015 publicados por la Organización Mundial de la Salud, con el fin de identificar qué factores acompañan una mayor esperanza de vida al nacer y qué diferencias existen entre países desarrollados y en desarrollo.

**¿Qué encontré?**  
Los países desarrollados superan en promedio por cerca de 12 años en esperanza de vida a los países en desarrollo, una brecha que se mantiene a lo largo del periodo analizado pese a las mejoras graduales en el tiempo. Asimismo, los países con mayor escolaridad promedio y mejores condiciones socioeconómicas suelen presentar mayor esperanza de vida, mientras que la mortalidad adulta elevada y el impacto del VIH/SIDA se asocian con menores años de vida.

**¿Qué significa?**  
Que dos indicadores avancen juntos no significa que uno por sí solo cause el otro de manera aislada: en la práctica, la educación, los ingresos y el acceso a servicios de salud se refuerzan mutuamente. Donde persisten carencias estructurales en salud y educación, la longevidad de la población sigue rezagada.

**¿Qué se recomendaría?**  
Para orientar políticas y programas de bienestar, conviene priorizar acciones integrales en países en desarrollo que combinen prevención en salud (inmunización, control de enfermedades y reducción de mortalidad adulta) con políticas que amplíen la permanencia escolar y el desarrollo económico.
    """
)

n1, n2 = st.columns(2)
with n1:
    fig_n1, ax_n1 = plt.subplots(figsize=(6.2, 3.8))
    resumen_n1 = (
        df_filt.groupby("Estatus_ES", as_index=False)["Life expectancy"]
        .mean()
        .sort_values("Life expectancy", ascending=False)
    )
    sns.barplot(
        data=resumen_n1,
        x="Estatus_ES",
        y="Life expectancy",
        hue="Estatus_ES",
        palette={"Países desarrollados": "#1B4F72", "Países en desarrollo": "#D35400"},
        legend=False,
        ax=ax_n1,
    )
    ax_n1.set_title("Promedio de años de vida según nivel de desarrollo")
    ax_n1.set_xlabel("Grupo de países")
    ax_n1.set_ylabel("Años promedio")
    ax_n1.set_ylim(0, 95)
    st.pyplot(fig_n1)
    plt.close(fig_n1)

with n2:
    fig_n2, ax_n2 = plt.subplots(figsize=(6.2, 3.8))
    sns.regplot(
        data=df_filt,
        x="Schooling",
        y="Life expectancy",
        scatter_kws={"alpha": 0.35, "color": "#2E86C1", "s": 22},
        line_kws={"color": "#C0392B", "linewidth": 2},
        ax=ax_n2,
    )
    ax_n2.set_title("Años de estudio y esperanza de vida observada")
    ax_n2.set_xlabel("Años promedio de educación")
    ax_n2.set_ylabel("Años de vida al nacer")
    st.pyplot(fig_n2)
    plt.close(fig_n2)
