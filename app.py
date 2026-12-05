# =============================================================================
# Dashboard: ¿Por qué en unos países se vive más que en otros?
# Esperanza de vida en el mundo, 2000–2015 — Dataset Life Expectancy (WHO)
#
# Tarea 4 — Programación para el análisis de datos (203008069) — UNAD
# Autor: David Eduardo Mercado Torregroza — Grupo 203008069_4
#
# Este dashboard NO es un análisis nuevo: presenta de forma interactiva el EDA
# de la Tarea 3 (mismos datos, misma prueba estadística, mismos gráficos).
# =============================================================================

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from scipy import stats

st.set_page_config(
    page_title="Esperanza de vida en el mundo",
    page_icon="🌎",
    layout="wide",
)

# Paleta y nombres en español usados en todo el dashboard (los mismos colores de la Tarea 3)
COLORES = {"Desarrollado": "#1f77b4", "En desarrollo": "#d62728"}
ORDEN_GRUPOS = ["Desarrollado", "En desarrollo"]
sns.set_theme(style="whitegrid")

# Nombres en lenguaje común para las variables que se muestran al usuario
NOMBRES = {
    "Schooling": "Años promedio de estudio",
    "Income composition of resources": "Índice de ingresos y bienestar (0 a 1)",
    "Adult Mortality": "Mortalidad adulta (de cada 1.000 adultos de 15 a 60 años)",
    "HIV/AIDS": "Muertes por VIH/SIDA (por cada 1.000 nacidos vivos, 0–4 años)",
    "GDP": "PIB per cápita (USD)",
}


# -----------------------------------------------------------------------------
# 1. Carga y preparación de datos (en caché para que los filtros respondan rápido)
# -----------------------------------------------------------------------------
@st.cache_data
def cargar_datos(ruta: str = "life_expectancy.csv") -> pd.DataFrame:
    df = pd.read_csv(ruta)
    df.columns = df.columns.str.strip()  # el archivo original trae espacios en los nombres
    df = df.dropna(subset=["Life expectancy"])  # 10 registros sin la variable principal

    # Nombre del grupo en español
    df["Grupo"] = df["Status"].map({"Developed": "Desarrollado", "Developing": "En desarrollo"})

    # Igual que en la Tarea 3: Schooling = 0 e Income composition = 0 son errores de registro
    df["Schooling"] = df["Schooling"].replace(0, np.nan)
    df["Income composition of resources"] = df["Income composition of resources"].replace(0, np.nan)

    # Niveles de escolaridad con los mismos cortes de la Tarea 3 (terciles: 11 y 13,5 años)
    df["Nivel de estudio"] = pd.cut(
        df["Schooling"],
        bins=[0, 11.0, 13.5, np.inf],
        labels=["Bajo (≤ 11 años)", "Medio (11–13,5 años)", "Alto (> 13,5 años)"],
    )
    return df


try:
    df = cargar_datos()
except FileNotFoundError:
    st.error("No se encontró el archivo `life_expectancy.csv`. Debe estar en la misma carpeta que `app.py`.")
    st.stop()

# Límites de los filtros (se calculan una sola vez)
ANIO_MIN, ANIO_MAX = int(df["Year"].min()), int(df["Year"].max())
VIDA_MIN = float(np.floor(df["Life expectancy"].min()))
VIDA_MAX = float(np.ceil(df["Life expectancy"].max()))


def restablecer_filtros():
    """Devuelve todos los filtros a su valor inicial (sugerencia aceptada de la revisión T4-B)."""
    st.session_state["f_grupos"] = ORDEN_GRUPOS
    st.session_state["f_anios"] = (ANIO_MIN, ANIO_MAX)
    st.session_state["f_vida"] = (VIDA_MIN, VIDA_MAX)


# Valores iniciales de los filtros (una sola fuente: st.session_state)
if "f_grupos" not in st.session_state:
    restablecer_filtros()


# -----------------------------------------------------------------------------
# 2. Sidebar: filtros interactivos
# -----------------------------------------------------------------------------
with st.sidebar:
    st.header("🔎 Filtros")
    st.caption("Todos los números y gráficos se actualizan con estos filtros.")

    grupos = st.multiselect(
        "Tipo de país",
        options=ORDEN_GRUPOS,
        help="Clasificación de la OMS: país desarrollado o en desarrollo.",
        key="f_grupos",
    )

    rango_anios = st.slider(
        "Periodo (años)",
        min_value=ANIO_MIN,
        max_value=ANIO_MAX,
        key="f_anios",
    )

    rango_vida = st.slider(
        "Esperanza de vida (años)",
        min_value=VIDA_MIN,
        max_value=VIDA_MAX,
        step=1.0,
        help="Útil para concentrarse, por ejemplo, en los países con esperanza de vida más baja.",
        key="f_vida",
    )

    st.button("↺ Restablecer filtros", on_click=restablecer_filtros, width="stretch")

    st.divider()
    st.markdown(
        "**Fuente:** Organización Mundial de la Salud (OMS) y Naciones Unidas, "
        "publicado en [Kaggle](https://www.kaggle.com/datasets/kumarajarshi/life-expectancy-who)."
    )
    st.caption("David Eduardo Mercado Torregroza · UNAD · 2026")

# Aplicación de los filtros
df_f = df[
    df["Grupo"].isin(grupos)
    & df["Year"].between(*rango_anios)
    & df["Life expectancy"].between(*rango_vida)
]

# -----------------------------------------------------------------------------
# 3. Encabezado
# -----------------------------------------------------------------------------
st.title("🌎 ¿Por qué en unos países se vive más que en otros?")
st.markdown(
    "#### Esperanza de vida en 193 países entre 2000 y 2015 · Dataset *Life Expectancy (WHO)*"
)
st.markdown(
    "Este tablero resume un análisis de datos de la Organización Mundial de la Salud. "
    "Compara cuántos años se espera que viva una persona al nacer en los **países desarrollados** "
    "y en los **países en desarrollo**, y muestra qué condiciones de salud, educación y economía "
    "acompañan a los países donde se vive más. Use los filtros de la izquierda para explorar."
)

if df_f.empty or not grupos:
    st.warning("No hay datos con los filtros elegidos. Seleccione al menos un tipo de país o amplíe los rangos.")
    st.stop()

# -----------------------------------------------------------------------------
# 4. Secciones en pestañas
# -----------------------------------------------------------------------------
tab_exp, tab_vis, tab_est, tab_hall = st.tabs(
    ["📋 Exploración de datos", "📊 Visualizaciones", "🧪 Validación estadística", "💡 Hallazgos"]
)

# ============================ EXPLORACIÓN DE DATOS ============================
with tab_exp:
    st.subheader("Exploración de datos")

    esperanza = df_f["Life expectancy"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Esperanza de vida promedio", f"{esperanza.mean():.1f} años")
    c2.metric(
        "Desviación estándar",
        f"{esperanza.std():.1f} años",
        help="Qué tanto se alejan, en promedio, los países del valor promedio. "
        "Un número alto indica países muy distintos entre sí.",
    )
    c3.metric("Registros (país-año)", f"{len(df_f):,}".replace(",", "."))
    c4.metric("Países", df_f["Country"].nunique())

    # Comparación por grupo según los filtros activos
    st.markdown("**Promedios por tipo de país (con los filtros activos)**")
    resumen = (
        df_f.groupby("Grupo")
        .agg(
            Países=("Country", "nunique"),
            Registros=("Country", "size"),
            **{
                "Esperanza de vida (años)": ("Life expectancy", "mean"),
                "Desv. estándar (años)": ("Life expectancy", "std"),
                "Años de estudio": ("Schooling", "mean"),
                "Mortalidad adulta (por 1.000)": ("Adult Mortality", "mean"),
                "PIB per cápita (USD)": ("GDP", "mean"),
            },
        )
        .round(1)
    )
    st.dataframe(resumen, width="stretch")

    # Tabla filtrable
    st.markdown("**Datos filtrados**")
    columnas_tabla = {
        "Country": "País",
        "Year": "Año",
        "Grupo": "Tipo de país",
        "Life expectancy": "Esperanza de vida (años)",
        "Schooling": "Años de estudio",
        "Income composition of resources": "Índice de ingresos y bienestar (0 a 1)",
        "Adult Mortality": "Mortalidad adulta (por 1.000)",
        "HIV/AIDS": "VIH/SIDA",
        "GDP": "PIB per cápita (USD)",
    }
    buscar = st.text_input(
        "Buscar país (nombre en inglés, como aparece en los datos de la OMS; por ejemplo: Colombia, Brazil, Germany)",
        "",
    )
    tabla = df_f[list(columnas_tabla)].rename(columns=columnas_tabla)
    if buscar:
        tabla = tabla[tabla["País"].str.contains(buscar, case=False, na=False)]
    st.dataframe(
        tabla.sort_values(["País", "Año"]),
        width="stretch",
        hide_index=True,
        height=350,
    )
    st.download_button(
        "⬇️ Descargar datos filtrados (CSV)",
        tabla.to_csv(index=False).encode("utf-8"),
        file_name="esperanza_vida_filtrado.csv",
        mime="text/csv",
    )

# ============================== VISUALIZACIONES ===============================
with tab_vis:
    st.subheader("Visualizaciones")
    st.caption("Gráficos de la Parte 3 de la Tarea 3, ahora conectados a los filtros.")

    paleta = {g: COLORES[g] for g in grupos}

    col_a, col_b = st.columns(2)

    # --- Gráfico 1: boxplot (Tarea 3, sección 3.2) ---
    with col_a:
        fig, ax = plt.subplots(figsize=(7, 5))
        sns.boxplot(
            data=df_f, x="Grupo", y="Life expectancy", hue="Grupo", order=grupos,
            palette=paleta, legend=False, width=0.5, showmeans=True,
            meanprops={"marker": "D", "markerfacecolor": "white", "markeredgecolor": "black"}, ax=ax,
        )
        ax.set_title("¿Cuántos años se vive en cada tipo de país?", fontsize=13)
        ax.set_xlabel("Tipo de país")
        ax.set_ylabel("Esperanza de vida (años)")
        st.pyplot(fig)
        plt.close(fig)
        st.caption(
            "Cada caja agrupa a la mitad central de los registros; la línea es la mediana y el rombo, "
            "el promedio. Los puntos sueltos son casos excepcionales, como Haití en 2010 o Sierra Leona "
            "a comienzos de los 2000."
        )

    # --- Gráfico 2: tendencia temporal (Tarea 3, secciones 1.6 y 3.7) ---
    with col_b:
        tendencia = df_f.groupby(["Year", "Grupo"])["Life expectancy"].mean().reset_index()
        fig, ax = plt.subplots(figsize=(7, 5))
        sns.lineplot(data=tendencia, x="Year", y="Life expectancy", hue="Grupo",
                     hue_order=grupos, palette=paleta, marker="o", ax=ax)
        ax.set_title("Evolución de la esperanza de vida promedio", fontsize=13)
        ax.set_xlabel("Año")
        ax.set_ylabel("Esperanza de vida promedio (años)")
        ax.legend(title="Tipo de país")
        st.pyplot(fig)
        plt.close(fig)
        st.caption("Ambos grupos viven cada vez más, y los países en desarrollo avanzan un poco más rápido.")

    # --- Gráfico 3: dispersión (Tarea 3, sección 3.4) con selector de variable ---
    st.markdown("---")
    var_x = st.selectbox(
        "Compare la esperanza de vida con:",
        options=["Schooling", "Income composition of resources", "Adult Mortality"],
        format_func=lambda v: NOMBRES[v],
    )
    datos_sc = df_f[[var_x, "Life expectancy", "Grupo"]].dropna()
    fig, ax = plt.subplots(figsize=(12, 5))
    sns.scatterplot(data=datos_sc, x=var_x, y="Life expectancy", hue="Grupo",
                    hue_order=grupos, palette=paleta, alpha=0.45, s=22, ax=ax)
    if len(datos_sc) > 2:
        sns.regplot(data=datos_sc, x=var_x, y="Life expectancy", scatter=False,
                    color="black", line_kws={"linewidth": 1.5}, ax=ax)
    ax.set_title(f"Esperanza de vida según: {NOMBRES[var_x].lower()}", fontsize=13)
    ax.set_xlabel(NOMBRES[var_x])
    ax.set_ylabel("Esperanza de vida (años)")
    ax.legend(title="Tipo de país")
    st.pyplot(fig)
    plt.close(fig)
    if len(datos_sc) > 2:
        r = datos_sc[[var_x, "Life expectancy"]].corr().iloc[0, 1]
        direccion = "suben juntas" if r > 0 else "se mueven en sentido contrario"
        fuerza = "fuerte" if abs(r) >= 0.7 else "moderada" if abs(r) >= 0.4 else "débil"
        st.caption(
            f"Con los filtros actuales, las dos variables **{direccion}** y la relación es **{fuerza}** "
            f"(r = {r:.2f}; este número va de −1 a 1, y cuanto más cerca de 1 o de −1, más fuerte es la relación). "
            "Que dos cosas vayan juntas no significa que una cause la otra."
        )

    # --- Gráficos 4 y 5: violín por nivel de estudio (3.5) y gráfico combinado PIB–VIH (3.8) ---
    st.markdown("---")
    col_c, col_d = st.columns(2)

    with col_c:
        datos_v = df_f.dropna(subset=["Nivel de estudio"])
        fig, ax = plt.subplots(figsize=(7, 5))
        sns.violinplot(data=datos_v, x="Nivel de estudio", y="Life expectancy", hue="Nivel de estudio",
                       palette="Blues", inner="quartile", cut=0, legend=False, ax=ax)
        ax.set_title("Esperanza de vida según el nivel de estudio del país", fontsize=13)
        ax.set_xlabel("Años promedio de estudio de la población")
        ax.set_ylabel("Esperanza de vida (años)")
        ax.tick_params(axis="x", labelsize=9)
        st.pyplot(fig)
        plt.close(fig)
        st.caption("A más años de estudio, la esperanza de vida es más alta y más parecida entre países.")

    with col_d:
        promedio_pais = (
            df_f.groupby(["Country", "Grupo"])[["GDP", "Life expectancy", "HIV/AIDS"]]
            .mean().reset_index().dropna()
        )
        promedio_pais = promedio_pais[promedio_pais["GDP"] > 0]
        fig, ax = plt.subplots(figsize=(7, 5))
        if not promedio_pais.empty:
            sns.scatterplot(data=promedio_pais, x="GDP", y="Life expectancy", hue="Grupo",
                            hue_order=grupos, size="HIV/AIDS", sizes=(15, 500), palette=paleta,
                            alpha=0.65, edgecolor="black", linewidth=0.4, ax=ax)
            ax.set_xscale("log")
            for _, fila in promedio_pais.nlargest(4, "HIV/AIDS").iterrows():
                ax.annotate(fila["Country"], (fila["GDP"], fila["Life expectancy"]),
                            xytext=(6, -4), textcoords="offset points", fontsize=8)
            ax.legend(fontsize=7, title_fontsize=8, loc="upper left", bbox_to_anchor=(1.01, 1), frameon=False)
        ax.set_title("Riqueza, VIH y años de vida (un punto por país)", fontsize=13)
        ax.set_xlabel("PIB per cápita (USD, escala logarítmica)")
        ax.set_ylabel("Esperanza de vida promedio (años)")
        st.pyplot(fig)
        plt.close(fig)
        st.caption(
            "Los países más ricos suelen vivir más, pero los círculos grandes (mucho VIH) quedan "
            "muy por debajo de lo esperado para su nivel de ingreso."
        )

# =========================== VALIDACIÓN ESTADÍSTICA ===========================
with tab_est:
    st.subheader("Validación estadística")
    st.markdown(
        "**Pregunta:** ¿la diferencia de esperanza de vida entre países desarrollados y en desarrollo "
        "es real, o podría ser solo casualidad?"
    )

    st.markdown("##### Resultado de la Tarea 3 (todos los datos, 2000–2015)")
    e1, e2, e3, e4 = st.columns(4)
    e1.metric("Países desarrollados (32)", "79,2 años")
    e2.metric("Países en desarrollo (151)", "67,1 años")
    e3.metric("Diferencia", "12,1 años")
    e4.metric("¿Es casualidad?", "No", help="p-valor ≈ 2,3 × 10⁻²⁶, muy por debajo del umbral de 0,05.")

    st.success(
        "**En palabras sencillas:** en los países desarrollados una persona vive, en promedio, unos "
        "**12 años más** que en los países en desarrollo. La diferencia es tan grande y tan constante "
        "que la probabilidad de que se deba al azar es prácticamente nula: si los dos grupos vivieran "
        "lo mismo, sería casi imposible observar una brecha así. Además, al repetir la comparación "
        "año por año, la brecha aparece en **los 16 años** del periodo (entre 11 y 13 años de diferencia)."
    )

    st.info(
        "**Lo que la prueba NO dice:** confirma que la brecha existe, pero no explica **por qué**. "
        "Las causas probables (educación, ingresos, sistema de salud, epidemias) se exploran en los "
        "gráficos, pero ninguna se puede demostrar solo con estos datos."
    )

    with st.expander("Detalle técnico (para el lector especializado)"):
        st.markdown(
            "- **Prueba:** t de Welch para muestras independientes (`scipy.stats.ttest_ind`, `equal_var=False`).\n"
            "- **Unidad de análisis:** promedio 2000–2015 de cada país (los 16 registros de un mismo país no son independientes).\n"
            "- **Hipótesis:** H0: μ₁ = μ₂ · H1: μ₁ ≠ μ₂ · α = 0,05.\n"
            "- **Levene:** estadístico = 24,58, p = 1,6 × 10⁻⁶ → varianzas distintas, por eso se usa Welch.\n"
            "- **Resultado:** t = 13,36, p ≈ 2,3 × 10⁻²⁶ → se rechaza H0.\n"
            "- **Limitación:** la clasificación `Status` tiene errores (Canadá, Francia o Finlandia aparecen como *Developing*), "
            "por lo que la brecha real probablemente es aún mayor."
        )

    # Recalcular la prueba con el periodo elegido en el filtro
    st.markdown(f"##### ¿Se mantiene en el periodo elegido ({rango_anios[0]}–{rango_anios[1]})?")
    base = df[df["Year"].between(*rango_anios)]
    prom = base.groupby(["Country", "Grupo"])["Life expectancy"].mean().reset_index()
    a = prom.loc[prom["Grupo"] == "Desarrollado", "Life expectancy"]
    b = prom.loc[prom["Grupo"] == "En desarrollo", "Life expectancy"]
    if len(a) > 1 and len(b) > 1:
        t_stat, p_val = stats.ttest_ind(a, b, equal_var=False)
        conclusion = (
            "la diferencia **sigue siendo real** (no se explica por el azar)"
            if p_val < 0.05
            else "**no hay evidencia suficiente** de una diferencia en este periodo"
        )
        st.write(
            f"Con los años {rango_anios[0]}–{rango_anios[1]}, los países desarrollados viven en promedio "
            f"**{a.mean():.1f} años** y los países en desarrollo **{b.mean():.1f} años** "
            f"(diferencia de **{a.mean() - b.mean():.1f} años**): {conclusion}. "
            f"*(t = {t_stat:.2f}; p = {p_val:.1e})*"
        )
        st.caption("Esta comparación usa siempre los dos tipos de país, aunque el filtro de grupo esté activo.")

# ================================== HALLAZGOS =================================
with tab_hall:
    st.subheader("Hallazgos: qué nos dicen los datos")

    st.markdown("### 1. ¿Qué analicé?")
    st.markdown(
        "Revisé los datos de la Organización Mundial de la Salud sobre **193 países entre 2000 y 2015**: "
        "cuántos años se espera que viva una persona al nacer, junto con información de salud "
        "(mortalidad, vacunas, VIH), educación (años de estudio) y economía (ingresos y PIB). "
        "En total son casi 3.000 registros, uno por país y por año."
    )

    st.markdown("### 2. ¿Qué encontré?")
    st.markdown(
        "- **Hay una brecha grande entre países.** En los países desarrollados se vive, en promedio, "
        "**unos 12 años más** que en los países en desarrollo (79 frente a 67 años).\n"
        "- **La brecha se está cerrando, pero despacio.** Entre 2000 y 2015 todos ganaron años de vida, "
        "y los países en desarrollo un poco más (+5 años frente a +4). Aun así, en 2015 los países en "
        "desarrollo todavía no llegaban al nivel que los desarrollados ya tenían en el año 2000.\n"
        "- **Donde la gente estudia más, también vive más.** Los países con más años de estudio y "
        "mejores ingresos tienden a tener una esperanza de vida más alta y menos muertes de adultos: "
        "en los países con más años de estudio, la esperanza de vida típica es de 77 años, frente a 61 "
        "en los países con menos estudio.\n"
        "- **El VIH rompe la regla.** Países como Suazilandia, Lesoto o Zimbabue viven muchos menos "
        "años de lo que correspondería a su nivel de ingresos."
    )

    g1, g2 = st.columns(2)
    with g1:
        tendencia_h = df.groupby(["Year", "Grupo"])["Life expectancy"].mean().unstack()
        fig, ax = plt.subplots(figsize=(7, 4.5))
        for grupo in ORDEN_GRUPOS:
            ax.plot(tendencia_h.index, tendencia_h[grupo], marker="o", color=COLORES[grupo], label=grupo)
        ax.fill_between(tendencia_h.index, tendencia_h["En desarrollo"], tendencia_h["Desarrollado"],
                        color="gray", alpha=0.12, label="Brecha")
        ax.set_title("La brecha de años de vida se reduce poco a poco", fontsize=13)
        ax.set_xlabel("Año")
        ax.set_ylabel("Años de vida esperados al nacer")
        ax.legend(title="Tipo de país")
        st.pyplot(fig)
        plt.close(fig)

    with g2:
        medianas = df.dropna(subset=["Nivel de estudio"]).groupby("Nivel de estudio", observed=True)[
            "Life expectancy"].median()
        fig, ax = plt.subplots(figsize=(7, 4.5))
        barras = ax.bar(["Pocos años\nde estudio", "Años de estudio\nintermedios", "Muchos años\nde estudio"],
                        medianas.values, color=sns.color_palette("Blues", 3), edgecolor="black")
        ax.bar_label(barras, labels=[f"{v:.0f} años" for v in medianas.values], padding=3)
        ax.set_ylim(0, 90)
        ax.set_title("Donde se estudia más, se vive más", fontsize=13)
        ax.set_ylabel("Años de vida esperados (valor típico)")
        st.pyplot(fig)
        plt.close(fig)

    st.markdown("### 3. ¿Qué significa?")
    st.markdown(
        "Dónde se nace sigue pesando mucho en cuántos años se vive. La educación, los ingresos y la "
        "salud aparecen siempre juntos: los países que avanzan en uno suelen avanzar en los otros. "
        "**Estos datos muestran que estas condiciones van de la mano, pero no prueban que una sola de "
        "ellas cause, por sí misma, que la gente viva más.** Por ejemplo, más estudio no alarga la vida "
        "directamente; probablemente refleja un país con mejores servicios, más ingresos y mejor "
        "atención médica. El caso del VIH muestra, además, que el dinero no basta: una epidemia puede "
        "borrar décadas de progreso aunque la economía crezca."
    )

    st.markdown("### 4. ¿Qué se recomendaría?")
    st.markdown(
        "1. **No mirar un solo indicador.** Para mejorar la esperanza de vida conviene combinar "
        "inversión en educación, salud y reducción de la pobreza, porque en los datos siempre aparecen juntas.\n"
        "2. **Priorizar las enfermedades que más vidas cuestan.** Países muy golpeados por el VIH, como "
        "Zimbabue y Zambia, fueron los que más años de vida recuperaron entre 2000 y 2015 (entre 18 y 21 "
        "años): muestra cuánto hay en juego al enfrentar estas epidemias.\n"
        "3. **Reducir las muertes de adultos jóvenes** (15 a 60 años), una de las diferencias más "
        "marcadas entre los dos grupos de países.\n"
        "4. **Mejorar la calidad de los datos** antes de tomar decisiones: la base tiene errores, como "
        "países ricos clasificados como “en desarrollo” y valores imposibles en algunas columnas."
    )

    with st.expander("Acerca del análisis y sus limitaciones"):
        st.markdown(
            "- Este tablero presenta el análisis exploratorio (EDA) de la Tarea 3 del curso "
            "*Programación para el análisis de datos* (UNAD).\n"
            "- Los datos tienen valores faltantes (14 de 22 columnas) y algunos errores de registro; "
            "los ceros imposibles en años de estudio e índice de ingresos se tratan como datos faltantes.\n"
            "- Los resultados describen asociaciones, no relaciones de causa y efecto.\n"
            "- Fuente: Rajarshi, K. (2018). *Life expectancy (WHO)* [Conjunto de datos]. Kaggle."
        )
