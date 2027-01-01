"""Week 13 (part 2): Titanic survival classification.

Explores the synthetic passenger data, prepares it inside a pipeline
(median/mode filling, one-hot encoding, scaling), then compares four
classifiers on the same stratified test split. The most accurate
pipeline is saved as titanic_model.pkl for the Flask app (part 3).
"""

import pickle
import sys
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

HERE = Path(__file__).resolve().parent
DATA_FILE = HERE / "titanic_passengers.csv"
MODEL_FILE = HERE / "titanic_model.pkl"

NUMERIC = ["Pclass", "Age", "SibSp", "Parch", "Fare"]
CATEGORICAL = ["Sex", "Embarked"]
FEATURES = NUMERIC + CATEGORICAL


def explore(frame):
    print("Shape:", frame.shape)
    print("\nMissing values:")
    print(frame.isna().sum())
    print("\nSurvival rate by sex:")
    print(frame.groupby("Sex")["Survived"].mean().round(3))
    print("\nSurvival rate by ticket class:")
    print(frame.groupby("Pclass")["Survived"].mean().round(3))


def build_preprocessor():
    numeric_steps = Pipeline([
        ("fill_gaps", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
    ])
    category_steps = Pipeline([
        ("fill_gaps", SimpleImputer(strategy="most_frequent")),
        ("encode", OneHotEncoder(handle_unknown="ignore")),
    ])
    return ColumnTransformer([
        ("numeric", numeric_steps, NUMERIC),
        ("category", category_steps, CATEGORICAL),
    ])


def main():
    if not DATA_FILE.exists():
        print(f"Dataset not found: {DATA_FILE}")
        print("Run program_01.py in this folder first to create it.")
        sys.exit(1)

    data = pd.read_csv(DATA_FILE)
    explore(data)

    inputs, target = data[FEATURES], data["Survived"]
    x_train, x_test, y_train, y_test = train_test_split(
        inputs, target, test_size=0.2, random_state=42, stratify=target)
    print(f"\nTrain rows: {len(x_train)}, Test rows: {len(x_test)}")

    classifiers = {
        "Logistic Regression": LogisticRegression(max_iter=1000),
        "KNN": KNeighborsClassifier(n_neighbors=7),
        "Decision Tree": DecisionTreeClassifier(max_depth=5, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=200, random_state=42),
    }

    trained = {}
    for name, classifier in classifiers.items():
        pipeline = Pipeline([("prepare", build_preprocessor()),
                             ("model", classifier)])
        pipeline.fit(x_train, y_train)
        accuracy = accuracy_score(y_test, pipeline.predict(x_test))
        trained[name] = (pipeline, accuracy)
        print(f"{name}: accuracy = {accuracy:.3f}")

    best_name = max(trained, key=lambda name: trained[name][1])
    best_pipeline, best_accuracy = trained[best_name]
    print(f"\nBest model: {best_name} (accuracy {best_accuracy:.3f})")
    print("\nClassification report for the best model:")
    print(classification_report(y_test, best_pipeline.predict(x_test),
                                target_names=["Did not survive", "Survived"]))

    with MODEL_FILE.open("wb") as handle:
        pickle.dump(best_pipeline, handle)
    print("Saved", MODEL_FILE.name)


if __name__ == "__main__":
    main()
