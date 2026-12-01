import re


CHART_ALIASES = {
    "bar": ("bar chart", "bar graph", "bar plot"),
    "line": ("line chart", "line graph", "line plot"),
    "pie": ("pie chart", "donut chart"),
    "scatter": ("scatter plot", "scatter chart"),
    "hist": ("histogram",),
    "box": ("box plot", "boxplot"),
    "heatmap": ("heatmap", "correlation heatmap"),
    "violin": ("violin plot",),
}


def _find_column(text, columns):
    """Find the longest exact column-name phrase present in the question."""
    lowered = text.lower()
    candidates = sorted(
        (str(c) for c in columns),
        key=len,
        reverse=True
    )
    for name in candidates:
        pattern = r"(?<![a-z0-9_])" + re.escape(name.lower()) + r"(?![a-z0-9_])"
        if re.search(pattern, lowered):
            return name
    return None


def parse_question(question, columns=()):
    q = question.lower().strip()
    parsed = {
        "question": q,
        "intent": "analysis",
        "chart_type": None,
        "operation": None,
        "top_n": None,
        "group_by": None,
        "column": _find_column(q, columns),
        "x": None,
        "y": None,
        "sort_order": None,
    }

    for chart_type, aliases in CHART_ALIASES.items():
        if any(alias in q for alias in aliases):
            parsed["intent"] = "visualization"
            parsed["chart_type"] = chart_type
            break

    top = re.search(r"\btop\s+(\d+)\b", q)
    bottom = re.search(r"\bbottom\s+(\d+)\b", q)
    if top:
        parsed["operation"] = "top"
        parsed["top_n"] = int(top.group(1))
    elif bottom:
        parsed["operation"] = "bottom"
        parsed["top_n"] = int(bottom.group(1))

    # Resolve common aggregations by specific phrases.
    if any(word in q for word in ("average", "mean", "avg")):
        parsed["operation"] = "mean"
    elif "median" in q:
        parsed["operation"] = "median"
    elif any(word in q for word in ("maximum", "highest", "largest", "max ")) or q.startswith("max"):
        parsed["operation"] = "max"
    elif any(word in q for word in ("minimum", "lowest", "smallest", "min ")) or q.startswith("min"):
        parsed["operation"] = "min"
    elif any(word in q for word in ("sum", "total")):
        parsed["operation"] = "sum"
    elif any(word in q for word in ("missing", "null", "empty values")):
        parsed["operation"] = "missing"
    elif any(word in q for word in ("duplicate", "duplicated")):
        parsed["operation"] = "duplicates"
    elif "correlation" in q:
        parsed["operation"] = "correlation"
    elif any(word in q for word in ("describe", "summary", "statistics")):
        parsed["operation"] = "describe"
    elif "unique" in q or "distinct" in q:
        parsed["operation"] = "unique"
    elif "column names" in q or q.strip() == "columns":
        parsed["operation"] = "columns"
    elif any(word in q for word in ("shape", "dimensions", "how many rows", "how many records")):
        parsed["operation"] = "shape"
    elif "count" in q or "number of records" in q or "number of rows" in q:
        parsed["operation"] = "count"

    # "by <column>" / "per <column>" / "for each <column>"
    group_match = re.search(r"\b(?:by|per|for each|in each)\s+(.+?)(?:\?|$)", q)
    if group_match:
        group_phrase = group_match.group(1).strip(" .?!")
        parsed["group_by"] = _find_column(group_phrase, columns)
        if parsed["group_by"] is None:
            # Keep a single-token candidate so analyzer can return a useful error.
            parsed["group_by"] = group_phrase.split()[0] if group_phrase else None

    # Explicit X vs Y in scatter plot questions.
    vs = re.search(r"\b(.+?)\s+vs\.?\s+(.+?)(?:\?|$)", q)
    if vs:
        parsed["x"] = _find_column(vs.group(1), columns)
        parsed["y"] = _find_column(vs.group(2), columns)

    return parsed
