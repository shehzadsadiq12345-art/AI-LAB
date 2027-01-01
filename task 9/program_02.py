"""Week 9 (part 2): load and explore the student dataset.

Goal of Weeks 9-12: predict final_marks from student habits.
The CSV is synthetic (created by program_01.py in this folder).
This program only inspects the data; cleaning happens in Week 10.
"""

import sys
from pathlib import Path

import pandas as pd

DATA_FILE = Path(__file__).resolve().parent / "student_performance.csv"
TARGET = "final_marks"


def load_data(path):
    if not path.exists():
        print(f"Dataset not found: {path}")
        print("Run program_01.py in this folder first to create it.")
        sys.exit(1)
    return pd.read_csv(path)


def explore(frame):
    print("First 5 rows:")
    print(frame.head())
    print("\nShape (rows, columns):", frame.shape)
    print("\nColumn types:")
    print(frame.dtypes)
    print("\nMissing values in each column:")
    print(frame.isna().sum())
    print("\nSummary statistics:")
    print(frame.describe().round(2))

    features = [name for name in frame.columns if name != TARGET]
    print("\nTarget column:", TARGET)
    print("Feature columns:", features)
    print("\nStudents per department:")
    print(frame["department"].value_counts())
    print("\nCorrelation of numeric columns with final_marks:")
    correlations = frame.corr(numeric_only=True)[TARGET].sort_values(ascending=False)
    print(correlations.round(3))


def main():
    explore(load_data(DATA_FILE))


if __name__ == "__main__":
    main()
