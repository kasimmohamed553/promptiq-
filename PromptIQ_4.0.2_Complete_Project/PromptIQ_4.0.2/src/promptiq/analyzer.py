import numpy as np
import pandas as pd


def _column_from_question(df, question):
    q = question.lower()
    for col in sorted(df.columns, key=lambda x: len(str(x)), reverse=True):
        name = str(col).lower()
        if name and name in q:
            return col
    return None


def _numeric_columns(df):
    return list(df.select_dtypes(include="number").columns)


def _format_number(value):
    if pd.isna(value):
        return "NaN"
    return f"{value:,.4f}"


def analyze(df, parsed):
    q = parsed["question"]
    op = parsed.get("operation")

    if df.empty:
        return "The dataset contains no rows."

    if op == "shape":
        return f"Rows: {len(df):,}\nColumns: {len(df.columns):,}"

    if op == "columns":
        return "Columns: " + ", ".join(map(str, df.columns))

    if op == "missing":
        counts = df.isna().sum()
        lines = [f"Total missing values: {int(counts.sum())}"]
        lines.extend(f"{col}: {int(count)}" for col, count in counts.items())
        return "\n".join(lines)

    if op == "duplicates":
        return f"Duplicate records: {int(df.duplicated().sum())}"

    if op == "unique":
        col = parsed.get("column") or _column_from_question(df, q)
        if col is None:
            return f"Please name a column. Available columns: {list(df.columns)}"
        return f"Unique values in {col}: {int(df[col].nunique(dropna=True))}"

    if op == "describe":
        return df.describe(include="all").to_string()

    if op == "correlation":
        numeric = df.select_dtypes(include="number")
        if numeric.shape[1] < 2:
            return "At least two numeric columns are required for correlation."
        return numeric.corr().round(4).to_string()

    if op == "count":
        return f"Total records: {len(df):,}"

    if op in ("top", "bottom"):
        col = parsed.get("column") or _column_from_question(df, q)
        numeric = _numeric_columns(df)
        if col is None and len(numeric) == 1:
            col = numeric[0]
        if col is None:
            return f"Please specify a numeric column. Available numeric columns: {numeric}"
        if col not in numeric:
            return f"'{col}' is not a numeric column. Choose from: {numeric}"
        n = parsed.get("top_n") or 5
        if n < 1:
            return "N must be greater than zero."
        result = df.nlargest(n, col) if op == "top" else df.nsmallest(n, col)
        return result.to_string(index=False)

    if op in ("mean", "median", "sum", "min", "max"):
        group_col = parsed.get("group_by")
        if group_col is not None and group_col not in df.columns:
            return f"Grouping column '{group_col}' was not found. Available columns: {list(df.columns)}"

        value_col = parsed.get("column") or _column_from_question(df, q)
        numeric = _numeric_columns(df)
        if value_col == group_col:
            value_col = None
        if value_col is None:
            candidates = [c for c in numeric if c != group_col]
            if len(candidates) == 1:
                value_col = candidates[0]
            else:
                return f"Please specify one numeric column. Available numeric columns: {candidates}"
        if value_col not in numeric:
            return f"'{value_col}' is not numeric. Available numeric columns: {numeric}"

        series = df[value_col].dropna()
        if series.empty:
            return f"No valid numeric values found in '{value_col}'."

        funcs = {
            "mean": series.mean,
            "median": series.median,
            "sum": series.sum,
            "min": series.min,
            "max": series.max,
        }
        if group_col:
            grouped = df.groupby(group_col, dropna=False)[value_col]
            result = getattr(grouped, op)()
            return f"{op.title()} {value_col} by {group_col}:\n{result.to_string()}"
        return f"{op.title()} of {value_col}: {_format_number(funcs[op]())}"

    return (
        "I could not confidently interpret that request. "
        "Try a supported operation such as average, median, top 5, missing values, "
        "duplicates, correlation, or dataset summary."
    )
