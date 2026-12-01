import pandas as pd
import promptiq as pi

df = pd.DataFrame({
    "Department": ["IT", "HR", "Finance", "IT", "HR", "Finance"],
    "Salary": [50000, 35000, 45000, 60000, 40000, 55000],
    "Age": [25, 24, 28, 26, 23, 30],
})

print("PromptIQ:", pi.__version__)
for question in [
    "What is the average salary?",
    "Show average salary by department",
    "Show top 3 salaries",
    "Find missing values",
    "Show correlation between columns",
]:
    print(f"\nQUESTION: {question}")
    print(pi.ask(df, question, show=False))

print("\nCreating a chart window...")
print(pi.ask(df, "Create a bar chart of salary by department"))
print("Figure object:", pi.last_chart)
