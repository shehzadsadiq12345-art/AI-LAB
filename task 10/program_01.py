"""Week 10: exploratory analysis and pre-processing.

Steps shown on the synthetic student dataset:
1. Count missing values and fill numeric gaps with the column median.
2. Check final_marks for outliers with the IQR rule (rows are kept,
   because a wide spread of marks is natural).
3. One-hot encode the department column.
4. Standardise numeric features with a manual z-score:
   (value - mean) / standard deviation.
The cleaned table is saved as student_performance_clean.csv.
"""

import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
INPUT_FILE = HERE / "student_performance.csv"
OUTPUT_FILE = HERE / "student_performance_clean.csv"
NUMERIC_COLUMNS = ["study_hours_per_day", "attendance_percent", "previous_marks",
                   "sleep_hours", "assignments_completed"]


def fill_missing(frame):
    print("Missing values before cleaning:")
    print(frame.isna().sum())
    for column in ["sleep_hours", "previous_marks"]:
        median = frame[column].median()
        frame[column] = frame[column].fillna(median)
        print(f"Filled missing {column} values with median {median}")
    return frame


def report_outliers(frame):
    q1 = frame["final_marks"].quantile(0.25)
    q3 = frame["final_marks"].quantile(0.75)
    spread = q3 - q1
    low, high = q1 - 1.5 * spread, q3 + 1.5 * spread
    outside = frame[(frame["final_marks"] < low) | (frame["final_marks"] > high)]
    print(f"\nfinal_marks IQR acceptable range: {low:.1f} to {high:.1f}")
    print(f"Rows outside that range: {len(outside)} (kept, marks spread naturally)")


def standardise(frame):
    print("\nNumeric columns before scaling (mean / std):")
    print(frame[NUMERIC_COLUMNS].agg(["mean", "std"]).round(2))
    for column in NUMERIC_COLUMNS:
        mean = frame[column].mean()
        deviation = frame[column].std()
        frame[column] = (frame[column] - mean) / deviation
    return frame


def main():
    if not INPUT_FILE.exists():
        print(f"Dataset not found: {INPUT_FILE}")
        print("Copy student_performance.csv from Week_09, or run Week_09/program_01.py.")
        sys.exit(1)

    data = pd.read_csv(INPUT_FILE)
    print("Original shape:", data.shape)
    data = fill_missing(data)
    report_outliers(data)
    print("\nDepartment distribution:")
    print(data["department"].value_counts())

    cleaned = pd.get_dummies(data, columns=["department"], drop_first=True, dtype=int)
    cleaned = standardise(cleaned)

    print("\nAfter encoding + scaling, first 5 rows:")
    print(cleaned.head().round(3))
    print("\nMissing values after cleaning:", int(cleaned.isna().sum().sum()))
    print("Final shape:", cleaned.shape)
    cleaned.to_csv(OUTPUT_FILE, index=False)
    print("Saved", OUTPUT_FILE.name)


if __name__ == "__main__":
    main()
