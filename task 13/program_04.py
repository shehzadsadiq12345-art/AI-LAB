"""Week 13 checks: exercise the Flask app through its test client.

No server or browser is started. Each check prints PASS or FAIL and
the script exits with status 1 if anything fails.
"""

import sys

from program_03 import app


def check(label, condition):
    print(("PASS" if condition else "FAIL"), "-", label)
    return bool(condition)


def main():
    client = app.test_client()
    results = []

    home = client.get("/")
    results.append(check("GET / returns 200", home.status_code == 200))
    results.append(check("home page shows the form",
                         b"Would this passenger survive?" in home.data))

    first_class_woman = client.post("/", data={
        "Pclass": "1", "Sex": "female", "Age": "28", "SibSp": "0",
        "Parch": "0", "Fare": "90", "Embarked": "S",
    })
    results.append(check("first-class female passenger predicted to SURVIVE",
                         b"would SURVIVE" in first_class_woman.data))

    third_class_man = client.post("/", data={
        "Pclass": "3", "Sex": "male", "Age": "35", "SibSp": "0",
        "Parch": "0", "Fare": "8", "Embarked": "S",
    })
    results.append(check("third-class male passenger gets a prediction",
                         b"Prediction:" in third_class_man.data))

    bad_age = client.post("/", data={
        "Pclass": "3", "Sex": "male", "Age": "old", "SibSp": "0",
        "Parch": "0", "Fare": "8", "Embarked": "S",
    })
    results.append(check("non-numeric age shows an error",
                         b"Invalid input" in bad_age.data))

    negative_fare = client.post("/", data={
        "Pclass": "3", "Sex": "male", "Age": "35", "SibSp": "0",
        "Parch": "0", "Fare": "-5", "Embarked": "S",
    })
    results.append(check("negative fare shows an error",
                         b"Invalid input" in negative_fare.data))

    print(f"\n{sum(results)}/{len(results)} checks passed")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
