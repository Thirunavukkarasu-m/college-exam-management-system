def find_column(df, names):
    for col in df.columns:
        clean = col.strip().lower().replace(" ", "")
        for n in names:
            if clean == n.lower().replace(" ", ""):
                return col
    raise ValueError(f"Missing column. Expected one of: {names}")
