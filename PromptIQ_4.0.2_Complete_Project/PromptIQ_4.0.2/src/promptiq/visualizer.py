import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def _numeric(df):
    return list(df.select_dtypes(include="number").columns)


def _categorical(df):
    return [c for c in df.columns if c not in _numeric(df)]


def _choose_columns(df, parsed):
    q = parsed["question"]
    x = parsed.get("x")
    y = parsed.get("y")
    mentioned = []
    for col in sorted(df.columns, key=lambda c: len(str(c)), reverse=True):
        if str(col).lower() in q:
            mentioned.append(col)

    if x is None and y is None and len(mentioned) >= 2:
        x, y = mentioned[0], mentioned[1]

    nums = _numeric(df)
    cats = _categorical(df)

    if y is None:
        y = next((c for c in mentioned if c in nums), None)
    if x is None:
        x = next((c for c in mentioned if c != y), None)

    chart = parsed["chart_type"]
    if chart in ("scatter",):
        if x is None and len(nums) >= 2:
            x = nums[0]
        if y is None and len(nums) >= 2:
            y = nums[1]
    elif chart in ("hist", "box", "violin"):
        if y is None:
            y = next((c for c in mentioned if c in nums), nums[0] if nums else None)
    elif chart == "heatmap":
        pass
    else:
        if x is None:
            x = cats[0] if cats else (nums[0] if nums else None)
        if y is None:
            y = next((c for c in nums if c != x), None)
    return x, y


def create_chart(df, parsed):
    chart = parsed.get("chart_type")
    if df.empty:
        raise ValueError("the dataset is empty")

    x, y = _choose_columns(df, parsed)
    nums = _numeric(df)

    fig, ax = plt.subplots(figsize=(9, 5))

    if chart == "heatmap":
        if len(nums) < 2:
            raise ValueError("heatmap requires at least two numeric columns")
        corr = df[nums].corr(numeric_only=True)
        image = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1, aspect="auto")
        ax.set_xticks(range(len(nums)), labels=[str(c) for c in nums], rotation=45, ha="right")
        ax.set_yticks(range(len(nums)), labels=[str(c) for c in nums])
        fig.colorbar(image, ax=ax, label="Correlation")
        ax.set_title("Correlation heatmap")
    elif chart == "hist":
        if y is None or y not in nums:
            raise ValueError("histogram requires a numeric column; name it in your question")
        values = pd.to_numeric(df[y], errors="coerce").dropna()
        if values.empty:
            raise ValueError(f"column '{y}' has no valid numeric values")
        ax.hist(values, bins="auto", edgecolor="black")
        ax.set_xlabel(str(y))
        ax.set_ylabel("Frequency")
        ax.set_title(f"Distribution of {y}")
    elif chart in ("box", "violin"):
        if y is None or y not in nums:
            raise ValueError("box/violin plot requires a numeric column; name it in your question")
        values = pd.to_numeric(df[y], errors="coerce").dropna()
        if values.empty:
            raise ValueError(f"column '{y}' has no valid numeric values")
        if chart == "box":
            ax.boxplot(values)
        else:
            ax.violinplot(values, showmeans=True)
        ax.set_xticks([1], [str(y)])
        ax.set_ylabel(str(y))
        ax.set_title(f"{chart.title()} plot of {y}")
    elif chart == "scatter":
        if x not in nums or y not in nums or x == y:
            raise ValueError("scatter plot needs two different numeric columns; use 'X vs Y'")
        valid = df[[x, y]].apply(pd.to_numeric, errors="coerce").dropna()
        if valid.empty:
            raise ValueError("the selected columns contain no valid paired numeric values")
        ax.scatter(valid[x], valid[y], alpha=0.75)
        ax.set_xlabel(str(x))
        ax.set_ylabel(str(y))
        ax.set_title(f"{y} vs {x}")
    elif chart in ("bar", "line", "pie"):
        if x is None or y is None:
            raise ValueError("chart needs a category column and a numeric column; name both")
        if y not in nums:
            raise ValueError(f"Y column '{y}' must be numeric")
        work = df[[x, y]].copy()
        work[y] = pd.to_numeric(work[y], errors="coerce")
        work = work.dropna(subset=[y])
        if work.empty:
            raise ValueError("the selected numeric column has no valid values")
        if x in nums:
            grouped = work.groupby(x, dropna=False)[y].mean().sort_index()
        else:
            grouped = work.groupby(x, dropna=False)[y].mean().sort_values(ascending=False)
        if chart == "bar":
            grouped.plot(kind="bar", ax=ax)
            ax.set_ylabel(f"Mean {y}")
        elif chart == "line":
            grouped.plot(kind="line", marker="o", ax=ax)
            ax.set_ylabel(f"Mean {y}")
        else:
            grouped = grouped[grouped > 0]
            if grouped.empty:
                raise ValueError("pie chart requires positive aggregated values")
            ax.pie(grouped.values, labels=[str(v) for v in grouped.index], autopct="%1.1f%%")
        ax.set_xlabel(str(x))
        ax.set_title(f"{chart.title()} chart: {y} by {x}")
        if chart != "pie":
            ax.tick_params(axis="x", labelrotation=35)
    else:
        raise ValueError(f"unsupported chart type: {chart}")

    fig.tight_layout()
    return fig, f"Chart successfully generated: {chart}. Figure stored in pi.last_chart."
