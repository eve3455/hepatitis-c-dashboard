
import streamlit as st
import pandas as pd
import plotly.express as px

# =====================================================
# CONFIGURACIÓN
# =====================================================

st.set_page_config(
    page_title="Análisis Hepatitis C",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# ESTILOS
# =====================================================

st.markdown("""
<style>

.titulo{
    color:#0B5394;
    font-size:38px;
    font-weight:bold;
}

.subtitulo{
    color:gray;
    font-size:18px;
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# ENCABEZADO
# =====================================================

st.markdown("""
<div class="titulo">
🩺 Análisis de Datos de Hepatitis C
</div>

<div class="subtitulo">
Instituto Universitario TEC Azuay - Tecnología Superior en Big Data
</div>
""", unsafe_allow_html=True)

st.divider()

# =====================================================
# SIDEBAR
# =====================================================

st.sidebar.title("Menú")

opcion = st.sidebar.radio(
    "Seleccione una opción",
    [
        "Inicio",
        "Tabla de Datos",
        "Limpieza de Datos",
        "Estadísticas",
        "Gráficos",
        "YData Profiling"
    ]
)

# =====================================================
# CARGA DE DATOS
# =====================================================

@st.cache_data
def cargar_datos():

    try:

        df = pd.read_csv(
            "HepatitisCdata.csv"
        )

        df.columns = df.columns.str.strip()

        return df

    except Exception as e:

        st.error(f"Error al cargar archivo: {e}")

        return None

# =====================================================
# CARGAR DATASET
# =====================================================

df = cargar_datos()

if df is None:

    st.stop()

if df.empty:

    st.warning("El dataset está vacío.")
    st.stop()

# =====================================================
# INICIO
# =====================================================

if opcion == "Inicio":

    st.header("📌 Resumen General")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "📋 Registros",
        f"{len(df):,}"
    )

    col2.metric(
        "📌 Variables",
        len(df.columns)
    )

    col3.metric(
        "⚠️ Valores Nulos",
        int(df.isnull().sum().sum())
    )

    col4.metric(
        "🔁 Duplicados",
        int(df.duplicated().sum())
    )

    st.divider()

    st.subheader("Vista previa del Dataset")

    st.dataframe(
        df.head(),
        use_container_width=True
    )

# =====================================================
# TABLA DE DATOS
# =====================================================

elif opcion == "Tabla de Datos":

    st.header("📋 Tabla Completa")

    st.dataframe(
        df,
        use_container_width=True,
        height=600
    )
elif opcion == "Limpieza de Datos":

    st.header("🧹 Limpieza de Datos")

    # Información general
    st.subheader("📋 Información del Dataset")

    col1, col2 = st.columns(2)

    with col1:
        st.write("Filas y Columnas")
        st.write(df.shape)

    with col2:
        st.write("Tipos de Datos")
        st.dataframe(
            pd.DataFrame(df.dtypes, columns=["Tipo"])
        )

    # Valores nulos
    st.subheader("⚠️ Valores Faltantes")

    nulos = pd.DataFrame(
        df.isnull().sum(),
        columns=["Cantidad"]
    )

    st.dataframe(
        nulos,
        use_container_width=True
    )

    # Filas con nulos
    st.subheader("🔍 Registros con Valores Faltantes")

    filas_nulas = df[df.isnull().any(axis=1)]

    st.dataframe(
        filas_nulas,
        use_container_width=True
    )

    # Duplicados
    st.subheader("🔄 Registros Duplicados")

    duplicados = df.duplicated().sum()

    st.metric(
        "Duplicados",
        duplicados
    )

    # Estadísticas
    st.subheader("📈 Estadísticas Descriptivas")

    st.dataframe(
        df.describe(),
        use_container_width=True
    )

    # Variables numéricas
    st.subheader("🔢 Variables Numéricas")

    variables_numericas = df.select_dtypes(
        include=["int64","float64"]
    ).columns

    st.write(list(variables_numericas))

    # Control de edad
    if "Age" in df.columns:

        st.subheader("👤 Validación de Edad")

        st.write(
            "Edad mínima:",
            df["Age"].min()
        )

        st.write(
            "Edad máxima:",
            df["Age"].max()
        )

        edades_invalidas = df[
            (df["Age"] < 0)
            | (df["Age"] > 101)
        ]

        st.write(
            "Registros fuera del rango:",
            len(edades_invalidas)
        )

    # Outliers
    st.subheader("📊 Detección de Valores Atípicos")

    columna = st.selectbox(
        "Seleccione una variable numérica",
        variables_numericas
    )

    Q1 = df[columna].quantile(0.25)
    Q3 = df[columna].quantile(0.75)

    IQR = Q3 - Q1

    outliers = df[
        (df[columna] < (Q1 - 1.5 * IQR))
        |
        (df[columna] > (Q3 + 1.5 * IQR))
    ]

    st.write(
        f"Cantidad de outliers encontrados: {len(outliers)}"
    )

    st.dataframe(
        outliers,
        use_container_width=True
    )

    # Imputación
    st.subheader("🛠 Tratamiento de Valores Faltantes")

    df_limpio = df.copy()

    for col in variables_numericas:

        df_limpio[col] = df_limpio[col].fillna(
            df_limpio[col].mean()
        )

    variables_categoricas = df_limpio.select_dtypes(
        include=["object"]
    ).columns

    for col in variables_categoricas:

        df_limpio[col] = df_limpio[col].fillna(
            df_limpio[col].mode()[0]
        )

    st.success(
        "Valores faltantes reemplazados correctamente."
    )

    st.subheader("📋 Dataset Limpio")

    st.dataframe(
        df_limpio.head(10),
        use_container_width=True
    )
elif opcion == "Estadísticas":

    st.header("📈 Estadísticas Descriptivas")

    st.subheader("Dimensiones")

    st.success(
        f"Registros: {df.shape[0]:,} | Variables: {df.shape[1]}"
    )

    st.subheader("Tipos de Datos")

    tipos = pd.DataFrame(
        df.dtypes,
        columns=["Tipo de Dato"]
    )

    st.dataframe(
        tipos,
        use_container_width=True
    )

    st.subheader("Valores Nulos")

    nulos = pd.DataFrame(
        df.isnull().sum(),
        columns=["Cantidad"]
    )

    nulos["Porcentaje (%)"] = (
        nulos["Cantidad"] / len(df)
    ) * 100

    st.dataframe(
        nulos,
        use_container_width=True
    )

    st.subheader("Estadísticas Numéricas")

    st.dataframe(
        df.describe(),
        use_container_width=True
    )

    st.subheader("Primeros Registros")

    st.dataframe(
        df.head(),
        use_container_width=True
    )

    st.subheader("Últimos Registros")

    st.dataframe(
        df.tail(),
        use_container_width=True
    )

# =====================================================
# GRÁFICOS
# =====================================================

elif opcion == "Gráficos":

    st.header("📊 Dashboard Hepatitis C")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Registros", f"{df.shape[0]:,}")
    c2.metric("Variables", df.shape[1])
    c3.metric("Nulos", int(df.isnull().sum().sum()))
    c4.metric("Duplicados", int(df.duplicated().sum()))

    st.divider()

    # ==========================================
    # CATEGORÍAS
    # ==========================================

    if "Category" in df.columns:

        st.subheader("🩺 Distribución por Categoría")

        categoria = df["Category"].value_counts()

        fig1 = px.bar(
            x=categoria.index,
            y=categoria.values,
            text=categoria.values,
            title="Distribución de Categorías"
        )

        st.plotly_chart(
            fig1,
            use_container_width=True
        )

    # ==========================================
    # SEXO
    # ==========================================

    if "Sex" in df.columns:

        st.subheader("👨‍⚕️ Distribución por Sexo")

        sexo = df["Sex"].value_counts()

        fig2 = px.pie(
            names=sexo.index,
            values=sexo.values,
            hole=0.5,
            title="Distribución por Sexo"
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

    # ==========================================
    # EDAD
    # ==========================================

    if "Age" in df.columns:

        st.subheader("📈 Distribución de Edad")

        fig3 = px.histogram(
            df,
            x="Age",
            nbins=20,
            title="Distribución de Edad"
        )

        st.plotly_chart(
            fig3,
            use_container_width=True
        )

    # ==========================================
    # ALT VS AST
    # ==========================================

    if "ALT" in df.columns and "AST" in df.columns:

        st.subheader("🔬 Relación ALT vs AST")

        fig4 = px.scatter(
            df,
            x="ALT",
            y="AST",
            color="Category",
            title="ALT vs AST"
        )

        st.plotly_chart(
            fig4,
            use_container_width=True
        )

    # ==========================================
    # ALB POR CATEGORÍA
    # ==========================================

    if "ALB" in df.columns:

        st.subheader("🧪 Promedio ALB por Categoría")

        alb = (
            df.groupby("Category")["ALB"]
            .mean()
            .reset_index()
        )

        fig5 = px.bar(
            alb,
            x="Category",
            y="ALB",
            text_auto=".2f",
            title="Promedio ALB por Categoría"
        )

        st.plotly_chart(
            fig5,
            use_container_width=True
        )

    # ==========================================
    # MATRIZ DE CORRELACIÓN
    # ==========================================

    st.subheader("🔥 Correlación de Variables")

    columnas_num = df.select_dtypes(
        include="number"
    )

    corr = columnas_num.corr()

    fig6 = px.imshow(
        corr,
        text_auto=True,
        aspect="auto",
        title="Mapa de Correlación"
    )

    st.plotly_chart(
        fig6,
        use_container_width=True
    )

# =====================================================
# YDATA PROFILING
# =====================================================

#elif opcion == "YData Profiling":

    st.header("📑 Perfilamiento Automático")

    if st.button("Generar Reporte"):

        profile = ProfileReport(
            df,
            title="Reporte Hepatitis C",
            explorative=True
        )

        st_profile_report(profile)

    if st.button("Descargar HTML"):

        profile = ProfileReport(
            df,
            title="Reporte Hepatitis C",
            explorative=True
        )

        html = profile.to_html()

        st.download_button(
            "Guardar Reporte",
            html,
            file_name="reporte_hepatitisC.html",
            mime="text/html"
        )

# =====================================================
# FOOTER
# =====================================================

st.divider()

st.markdown("""
### Instituto Universitario TEC Azuay

**Carrera:** Tecnología Superior en Big Data

**Proyecto:** Análisis de Datos Hepatitis C

**Tecnologías:**  
Python · Streamlit · Pandas · Plotly · YData Profiling
""")
#Limpieza de los datos 
