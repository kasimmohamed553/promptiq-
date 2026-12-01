import pandas as pd
import pytest
import promptiq as pi


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "Department": ["IT", "HR", "Finance", "IT", "HR", "Finance"],
        "Salary": [50000, 35000, 45000, 60000, 40000, 55000],
        "Age": [25, 24, 28, 26, 23, 30],
    })



def test_mean(sample_df):
    assert "47,500.0000" in pi.ask(sample_df, "What is the average salary?", show=False)


def test_grouped_mean(sample_df):
    answer = pi.ask(sample_df, "Show average salary by department", show=False)
    assert "IT" in answer and "55000.0" in answer
    assert "HR" in answer and "37500.0" in answer
    assert "Finance" in answer and "50000.0" in answer


def test_top_bottom(sample_df):
    top = pi.ask(sample_df, "Show top 3 salaries", show=False)
    bottom = pi.ask(sample_df, "Show bottom 2 salaries", show=False)
    assert "60000" in top and "55000" in top and "50000" in top
    assert "35000" in bottom and "40000" in bottom


def test_missing_duplicates_shape(sample_df):
    assert "Total missing values: 0" in pi.ask(sample_df, "Find missing values", show=False)
    assert "Duplicate records: 0" in pi.ask(sample_df, "Find duplicate records", show=False)
    assert "Rows: 6" in pi.ask(sample_df, "Show dataset shape", show=False)
