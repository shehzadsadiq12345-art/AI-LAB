"""Week 11: train and evaluate marks prediction models.

The synthetic student data is split 80/20 into train and test rows.
A preprocessing pipeline (median fill, one-hot encoding, scaling)
is attached to each model so the exact same steps can be reused by
the Week 12 web app. Linear Regression and a Decision Tree are
compared with MAE, RMSE and R2; the better pipeline is saved as
marks_model.pkl.
"""

import pickle
import sys
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeRegressor

HERE = Path(__file__).resolve().parent
DATA_FILE = HERE / "student_performance.csv"
MODEL_FILE = HERE / "marks_model.pkl"

NUMERIC = ["study_hours_per_day", "attendance_percent", "previous_marks",
           "sleep_hours", "assignments_completed"]
CATEGORICAL = ["department"]
FEATURES = NUMERIC + CATEGORICAL


def build_preprocessor():
    numeric_steps = Pipeline([
        ("fill_gaps", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
    ])
    return ColumnTransformer([
        ("numeric", numeric_steps, NUMERIC),
        ("category", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
    ])


def evaluate(name, estimator, x_train, x_test, y_train, y_test):
    pipeline = Pipeline([("prepare", build_preprocessor()), ("model", estimator)])
    pipeline.fit(x_train, y_train)
    predicted = pipeline.predict(x_test)
    scores = {
        "MAE": mean_absolute_error(y_test, predicted),
        "RMSE": mean_squared_error(y_test, predicted) ** 0.5,
        "R2": r2_score(y_test, predicted),
    }
    print(f"\n{name}")
    print(f"  MAE  = {scores['MAE']:.2f} marks")
    print(f"  RMSE = {scores['RMSE']:.2f} marks")
    print(f"  R2   = {scores['R2']:.3f}")
    return pipeline, scores


def main():
    if not DATA_FILE.exists():
        print(f"Dataset not found: {DATA_FILE}")
        print("Copy student_performance.csv from Week_09 first.")
        sys.exit(1)

    data = pd.read_csv(DATA_FILE)
    inputs, target = data[FEATURES], data["final_marks"]
    x_train, x_test, y_train, y_test = train_test_split(
        inputs, target, test_size=0.2, random_state=42)
    print(f"Train rows: {len(x_train)}, Test rows: {len(x_test)}")

    candidates = {
        "Linear Regression": LinearRegression(),
        "Decision Tree": DecisionTreeRegressor(max_depth=6, random_state=42),
    }
    trained = {}
    for name, estimator in candidates.items():
        trained[name] = evaluate(name, estimator, x_train, x_test, y_train, y_test)

    best_name = max(trained, key=lambda name: trained[name][1]["R2"])
    best_pipeline, best_scores = trained[best_name]
    print(f"\nBest model: {best_name} (R2 = {best_scores['R2']:.3f})")

    sample_student = pd.DataFrame([{
        "study_hours_per_day": 6, "attendance_percent": 90,
        "previous_marks": 75, "sleep_hours": 7,
        "assignments_completed": 9, "department": "BSAI",
    }])
    estimate = float(best_pipeline.predict(sample_student)[0])
    print(f"Sample prediction for a regular student: {estimate:.1f} marks")

    with MODEL_FILE.open("wb") as handle:
        pickle.dump(best_pipeline, handle)
    print("Saved", MODEL_FILE.name)


if __name__ == "__main__":
    main()
