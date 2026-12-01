# PromptIQ 4.0.2

PromptIQ is an offline, rule-based Python package for asking common questions about
tabular datasets and creating real Matplotlib charts. It does not require an API key,
cloud service, or paid language model.

## Current API

```python
import promptiq as pi
import pandas as pd

df = pd.read_csv("your_data.csv")

print(pi.ask(df, "What is the average salary?"))
print(pi.ask(df, "Show average salary by department"))

# Creates a real Matplotlib figure and opens it using the active Matplotlib backend.
print(pi.ask(df, "Create a bar chart of average salary by department"))
print(pi.last_chart)  # Matplotlib Figure, or None if the last request was not a chart
```

For scripts or automated tests, suppress the chart window:

```python
pi.ask(df, "Create a histogram of salary", show=False)
pi.last_chart.savefig("salary_histogram.png", dpi=150, bbox_inches="tight")
```

You can also pass a CSV path directly:

```python
print(pi.ask("data.csv", "How many rows are there?"))
```

## Install locally for testing

From this project directory:

```bash
py -m pip install -e ".[dev,viz]"
py -m pytest -v
py examples/quick_test.py
```

## Supported analysis

- Mean / average, median, sum / total, minimum, maximum
- Grouped aggregations (for example, average salary by department)
- Top N and bottom N rows by a numeric column
- Row and column counts, dataset shape, column names
- Missing values, duplicate rows, unique-value counts
- Numeric descriptive statistics and numeric correlations

## Supported charts

- Bar, line, pie, scatter, histogram, box, violin, heatmap

Chart questions should name the chart type and, where possible, the columns:
`Create a scatter plot of Age vs Salary`.

## Important limitations

PromptIQ 4.0.2 is deterministic, offline natural-language parsing, not a general-purpose
human-level language model. It supports common question patterns, but ambiguous questions
may ask you to specify a column. Always verify results before relying on them in reports
or business decisions. Dates, arbitrary filters, joins, forecasting, and unrestricted
multi-step questions are not supported in this release.

## Release checklist

1. Install into a clean virtual environment.
2. Run `py -m pytest -v`.
3. Run the example and test it with several of your own CSV files.
4. Verify chart windows and saved PNG files.
5. Only after all tests pass, build and upload the distribution to PyPI.

Do not publish a package until you have reviewed the test results and release metadata.
