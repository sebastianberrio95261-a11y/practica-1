import os
import unicodedata
import pandas as pd
import plotly.express as px
import streamlit as st

# ==========================================
# 1. CONFIGURACIÓN DE PÁGINA Y PALETA
# ==========================================
st.set_page_config(
    page_title="Dashboard de Matrículas - Unicolmayor",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

PALETTE = ["#086288", "#4D8DBA", "#97D7FF", "#FFEFC4"]
DATA_PATH = os.path.join(
    "database",
    "Valor_de_Matricula_-_Programas_Universidad_Colegio_Mayor_de_Cundinamarca_20261126.csv",
)

# ==========================================
# 2. ESTILOS CSS PERSONALIZADOS (PALETA EXACTA)
# ==========================================
st.markdown(
    """
    <style>
        /* Fondo general y tipografía */
        .stApp {
            background-color: #F4F8FB;
            color: #086288;
        }

        /* Panel izquierdo (Sidebar) */
        [data-testid="stSidebar"] {
            background-color: #086288;
        }
        [data-testid="stSidebar"] * {
            color: #FFFFFF !important;
        }
        [data-testid="stSidebar"] h1, 
        [data-testid="stSidebar"] h2, 
        [data-testid="stSidebar"] h3 {
            color: #FFEFC4 !important;
        }
        /* Inputs dentro del sidebar */
        [data-testid="stSidebar"] div[data-baseweb="select"] > div {
            background-color: #FFFFFF !important;
            border: 2px solid #97D7FF !important;
            border-radius: 6px;
        }
        [data-testid="stSidebar"] div[data-baseweb="select"] span,
        [data-testid="stSidebar"] div[data-baseweb="select"] div {
            color: #086288 !important;
            font-weight: 600;
        }

        /* Botón limpiar filtros en sidebar */
        [data-testid="stSidebar"] .stButton > button {
            background-color: #FFEFC4 !important;
            color: #086288 !important;
            font-weight: 700 !important;
            border: none !important;
            border-radius: 6px;
            width: 100%;
            margin-top: 10px;
        }
        [data-testid="stSidebar"] .stButton > button:hover {
            background-color: #97D7FF !important;
            color: #086288 !important;
        }

        /* Encabezado principal */
        .header-box {
            background-color: #086288;
            padding: 20px 25px;
            border-radius: 10px;
            border-left: 8px solid #FFEFC4;
            margin-bottom: 20px;
        }
        .header-box h1 {
            color: #FFFFFF;
            margin: 0;
            font-size: 1.7rem;
        }
        .header-box p {
            color: #97D7FF;
            margin: 5px 0 0 0;
            font-size: 0.95rem;
        }

        /* Pestañas (Tabs) */
        .stTabs [data-baseweb="tab-list"] {
            gap: 6px;
            background-color: #E3EFF7;
            padding: 8px 8px 0 8px;
            border-radius: 10px 10px 0 0;
            border-bottom: 3px solid #086288;
        }
        .stTabs [data-baseweb="tab"] {
            background-color: #97D7FF;
            color: #086288 !important;
            font-weight: 700;
            border-radius: 8px 8px 0 0;
            padding: 10px 18px;
        }
        .stTabs [aria-selected="true"] {
            background-color: #086288 !important;
            color: #FFEFC4 !important;
        }

        /* Caja de reseña debajo de cada gráfico */
        .resena-box {
            background-color: #FFEFC4;
            border-left: 6px solid #086288;
            padding: 16px 20px;
            border-radius: 0 8px 8px 0;
            color: #086288;
            font-size: 0.96rem;
            line-height: 1.5;
            margin-top: 12px;
            box-shadow: 0 2px 6px rgba(8, 98, 136, 0.08);
        }
        .resena-box strong {
            color: #086288;
            text-transform: uppercase;
        }

        /* Tarjetas métricas */
        .kpi-card {
            background-color: #FFFFFF;
            border-top: 4px solid #4D8DBA;
            border-radius: 8px;
            padding: 14px 18px;
            box-shadow: 0 2px 6px rgba(0,0,0,0.05);
            text-align: center;
        }
        .kpi-title {
            color: #4D8DBA;
            font-size: 0.8rem;
            font-weight: 700;
            text-transform: uppercase;
        }
        .kpi-value {
            color: #086288;
            font-size: 1.4rem;
            font-weight: 800;
            margin-top: 4px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==========================================
# 3. CARGA Y NORMALIZACIÓN DE DATOS (PANDAS)
# ==========================================
def normalize_text(text: str) -> str:
    text = str(text).strip().upper()
    text = "".join(
        c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn"
    )
    return " ".join(text.split())


@st.cache_data
def load_data(filepath: str) -> pd.DataFrame:
    if not os.path.exists(filepath):
        return pd.DataFrame()

    # Detectar encoding y separador automáticamente
    for enc in ["utf-8", "latin-1", "cp1252"]:
        try:
            df = pd.read_csv(filepath, sep=None, engine="python", encoding=enc)
            break
        except Exception:
            continue

    # Mapear columnas reales del CSV a las 5 categorías requeridas
    target_cols = {
        "PROGRAMA": ["PROGRAMA"],
        "NIVEL DE INGRESOS": ["NIVEL DE INGRESOS", "NIVEL INGRESOS"],
        "NIVEL DE INGRESO MAXIMO": ["NIVEL DE INGRESO MAXIMO", "NIVEL INGRESO MAXIMO"],
        "VALOR DE MATRICULA": ["VALOR DE MATRICULA", "VALOR MATRICULA"],
        "Valor en SMLMV": ["VALOR EN SMLMV", "VALOR SMLMV", "SMLMV"],
    }

    col_mapping = {}
    normalized_existing = {normalize_text(c): c for c in df.columns}

    for standard_name, aliases in target_cols.items():
        for alias in aliases:
            if alias in normalized_existing:
                col_mapping[normalized_existing[alias]] = standard_name
                break

    df = df.rename(columns=col_mapping)

    # Asegurar que existan las 5 columnas y limpiar valores nulos
    for col in target_cols.keys():
        if col not in df.columns:
            df[col] = "Sin dato"
        else:
            df[col] = df[col].fillna("Sin dato").astype(str).str.strip()

    return df[list(target_cols.keys())]


df_raw = load_data(DATA_PATH)

# ==========================================
# 4. ENCABEZADO PRINCIPAL
# ==========================================
st.markdown(
    """
    <div class="header-box">
        <h1>🎓 Dashboard de Valores de Matrícula y Capacidad Económica</h1>
        <p>Universidad Colegio Mayor de Cundinamarca — Análisis interactivo con filtros encadenados</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if df_raw.empty:
    st.error(
        f"No se encontró el archivo en la ruta: `{DATA_PATH}`. "
        "Verifica que la carpeta `database` y el archivo `.csv` estén en el mismo directorio que este script."
    )
    st.stop()

# ==========================================
# 5. PANEL IZQUIERDO: FILTROS ENCADENADOS
# ==========================================
CATEGORIES = [
    "PROGRAMA",
    "NIVEL DE INGRESOS",
    "NIVEL DE INGRESO MAXIMO",
    "VALOR DE MATRICULA",
    "Valor en SMLMV",
]

with st.sidebar:
    st.header("🔎 Filtros Encadenados")
    st.caption("Seleccione en orden jerárquico para filtrar dinámicamente:")

    if st.button("🔄 Limpiar todos los filtros"):
        for cat in CATEGORIES:
            st.session_state[f"filter_{cat}"] = "Todos"
        st.rerun()

    df_filtered = df_raw.copy()

    # Construcción en cascada (cada filtro depende de los anteriores)
    for idx, cat in enumerate(CATEGORIES, start=1):
        opciones_disponibles = sorted(df_filtered[cat].unique().tolist())
        opciones = ["Todos"] + opciones_disponibles

        key_name = f"filter_{cat}"
        # Si la opción previamente guardada ya no existe tras filtrar arriba, reiniciar a "Todos"
        if key_name in st.session_state and st.session_state[key_name] not in opciones:
            st.session_state[key_name] = "Todos"

        seleccion = st.selectbox(
            label=f"{idx}. {cat}",
            options=opciones,
            key=key_name,
        )

        if seleccion != "Todos":
            df_filtered = df_filtered[df_filtered[cat] == seleccion]

# ==========================================
# 6. INDICADORES RESUMEN (KPIs)
# ==========================================
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-title">Registros Filtrados</div>'
        f'<div class="kpi-value">{len(df_filtered):,}</div></div>',
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-title">Programas Activos</div>'
        f'<div class="kpi-value">{df_filtered["PROGRAMA"].nunique()}</div></div>',
        unsafe_allow_html=True,
    )
with c3:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-title">Niveles de Ingreso</div>'
        f'<div class="kpi-value">{df_filtered["NIVEL DE INGRESOS"].nunique()}</div></div>',
        unsafe_allow_html=True,
    )
with c4:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-title">Rangos SMLMV</div>'
        f'<div class="kpi-value">{df_filtered["Valor en SMLMV"].nunique()}</div></div>',
        unsafe_allow_html=True,
    )

st.write("")

# ==========================================
# 7. PESTAÑAS POR CATEGORÍA + GRÁFICOS + RESEÑAS
# ==========================================
def style_plotly(fig):
    fig.update_layout(
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(color="#086288", family="Segoe UI, sans-serif", size=13),
        title_font=dict(size=18, color="#086288"),
        margin=dict(l=20, r=20, t=55, b=20),
        legend=dict(
            bgcolor="#FFEFC4",
            bordercolor="#086288",
            borderwidth=1,
            font=dict(color="#086288"),
        ),
    )
    fig.update_xaxes(showgrid=False, linecolor="#4D8DBA")
    fig.update_yaxes(gridcolor="#E3EFF7", linecolor="#4D8DBA")
    return fig


tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "📚 PROGRAMA",
        "💰 NIVEL DE INGRESOS",
        "📈 NIVEL DE INGRESO MAXIMO",
        "🧾 VALOR DE MATRICULA",
        "⚖️ Valor en SMLMV",
    ]
)

# --- PESTAÑA 1: PROGRAMA ---
with tab1:
    df_prog = df_filtered["PROGRAMA"].value_counts().reset_index()
    df_prog.columns = ["PROGRAMA", "Registros"]
    fig1 = px.bar(
        df_prog,
        x="Registros",
        y="PROGRAMA",
        orientation="h",
        title="Distribución de Registros por Programa Académico",
        color="PROGRAMA",
        color_discrete_sequence=PALETTE,
        text="Registros",
    )
    fig1.update_traces(textposition="outside", marker_line_color="#086288", marker_line_width=1.2)
    fig1.update_layout(showlegend=False, yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(style_plotly(fig1), use_container_width=True)

    st.markdown(
        """
        <div class="resena-box">
            <strong>Reseña — Programa Académico:</strong> Visualiza la participación y cobertura de cada programa de la 
            Universidad Colegio Mayor de Cundinamarca dentro de la selección actual. Permite identificar qué carreras 
            presentan mayor desagregación tarifaria según los niveles socioeconómicos filtrados.
        </div>
        """,
        unsafe_allow_html=True,
    )

# --- PESTAÑA 2: NIVEL DE INGRESOS ---
with tab2:
    df_niv = df_filtered["NIVEL DE INGRESOS"].value_counts().reset_index()
    df_niv.columns = ["NIVEL DE INGRESOS", "Registros"]
    fig2 = px.pie(
        df_niv,
        names="NIVEL DE INGRESOS",
        values="Registros",
        hole=0.48,
        title="Proporción por Nivel de Ingresos",
        color_discrete_sequence=PALETTE,
    )
    fig2.update_traces(
        textinfo="percent+label",
        marker=dict(line=dict(color="#086288", width=2)),
    )
    st.plotly_chart(style_plotly(fig2), use_container_width=True)

    st.markdown(
        """
        <div class="resena-box">
            <strong>Reseña — Nivel de Ingresos:</strong> Clasifica los segmentos socioeconómicos en los que se divide 
            la población estudiantil. Esta vista permite evaluar la progresividad del sistema de liquidación y la 
            equidad en el acceso a la educación superior pública.
        </div>
        """,
        unsafe_allow_html=True,
    )

# --- PESTAÑA 3: NIVEL DE INGRESO MAXIMO ---
with tab3:
    df_max = df_filtered["NIVEL DE INGRESO MAXIMO"].value_counts().reset_index()
    df_max.columns = ["NIVEL DE INGRESO MAXIMO", "Registros"]
    fig3 = px.bar(
        df_max,
        x="NIVEL DE INGRESO MAXIMO",
        y="Registros",
        title="Frecuencia por Nivel de Ingreso Máximo",
        color="NIVEL DE INGRESO MAXIMO",
        color_discrete_sequence=PALETTE,
        text="Registros",
    )
    fig3.update_traces(textposition="outside", marker_line_color="#086288", marker_line_width=1.2)
    fig3.update_layout(showlegend=False)
    st.plotly_chart(style_plotly(fig3), use_container_width=True)

    st.markdown(
        """
        <div class="resena-box">
            <strong>Reseña — Nivel de Ingreso Máximo:</strong> Expone los topes máximos de capacidad económica asociados a cada 
            rango tarifario. Sirve como referencia técnica para auditar los umbrales de ingresos familiares que determinan 
            el salto entre categorías de cobro.
        </div>
        """,
        unsafe_allow_html=True,
    )

# --- PESTAÑA 4: VALOR DE MATRICULA ---
with tab4:
    df_mat = df_filtered["VALOR DE MATRICULA"].value_counts().reset_index()
    df_mat.columns = ["VALOR DE MATRICULA", "Registros"]
    fig4 = px.funnel(
        df_mat,
        x="Registros",
        y="VALOR DE MATRICULA",
        title="Distribución por Valor de Matrícula ($)",
        color="VALOR DE MATRICULA",
        color_discrete_sequence=PALETTE,
    )
    fig4.update_layout(showlegend=False)
    st.plotly_chart(style_plotly(fig4), use_container_width=True)

    st.markdown(
        """
        <div class="resena-box">
            <strong>Reseña — Valor de Matrícula:</strong> Refleja los montos monetarios exactos establecidos para cada cruce 
            de programa y nivel de ingresos. Permite contrastar la dispersión de tarifas nominales y validar la 
            consistencia financiera entre facultades.
        </div>
        """,
        unsafe_allow_html=True,
    )

# --- PESTAÑA 5: VALOR EN SMLMV ---
with tab5:
    df_smlmv = df_filtered["Valor en SMLMV"].value_counts().reset_index()
    df_smlmv.columns = ["Valor en SMLMV", "Registros"]
    fig5 = px.area(
        df_smlmv,
        x="Valor en SMLMV",
        y="Registros",
        title="Comportamiento del Valor de Matrícula expresado en SMLMV",
        markers=True,
    )
    fig5.update_traces(
        line=dict(color="#086288", width=3),
        fillcolor="rgba(151, 215, 255, 0.55)",
        marker=dict(color="#4D8DBA", size=10, line=dict(color="#086288", width=2)),
    )
    st.plotly_chart(style_plotly(fig5), use_container_width=True)

    st.markdown(
        """
        <div class="resena-box">
            <strong>Reseña — Valor en SMLMV:</strong> Estandariza el costo de la matrícula en Salarios Mínimos Legales 
            Mensuales Vigentes (SMLMV). Esta métrica relativiza el esfuerzo económico del estudiante frente al ingreso 
            mínimo legal, facilitando comparaciones objetivas a través del tiempo.
        </div>
        """,
        unsafe_allow_html=True,
    )

st.write("")

# ==========================================
# 8. ÚNICA TABLA CONSOLIDADA (INICIA OCULTA)
# ==========================================
with st.expander("📋 Ver Tabla Detallada de Registros Filtrados (Clic para desplegar)", expanded=False):
    st.dataframe(
        df_filtered,
        use_container_width=True,
        hide_index=True,
    )
    import os
import re
import unicodedata
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

# ==========================================
# 1. CONFIGURACIÓN DE PÁGINA Y PALETA
# ==========================================
st.set_page_config(
    page_title="Dashboard de Matrículas - Unicolmayor",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

PALETTE = ["#086288", "#4D8DBA", "#97D7FF", "#FFEFC4"]
DATA_PATH = os.path.join(
    "database",
    "Valor_de_Matricula_-_Programas_Universidad_Colegio_Mayor_de_Cundinamarca_20261126.csv",
)

# ==========================================
# 2. ESTILOS CSS PERSONALIZADOS
# ==========================================
st.markdown(
    """
    <style>
        .stApp { background-color: #F4F8FB; color: #086288; }
        [data-testid="stSidebar"] { background-color: #086288; }
        [data-testid="stSidebar"] * { color: #FFFFFF !important; }
        [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2 { color: #FFEFC4 !important; }
        [data-testid="stSidebar"] div[data-baseweb="select"] > div {
            background-color: #FFFFFF !important;
            border: 2px solid #97D7FF !important;
            border-radius: 6px;
        }
        [data-testid="stSidebar"] div[data-baseweb="select"] span,
        [data-testid="stSidebar"] div[data-baseweb="select"] div {
            color: #086288 !important;
            font-weight: 600;
        }
        [data-testid="stSidebar"] .stButton > button {
            background-color: #FFEFC4 !important;
            color: #086288 !important;
            font-weight: 700 !important;
            border: none !important;
            border-radius: 6px;
            width: 100%;
            margin-top: 10px;
        }
        .header-box {
            background-color: #086288;
            padding: 20px 25px;
            border-radius: 10px;
            border-left: 8px solid #FFEFC4;
            margin-bottom: 20px;
        }
        .header-box h1 { color: #FFFFFF; margin: 0; font-size: 1.65rem; }
        .header-box p { color: #97D7FF; margin: 5px 0 0 0; font-size: 0.95rem; }
        .stTabs [data-baseweb="tab-list"] {
            gap: 6px;
            background-color: #E3EFF7;
            padding: 8px 8px 0 8px;
            border-radius: 10px 10px 0 0;
            border-bottom: 3px solid #086288;
        }
        .stTabs [data-baseweb="tab"] {
            background-color: #97D7FF;
            color: #086288 !important;
            font-weight: 700;
            border-radius: 8px 8px 0 0;
            padding: 10px 14px;
        }
        .stTabs [aria-selected="true"] {
            background-color: #086288 !important;
            color: #FFEFC4 !important;
        }
        .resena-box {
            background-color: #FFEFC4;
            border-left: 6px solid #086288;
            padding: 15px 20px;
            border-radius: 0 8px 8px 0;
            color: #086288;
            font-size: 0.95rem;
            line-height: 1.5;
            margin: 10px 0 25px 0;
            box-shadow: 0 2px 6px rgba(8, 98, 136, 0.08);
        }
        .section-banner {
            background-color: #E3EFF7;
            border-left: 5px solid #4D8DBA;
            padding: 10px 16px;
            border-radius: 6px;
            color: #086288;
            font-weight: 700;
            margin-top: 15px;
            margin-bottom: 10px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==========================================
# 3. CARGA Y LIMPIEZA NUMÉRICA (PANDAS)
# ==========================================
def normalize_text(text: str) -> str:
    text = str(text).strip().upper()
    text = "".join(
        c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn"
    )
    return " ".join(text.split())


def clean_numeric(series: pd.Series) -> pd.Series:
    """Extrae valores numéricos limpios de cadenas con $, puntos o comas."""
    cleaned = (
        series.astype(str)
        .str.replace(r"[^\d,.-]", "", regex=True)
        .str.replace(".", "", regex=False)
        .str.replace(",", ".", regex=False)
    )
    return pd.to_numeric(cleaned, errors="coerce").fillna(0)


@st.cache_data
def load_data(filepath: str) -> pd.DataFrame:
    if not os.path.exists(filepath):
        return pd.DataFrame()

    df = pd.DataFrame()
    for enc in ["utf-8", "latin-1", "cp1252"]:
        try:
            df = pd.read_csv(filepath, sep=None, engine="python", encoding=enc)
            break
        except Exception:
            continue

    target_cols = {
        "PROGRAMA": ["PROGRAMA"],
        "NIVEL DE INGRESOS": ["NIVEL DE INGRESOS", "NIVEL INGRESOS"],
        "NIVEL DE INGRESO MAXIMO": ["NIVEL DE INGRESO MAXIMO", "NIVEL INGRESO MAXIMO"],
        "VALOR DE MATRICULA": ["VALOR DE MATRICULA", "VALOR MATRICULA"],
        "Valor en SMLMV": ["VALOR EN SMLMV", "VALOR SMLMV", "SMLMV"],
    }

    col_mapping = {}
    normalized_existing = {normalize_text(c): c for c in df.columns}
    for standard_name, aliases in target_cols.items():
        for alias in aliases:
            if alias in normalized_existing:
                col_mapping[normalized_existing[alias]] = standard_name
                break

    df = df.rename(columns=col_mapping)

    for col in target_cols.keys():
        if col not in df.columns:
            df[col] = "Sin dato"
        else:
            df[col] = df[col].fillna("Sin dato").astype(str).str.strip()

    # Columnas numéricas auxiliares para análisis cuantitativo
    df["_MATRICULA_NUM"] = clean_numeric(df["VALOR DE MATRICULA"])
    df["_SMLMV_NUM"] = clean_numeric(df["Valor en SMLMV"])
    return df


df_raw = load_data(DATA_PATH)

st.markdown(
    """
    <div class="header-box">
        <h1>🎓 Dashboard Analítico de Matrículas y Cruces Categóricos</h1>
        <p>Universidad Colegio Mayor de Cundinamarca — Filtros encadenados y análisis multidimensional</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if df_raw.empty:
    st.error(f"No se encontró el archivo CSV en `{DATA_PATH}`.")
    st.stop()

# ==========================================
# 4. PANEL IZQUIERDO: FILTROS ENCADENADOS
# ==========================================
CATEGORIES = [
    "PROGRAMA",
    "NIVEL DE INGRESOS",
    "NIVEL DE INGRESO MAXIMO",
    "VALOR DE MATRICULA",
    "Valor en SMLMV",
]

with st.sidebar:
    st.header("🔎 Filtros Encadenados")
    if st.button("🔄 Limpiar todos los filtros"):
        for cat in CATEGORIES:
            st.session_state[f"filter_{cat}"] = "Todos"
        st.rerun()

    df_filtered = df_raw.copy()
    for idx, cat in enumerate(CATEGORIES, start=1):
        opciones = ["Todos"] + sorted(df_filtered[cat].unique().tolist())
        key_name = f"filter_{cat}"
        if key_name in st.session_state and st.session_state[key_name] not in opciones:
            st.session_state[key_name] = "Todos"

        seleccion = st.selectbox(f"{idx}. {cat}", options=opciones, key=key_name)
        if seleccion != "Todos":
            df_filtered = df_filtered[df_filtered[cat] == seleccion]


def style_plotly(fig, height=450):
    fig.update_layout(
        height=height,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(color="#086288", family="Segoe UI, sans-serif", size=12),
        title_font=dict(size=17, color="#086288"),
        margin=dict(l=20, r=20, t=55, b=20),
        legend=dict(
            bgcolor="#FFEFC4",
            bordercolor="#086288",
            borderwidth=1,
            font=dict(color="#086288"),
        ),
    )
    fig.update_xaxes(showgrid=False, linecolor="#4D8DBA")
    fig.update_yaxes(gridcolor="#E3EFF7", linecolor="#4D8DBA")
    return fig


# ==========================================
# 5. PESTAÑAS (INDIVIDUALES + CRUCES SOLICITADOS)
# ==========================================
tabs = st.tabs(
    [
        "📊 ANÁLISIS CRUZADO (3 GRUPOS)",
        "📚 PROGRAMA",
        "💰 NIVEL DE INGRESOS",
        "📈 NIVEL DE INGRESO MAXIMO",
        "🧾 VALOR DE MATRICULA",
        "⚖️ Valor en SMLMV",
    ]
)

# ------------------------------------------
# PESTAÑA PRINCIPAL: LOS 3 GRUPOS SOLICITADOS
# ------------------------------------------
with tabs[0]:
    # GRUPO 1: [PROGRAMA, NIVEL DE INGRESOS]
    st.markdown(
        '<div class="section-banner">1. Grupo: [PROGRAMA × NIVEL DE INGRESOS]</div>',
        unsafe_allow_html=True,
    )
    df_g1 = (
        df_filtered.groupby(["PROGRAMA", "NIVEL DE INGRESOS"])
        .size()
        .reset_index(name="Registros")
    )
    fig_g1 = px.bar(
        df_g1,
        x="Registros",
        y="PROGRAMA",
        color="NIVEL DE INGRESOS",
        barmode="stack",
        orientation="h",
        title="Composición de Niveles de Ingreso por Programa Académico",
        color_discrete_sequence=PALETTE,
        text="Registros",
    )
    fig_g1.update_traces(marker_line_color="#086288", marker_line_width=1)
    fig_g1.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(style_plotly(fig_g1, height=480), use_container_width=True)
    st.markdown(
        """
        <div class="resena-box">
            <strong>Análisis [Programa + Nivel de Ingresos]:</strong> Esta barra apilada desglosa cuántos tramos o 
            registros de cada nivel socioeconómico existen dentro de cada carrera. Permite detectar si todos los programas 
            aplican la misma estratificación de ingresos o si ciertas facultades tienen escalas diferenciadas.
        </div>
        """,
        unsafe_allow_html=True,
    )

    # GRUPO 2: [PROGRAMA, NIVEL DE INGRESO MAXIMO]
    st.markdown(
        '<div class="section-banner">2. Grupo: [PROGRAMA × NIVEL DE INGRESO MAXIMO]</div>',
        unsafe_allow_html=True,
    )
    matriz_g2 = pd.crosstab(df_filtered["PROGRAMA"], df_filtered["NIVEL DE INGRESO MAXIMO"])
    fig_g2 = px.imshow(
        matriz_g2,
        text_auto=True,
        aspect="auto",
        title="Mapa de Calor: Concentración de Programas según Nivel de Ingreso Máximo",
        color_continuous_scale=["#FFEFC4", "#97D7FF", "#4D8DBA", "#086288"],
        labels=dict(x="Nivel de Ingreso Máximo", y="Programa", color="Registros"),
    )
    fig_g2.update_traces(xgap=2, ygap=2)
    st.plotly_chart(style_plotly(fig_g2, height=480), use_container_width=True)
    st.markdown(
        """
        <div class="resena-box">
            <strong>Análisis [Programa + Nivel de Ingreso Máximo]:</strong> La matriz de calor evidencia qué topes máximos 
            de ingreso familiar predominan por programa. Las celdas en azul oscuro (<code>#086288</code>) señalan mayor 
            concentración de tarifas en ese techo económico, mientras que los tonos crema (<code>#FFEFC4</code>) indican 
            baja o nula incidencia.
        </div>
        """,
        unsafe_allow_html=True,
    )

    # GRUPO 3: [PROGRAMA, VALOR DE MATRICULA y Valor en SMLMV]
    st.markdown(
        '<div class="section-banner">3. Grupo: [PROGRAMA × VALOR DE MATRICULA y Valor en SMLMV]</div>',
        unsafe_allow_html=True,
    )
    df_g3 = (
        df_filtered.groupby("PROGRAMA", as_index=False)
        .agg(
            Matricula_Promedio=("_MATRICULA_NUM", "mean"),
            Matricula_Max=("_MATRICULA_NUM", "max"),
            SMLMV_Promedio=("_SMLMV_NUM", "mean"),
            Registros=("PROGRAMA", "count"),
        )
        .sort_values("Matricula_Promedio", ascending=False)
    )

    fig_g3 = make_subplots(specs=[[{"secondary_y": True}]])
    fig_g3.add_trace(
        go.Bar(
            x=df_g3["PROGRAMA"],
            y=df_g3["Matricula_Promedio"],
            name="Valor Matrícula Promedio ($)",
            marker_color="#4D8DBA",
            marker_line_color="#086288",
            marker_line_width=1.5,
            hovertemplate="<b>%{x}</b><br>Matrícula Prom: $%{y:,.0f}<extra></extra>",
        ),
        secondary_y=False,
    )
    fig_g3.add_trace(
        go.Scatter(
            x=df_g3["PROGRAMA"],
            y=df_g3["SMLMV_Promedio"],
            name="Equivalencia Promedio (SMLMV)",
            mode="lines+markers",
            line=dict(color="#086288", width=3),
            marker=dict(color="#FFEFC4", size=10, line=dict(color="#086288", width=2.5)),
            hovertemplate="<b>%{x}</b><br>SMLMV Prom: %{y:.2f}<extra></extra>",
        ),
        secondary_y=True,
    )
    fig_g3.update_layout(
        title="Comparativo Dual: Valor de Matrícula ($) vs. Valor en SMLMV por Programa",
        barmode="group",
    )
    fig_g3.update_yaxes(title_text="Valor Matrícula ($ COP)", secondary_y=False)
    fig_g3.update_yaxes(title_text="Valor en SMLMV", secondary_y=True, showgrid=False)
    st.plotly_chart(style_plotly(fig_g3, height=500), use_container_width=True)
    st.markdown(
        """
        <div class="resena-box">
            <strong>Análisis [Programa + Valor Matrícula + SMLMV]:</strong> Este gráfico de doble eje contrasta el 
            costo monetario directo en pesos (barras en <code>#4D8DBA</code>) frente a su peso relativo en salarios 
            mínimos legales vigentes (línea en <code>#086288</code> con nodos en <code>#FFEFC4</code>). Permite verificar la 
            proporcionalidad exacta entre el valor nominal cobrado y el índice SMLMV por programa.
        </div>
        """,
        unsafe_allow_html=True,
    )

# ------------------------------------------
# PESTAÑAS INDIVIDUALES DE CADA CATEGORÍA
# ------------------------------------------
with tabs[1]:
    df_prog = df_filtered["PROGRAMA"].value_counts().reset_index()
    df_prog.columns = ["PROGRAMA", "Registros"]
    fig1 = px.bar(
        df_prog, x="Registros", y="PROGRAMA", orientation="h",
        title="Registros por Programa", color_discrete_sequence=["#086288"], text="Registros"
    )
    fig1.update_traces(textposition="outside")
    fig1.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(style_plotly(fig1), use_container_width=True)
    st.markdown('<div class="resena-box"><strong>Reseña — Programa:</strong> Distribución total de registros por carrera académica bajo los filtros activos.</div>', unsafe_allow_html=True)

with tabs[2]:
    df_niv = df_filtered["NIVEL DE INGRESOS"].value_counts().reset_index()
    df_niv.columns = ["NIVEL DE INGRESOS", "Registros"]
    fig2 = px.pie(
        df_niv, names="NIVEL DE INGRESOS", values="Registros", hole=0.45,
        title="Distribución por Nivel de Ingresos", color_discrete_sequence=PALETTE
    )
    fig2.update_traces(marker=dict(line=dict(color="#086288", width=2)))
    st.plotly_chart(style_plotly(fig2), use_container_width=True)
    st.markdown('<div class="resena-box"><strong>Reseña — Nivel de Ingresos:</strong> Proporción de categorías socioeconómicas evaluadas para la liquidación.</div>', unsafe_allow_html=True)

with tabs[3]:
    df_max = df_filtered["NIVEL DE INGRESO MAXIMO"].value_counts().reset_index()
    df_max.columns = ["NIVEL DE INGRESO MAXIMO", "Registros"]
    fig3 = px.bar(
        df_max, x="NIVEL DE INGRESO MAXIMO", y="Registros",
        title="Frecuencia por Nivel de Ingreso Máximo", color="NIVEL DE INGRESO MAXIMO",
        color_discrete_sequence=PALETTE, text="Registros"
    )
    fig3.update_traces(textposition="outside", marker_line_color="#086288", marker_line_width=1.2)
    fig3.update_layout(showlegend=False)
    st.plotly_chart(style_plotly(fig3), use_container_width=True)
    st.markdown('<div class="resena-box"><strong>Reseña — Nivel de Ingreso Máximo:</strong> Techos máximos de ingresos familiares establecidos en la tabla tarifaria.</div>', unsafe_allow_html=True)

with tabs[4]:
    df_mat = df_filtered["VALOR DE MATRICULA"].value_counts().reset_index()
    df_mat.columns = ["VALOR DE MATRICULA", "Registros"]
    fig4 = px.funnel(
        df_mat, x="Registros", y="VALOR DE MATRICULA",
        title="Distribución por Valor de Matrícula", color="VALOR DE MATRICULA",
        color_discrete_sequence=PALETTE
    )
    fig4.update_layout(showlegend=False)
    st.plotly_chart(style_plotly(fig4), use_container_width=True)
    st.markdown('<div class="resena-box"><strong>Reseña — Valor de Matrícula:</strong> Montos monetarios directos asociados a los registros filtrados.</div>', unsafe_allow_html=True)

with tabs[5]:
    df_smlmv = df_filtered["Valor en SMLMV"].value_counts().reset_index()
    df_smlmv.columns = ["Valor en SMLMV", "Registros"]
    fig5 = px.area(
        df_smlmv, x="Valor en SMLMV", y="Registros",
        title="Distribución de Valor en SMLMV", markers=True
    )
    fig5.update_traces(
        line=dict(color="#086288", width=3),
        fillcolor="rgba(151, 215, 255, 0.55)",
        marker=dict(color="#4D8DBA", size=9, line=dict(color="#086288", width=2)),
    )
    st.plotly_chart(style_plotly(fig5), use_container_width=True)
    st.markdown('<div class="resena-box"><strong>Reseña — Valor en SMLMV:</strong> Equivalencia del costo de matrícula en salarios mínimos legales vigentes.</div>', unsafe_allow_html=True)

# ==========================================
# 6. ÚNICA TABLA (INICIA OCULTA)
# ==========================================
with st.expander("📋 Ver Tabla Consolidada de Datos Filtrados (Clic para desplegar)", expanded=False):
    st.dataframe(df_filtered[CATEGORIES], use_container_width=True, hide_index=True)
    