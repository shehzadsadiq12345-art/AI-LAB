"""Week 12 checks: exercise the Flask app through its test client.

No server or browser is started; Flask's test client sends requests
directly to the app. Each check prints PASS or FAIL, and the script
exits with status 1 if anything fails.
"""

import sys

from program_01 import app

VALID_STUDENT = {
    "study_hours_per_day": "6",
    "attendance_percent": "90",
    "previous_marks": "75",
    "sleep_hours": "7",
    "assignments_completed": "9",
    "department": "BSAI",
}


def check(label, condition):
    print(("PASS" if condition else "FAIL"), "-", label)
    return bool(condition)


def main():
    client = app.test_client()
    results = []

    home = client.get("/")
    results.append(check("GET / returns 200", home.status_code == 200))
    results.append(check("home page shows the form",
                         b"Estimate your final marks" in home.data))

    good = client.post("/", data=VALID_STUDENT)
    results.append(check("valid student returns 200", good.status_code == 200))
    results.append(check("valid student gets a prediction",
                         b"Estimated final marks" in good.data))

    bad_word = client.post("/", data={**VALID_STUDENT, "study_hours_per_day": "six"})
    results.append(check("non-numeric study hours show an error",
                         b"Invalid input" in bad_word.data))

    too_much = client.post("/", data={**VALID_STUDENT, "attendance_percent": "150"})
    results.append(check("attendance above 100 shows an error",
                         b"Invalid input" in too_much.data))

    missing = client.post("/", data={"department": "BSAI"})
    results.append(check("missing fields show an error",
                         b"Invalid input" in missing.data))

    print(f"\n{sum(results)}/{len(results)} checks passed")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
