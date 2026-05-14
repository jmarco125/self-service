import pandas as pd
from TransformData import transform

print("Leyendo Excel...")
df = pd.read_excel("BASE.xlsx")

print("Transformando...")
df_long = transform(df)

# ---------------------------------
# OPTIMIZACIÓN
# ---------------------------------

cat_cols = [
    "Pack",
    "Product",
    "Laboratory",
    "Product Type",
    "[Molecule]",
    "ATC I",
    "ATC II",
    "ATC III",
    "ATC IV",
    "Metric",
    "Type"
]

for c in cat_cols:
    if c in df_long.columns:
        df_long[c] = df_long[c].astype("category")

df_long["Offset"] = df_long["Offset"].astype("int8")

df_long["Value"] = df_long["Value"].astype("float32")

# ---------------------------------
# SAVE
# ---------------------------------

print("Guardando parquet comprimido...")

df_long.to_parquet(
    "model.parquet",
    index=False,
    compression="brotli"
)

print("Listo.")