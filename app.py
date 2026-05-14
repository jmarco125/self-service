import streamlit as st
import pandas as pd

# ---------------------------------
# CONFIG
# ---------------------------------
st.set_page_config(
    page_title="Self Service BI",
    layout="wide"
)

st.title("📊 Self Service BI")

# ---------------------------------
# LOAD DATA
# ---------------------------------
@st.cache_data
def load_data():

    df = pd.read_parquet("model.parquet")

    # Campo final analítico
    # Ejemplo:
    # UN_MAT_0
    # LC_MTH_3
    df["Campo"] = (
        df["Metric"]
        + "_"
        + df["Type"]
        + "_"
        + df["Offset"].astype(int).astype(str)
    )

    return df

df = load_data()

# ---------------------------------
# SIDEBAR FILTROS
# ---------------------------------
st.sidebar.header("🔎 Filtros")

# Product
product = st.sidebar.selectbox(
    "Producto",
    ["Todos"] + sorted(df["Product"].dropna().unique().tolist())
)

# Laboratory
lab = st.sidebar.selectbox(
    "Laboratorio",
    ["Todos"] + sorted(df["Laboratory"].dropna().unique().tolist())
)

# ---------------------------------
# CAMPOS ANALÍTICOS
# ---------------------------------
st.sidebar.header("📅 Campos")

campos_disponibles = sorted(
    df["Campo"].dropna().unique().tolist(),
    key=lambda x: (
        x.split("_")[0],   # UN / LC
        x.split("_")[1],   # MAT / MTH
        int(x.split("_")[2])  # offset
    )
)

selected_fields = st.sidebar.multiselect(
    "Seleccionar campos",
    options=campos_disponibles,
    default=campos_disponibles[:6]
)

# ---------------------------------
# DIMENSIONES
# ---------------------------------
st.sidebar.header("📑 Dimensiones")

dimensiones_disponibles = [
    c for c in df.columns
    if c not in [
        "Metric",
        "Type",
        "Date",
        "Offset",
        "Value",
        "Campo"
    ]
]

selected_dims = st.sidebar.multiselect(
    "Seleccionar dimensiones",
    options=dimensiones_disponibles,
    default=["Product", "Laboratory"]
)

# ---------------------------------
# FILTRAR DATAFRAME
# ---------------------------------
df_f = df.copy()

if product != "Todos":
    df_f = df_f[df_f["Product"] == product]

if lab != "Todos":
    df_f = df_f[df_f["Laboratory"] == lab]

if selected_fields:
    df_f = df_f[df_f["Campo"].isin(selected_fields)]

# ---------------------------------
# PIVOT TABLE
# ---------------------------------
if selected_dims and selected_fields:

    pivot_df = df_f.pivot_table(
        index=selected_dims,
        columns="Campo",
        values="Value",
        aggfunc="sum"
    ).reset_index()

    # Quitar nombre columnas pivot
    pivot_df.columns.name = None

    # Ordenar columnas dinámicas
    campo_cols = sorted(
        [c for c in pivot_df.columns if "_" in str(c)],
        key=lambda x: (
            x.split("_")[0],       # UN / LC
            x.split("_")[1],       # MAT / MTH
            int(x.split("_")[2])   # Offset
        )
    )

    final_cols = selected_dims + campo_cols

    pivot_df = pivot_df[final_cols]

else:

    pivot_df = pd.DataFrame()

# ---------------------------------
# KPIs
# ---------------------------------
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "📦 Registros",
        len(df_f)
    )

with col2:
    st.metric(
        "💰 Valor total",
        round(df_f["Value"].sum(), 2)
    )

with col3:
    st.metric(
        "📅 Última fecha",
        str(df_f["Date"].max())[:10]
    )

# ---------------------------------
# TABLA FINAL
# ---------------------------------
st.subheader("📋 Tabla pivotada")

if not pivot_df.empty:

    st.dataframe(
        pivot_df,
        use_container_width=True,
        height=700
    )

else:

    st.warning("Selecciona al menos una dimensión y un campo.")

# ---------------------------------
# EXPORT CSV
# ---------------------------------
csv = pivot_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇ Descargar CSV",
    data=csv,
    file_name="self_service_export.csv",
    mime="text/csv"
)

# ---------------------------------
# DEBUG
# ---------------------------------
with st.expander("🔍 Debug"):

    st.write("Shape filtrado:", df_f.shape)

    st.write("Shape pivot:", pivot_df.shape)

    st.write("Primeras filas:")
    st.dataframe(pivot_df.head(20))