import pandas as pd
import re

MESES = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4,
    "May": 5, "Jun": 6, "Jul": 7, "Aug": 8,
    "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12
}

DIM_COLS = [
    "Pack", "Product", "Laboratory", "Product Type", "[Molecule]",
    "ATC I", "ATC II", "ATC III", "ATC IV",
    "Launches by Month (Product)", "Launches by Month (Pack)", "Forms I"
]

def parse_col(col):
    pattern = r"Value (UN|LC) (MAT|MTH) ([A-Za-z]{3})-(\d{2})"
    m = re.match(pattern, col)
    if not m:
        return None

    metric = m.group(1)
    period_type = m.group(2)
    month = MESES[m.group(3)]
    year = 2000 + int(m.group(4))

    date = pd.Timestamp(year=year, month=month, day=1)

    return metric, period_type, date


def transform(df):
    dim_cols = [c for c in DIM_COLS if c in df.columns]

    value_cols = {}
    for c in df.columns:
        if c in dim_cols:
            continue
        parsed = parse_col(c)
        if parsed:
            value_cols[c] = parsed

    df_long = df.melt(
        id_vars=dim_cols,
        value_vars=list(value_cols.keys()),
        var_name="col",
        value_name="Value"
    )

    df_long["Metric"] = df_long["col"].map(lambda x: value_cols[x][0])
    df_long["Type"] = df_long["col"].map(lambda x: value_cols[x][1])
    df_long["Date"] = df_long["col"].map(lambda x: value_cols[x][2])

    df_long.drop(columns="col", inplace=True)

    df_long["Value"] = pd.to_numeric(df_long["Value"], errors="coerce")

    # OFFSET correcto
    df_long["Offset"] = df_long.groupby(
        ["Metric", "Type"]
    )["Date"].rank(method="dense", ascending=False).astype(int) - 1

    return df_long