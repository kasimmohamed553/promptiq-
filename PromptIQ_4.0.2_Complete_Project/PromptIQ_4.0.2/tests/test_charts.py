import matplotlib
matplotlib.use("Agg")

import pandas as pd
import promptiq as pi


def test_bar_chart_creates_real_figure():
    df = pd.DataFrame({
        "Department": ["IT", "HR", "IT", "HR"],
        "Salary": [50000, 35000, 60000, 40000],
    })
    answer = pi.ask(df, "Create a bar chart of salary by department", show=False)
    assert "successfully generated" in answer.lower()
    assert pi.last_chart is not None
    assert hasattr(pi.last_chart, "savefig")
