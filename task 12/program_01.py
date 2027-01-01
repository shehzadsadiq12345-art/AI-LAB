"""Week 12: Flask web app for predicting final marks.

Uses the pipeline trained in Week 11 (marks_model.pkl, copied into
this folder). The model was trained on synthetic data, so predictions
are for lab demonstration only.

Run:  python program_01.py   then open http://127.0.0.1:5000
"""

import pickle
from pathlib import Path

import pandas as pd
from flask import Flask, render_template_string, request

MODEL_PATH = Path(__file__).resolve().parent / "marks_model.pkl"
DEPARTMENTS = ["BSAI", "BSCS", "BSSE", "BSDS"]

app = Flask(__name__)
with MODEL_PATH.open("rb") as handle:
    marks_model = pickle.load(handle)

PAGE = """
<!doctype html>
<html>
<head><title>Final Marks Predictor</title></head>
<body>
  <h2>Estimate your final marks</h2>
  <form method="post">
    <label>Study hours per day
      <input name="study_hours_per_day" required></label><br><br>
    <label>Attendance percent (0-100)
      <input name="attendance_percent" required></label><br><br>
    <label>Previous marks (0-100)
      <input name="previous_marks" required></label><br><br>
    <label>Sleep hours
      <input name="sleep_hours" required></label><br><br>
    <label>Assignments completed (0-10)
      <input name="assignments_completed" required></label><br><br>
    <label>Department
      <select name="department">
        {% for dept in departments %}<option>{{ dept }}</option>{% endfor %}
      </select></label><br><br>
    <button type="submit">Predict</button>
  </form>
  {% if result %}<h3>{{ result }}</h3>{% endif %}
  {% if error %}<h3 style="color:red">{{ error }}</h3>{% endif %}
</body>
</html>
"""


def read_student(form):
    """Convert and validate the submitted form into one model row."""
    student = {
        "study_hours_per_day": float(form["study_hours_per_day"]),
        "attendance_percent": float(form["attendance_percent"]),
        "previous_marks": float(form["previous_marks"]),
        "sleep_hours": float(form["sleep_hours"]),
        "assignments_completed": int(form["assignments_completed"]),
        "department": form["department"],
    }
    checks = [
        (0 <= student["study_hours_per_day"] <= 24, "Study hours must be between 0 and 24."),
        (0 <= student["attendance_percent"] <= 100, "Attendance must be between 0 and 100."),
        (0 <= student["previous_marks"] <= 100, "Previous marks must be between 0 and 100."),
        (0 <= student["sleep_hours"] <= 24, "Sleep hours must be between 0 and 24."),
        (0 <= student["assignments_completed"] <= 10,
         "Assignments completed must be between 0 and 10."),
        (student["department"] in DEPARTMENTS, "Please choose a valid department."),
    ]
    for ok, message in checks:
        if not ok:
            raise ValueError(message)
    return student


@app.route("/", methods=["GET", "POST"])
def home():
    result = error = None
    if request.method == "POST":
        try:
            student = read_student(request.form)
            estimate = float(marks_model.predict(pd.DataFrame([student]))[0])
            estimate = max(0.0, min(100.0, estimate))
            result = f"Estimated final marks: {estimate:.1f}"
        except (ValueError, KeyError) as problem:
            error = f"Invalid input: {problem}"
    return render_template_string(PAGE, result=result, error=error,
                                  departments=DEPARTMENTS)


if __name__ == "__main__":
    app.run(debug=True)
