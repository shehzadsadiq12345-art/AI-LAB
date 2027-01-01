"""Week 13 (part 3): Flask app for survival prediction.

Enter passenger details and the model trained in part 2 estimates
whether such a passenger would have survived. Training data was
synthetic, so this is a classroom demonstration only.

Run:  python program_03.py   then open http://127.0.0.1:5000
"""

import pickle
from pathlib import Path

import pandas as pd
from flask import Flask, render_template_string, request

MODEL_PATH = Path(__file__).resolve().parent / "titanic_model.pkl"

app = Flask(__name__)
with MODEL_PATH.open("rb") as handle:
    survival_model = pickle.load(handle)

PAGE = """
<!doctype html>
<html>
<head><title>Titanic Survival Predictor</title></head>
<body>
  <h2>Would this passenger survive?</h2>
  <form method="post">
    <label>Ticket class
      <select name="Pclass">
        <option>1</option><option>2</option><option selected>3</option>
      </select></label><br><br>
    <label>Sex
      <select name="Sex"><option>female</option><option>male</option></select>
    </label><br><br>
    <label>Age <input name="Age" required></label><br><br>
    <label>Siblings / spouse aboard
      <input name="SibSp" value="0" required></label><br><br>
    <label>Parents / children aboard
      <input name="Parch" value="0" required></label><br><br>
    <label>Fare paid <input name="Fare" required></label><br><br>
    <label>Port of embarkation
      <select name="Embarked">
        <option>S</option><option>C</option><option>Q</option>
      </select></label><br><br>
    <button type="submit">Predict</button>
  </form>
  {% if result %}<h3>{{ result }}</h3>{% endif %}
  {% if error %}<h3 style="color:red">{{ error }}</h3>{% endif %}
</body>
</html>
"""


def read_passenger(form):
    passenger = {
        "Pclass": int(form["Pclass"]),
        "Age": float(form["Age"]),
        "SibSp": int(form["SibSp"]),
        "Parch": int(form["Parch"]),
        "Fare": float(form["Fare"]),
        "Sex": form["Sex"],
        "Embarked": form["Embarked"],
    }
    checks = [
        (passenger["Pclass"] in (1, 2, 3), "Ticket class must be 1, 2 or 3."),
        (0 <= passenger["Age"] <= 100, "Age must be between 0 and 100."),
        (passenger["SibSp"] >= 0, "Siblings/spouse cannot be negative."),
        (passenger["Parch"] >= 0, "Parents/children cannot be negative."),
        (passenger["Fare"] >= 0, "Fare cannot be negative."),
        (passenger["Sex"] in ("female", "male"), "Please choose a valid sex."),
        (passenger["Embarked"] in ("S", "C", "Q"), "Please choose a valid port."),
    ]
    for ok, message in checks:
        if not ok:
            raise ValueError(message)
    return passenger


@app.route("/", methods=["GET", "POST"])
def home():
    result = error = None
    if request.method == "POST":
        try:
            passenger = read_passenger(request.form)
            survived = int(survival_model.predict(pd.DataFrame([passenger]))[0])
            result = ("Prediction: this passenger would SURVIVE."
                      if survived == 1 else
                      "Prediction: this passenger would NOT survive.")
        except (ValueError, KeyError) as problem:
            error = f"Invalid input: {problem}"
    return render_template_string(PAGE, result=result, error=error)


if __name__ == "__main__":
    app.run(debug=True)
