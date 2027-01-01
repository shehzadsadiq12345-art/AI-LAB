"""Week 9 (part 1): create the student performance dataset.

The data is SYNTHETIC: it is generated here with a fixed random seed
so Weeks 9-12 can run anywhere without a download. It is not real
student records. Final marks are built from study hours, attendance,
previous marks and completed assignments, plus random noise, which
gives the later models a realistic pattern to learn.

Only the Python standard library is used (random + csv).
Output: student_performance.csv next to this script (400 rows).
"""

import csv
import random
from pathlib import Path

OUTPUT_FILE = Path(__file__).resolve().parent / "student_performance.csv"
ROW_COUNT = 400
DEPARTMENTS = ["BSAI", "BSCS", "BSSE", "BSDS"]


def clamp(value, low, high):
    return max(low, min(high, value))


def make_student(rng):
    study_hours = round(clamp(rng.gauss(4.5, 1.8), 0.5, 10), 1)
    attendance = round(clamp(rng.gauss(78, 14), 35, 100))
    previous = round(clamp(rng.gauss(65, 13), 25, 98))
    sleep = round(clamp(rng.gauss(7, 1.2), 4, 10), 1)
    assignments = rng.randint(2, 10)
    department = rng.choice(DEPARTMENTS)

    marks = (20 + 3.0 * study_hours + 0.20 * attendance
             + 0.33 * previous + 1.0 * assignments + rng.gauss(0, 5))
    final_marks = round(clamp(marks, 5, 100))

    return {
        "study_hours_per_day": study_hours,
        "attendance_percent": attendance,
        "previous_marks": previous,
        "sleep_hours": sleep,
        "assignments_completed": assignments,
        "department": department,
        "final_marks": final_marks,
    }


def main():
    rng = random.Random(2027)
    students = [make_student(rng) for _ in range(ROW_COUNT)]

    # Leave a few blanks, like real collected data. Week 10 fills them.
    for row in rng.sample(students, 14):
        row["sleep_hours"] = ""
    for row in rng.sample(students, 10):
        row["previous_marks"] = ""

    fieldnames = list(students[0].keys())
    with OUTPUT_FILE.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(students)

    print(f"Wrote {len(students)} synthetic rows to {OUTPUT_FILE.name}")
    print("Columns:", ", ".join(fieldnames))
    print("First row:", students[0])


if __name__ == "__main__":
    main()
