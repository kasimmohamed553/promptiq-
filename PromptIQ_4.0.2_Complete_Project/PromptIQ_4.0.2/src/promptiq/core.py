from pathlib import Path
import sys

import pandas as pd

package = sys.modules[__package__]
from .analyzer import analyze
from .question_parser import parse_question
from .visualizer import create_chart


def _as_dataframe(data):
    if isinstance(data, pd.DataFrame):
        return data.copy()
    if isinstance(data, (str, Path)):
        path = Path(data).expanduser()
        if not path.exists():
            raise FileNotFoundError(f"Dataset file not found: {path}")
        if path.suffix.lower() != ".csv":
            raise ValueError("Only pandas DataFrames and CSV file paths are supported.")
        return pd.read_csv(path)
    raise TypeError("data must be a pandas DataFrame or a path to a CSV file.")


def ask(data, question, show=True, save_to=None):
    """Answer a supported question about a DataFrame/CSV; create charts on request.

    Parameters
    ----------
    data : pandas.DataFrame or str/pathlib.Path
        Tabular data or a CSV path.
    question : str
        Natural-language question.
    show : bool, default True
        Open generated chart windows using Matplotlib's current backend.
    save_to : str/pathlib.Path, optional
        Save generated charts to this path.
    """
    if not isinstance(question, str) or not question.strip():
        raise ValueError("question must be a non-empty string.")

    df = _as_dataframe(data)
    if df.columns.duplicated().any():
        raise ValueError("Dataset contains duplicate column names; rename them before querying.")

    parsed = parse_question(question, df.columns)

    if parsed["intent"] == "visualization":
        try:
            fig, chart_description = create_chart(df, parsed)
            package.last_chart = fig
            package.last_chart_path = None
            if save_to is not None:
                output = Path(save_to).expanduser()
                output.parent.mkdir(parents=True, exist_ok=True)
                fig.savefig(output, dpi=150, bbox_inches="tight")
                package.last_chart_path = str(output.resolve())
            if show:
                import matplotlib.pyplot as plt
                plt.show()
            return chart_description
        except (ValueError, TypeError, KeyError) as exc:
            package.last_chart = None
            package.last_chart_path = None
            return f"Could not create the requested chart: {exc}"

    package.last_chart = None
    package.last_chart_path = None
    return analyze(df, parsed)
