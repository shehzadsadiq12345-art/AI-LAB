"""Week 13 (part 1): create the Titanic-style passenger dataset.

This is SYNTHETIC data generated with a fixed seed. It follows the
well-known Titanic pattern (female and first-class passengers had a
higher survival chance) so the classification lab can run offline,
but it is NOT the original Kaggle Titanic file and rows do not
describe real passengers.

Only the Python standard library is used (random + csv + math).
Output: titanic_passengers.csv next to this script (600 rows).
"""

import csv
import math
import random
from pathlib import Path

OUTPUT_FILE = Path(__file__).resolve().parent / "titanic_passengers.csv"
PASSENGER_COUNT = 600


def weighted_choice(rng, options, weights):
    return rng.choices(options, weights=weights, k=1)[0]


def make_passenger(rng):
    ticket_class = weighted_choice(rng, [1, 2, 3], [24, 21, 55])
    sex = weighted_choice(rng, ["female", "male"], [35, 65])
    age = round(max(1, min(75, rng.gauss(30, 14))))
    siblings_spouse = weighted_choice(rng, [0, 1, 2, 3], [68, 22, 7, 3])
    parents_children = weighted_choice(rng, [0, 1, 2], [76, 18, 6])
    if ticket_class == 1:
        fare = rng.gauss(85, 40)
    elif ticket_class == 2:
        fare = rng.gauss(21, 8)
    else:
        fare = rng.gauss(9, 5)
    fare = round(max(3, min(260, fare)), 2)
    port = weighted_choice(rng, ["S", "C", "Q"], [72, 19, 9])

    # Survival chance: higher for women and higher ticket classes.
    score = -1.2 - 0.015 * age + 0.004 * fare + rng.gauss(0, 0.7)
    if sex == "female":
        score += 2.4
    if ticket_class == 1:
        score += 1.1
    elif ticket_class == 2:
        score += 0.4
    chance = 1 / (1 + math.exp(-score))
    survived = 1 if rng.random() < chance else 0

    return {
        "Pclass": ticket_class,
        "Sex": sex,
        "Age": age,
        "SibSp": siblings_spouse,
        "Parch": parents_children,
        "Fare": fare,
        "Embarked": port,
        "Survived": survived,
    }


def main():
    rng = random.Random(99)
    passengers = [make_passenger(rng) for _ in range(PASSENGER_COUNT)]

    # Missing values, as in the real Titanic data; handled in part 2.
    for row in rng.sample(passengers, 45):
        row["Age"] = ""
    for row in rng.sample(passengers, 8):
        row["Embarked"] = ""

    fieldnames = list(passengers[0].keys())
    with OUTPUT_FILE.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(passengers)

    survivors = sum(row["Survived"] for row in passengers)
    print(f"Wrote {len(passengers)} synthetic passengers to {OUTPUT_FILE.name}")
    print(f"Survival rate: {survivors / len(passengers):.3f}")
    print("First row:", passengers[0])


if __name__ == "__main__":
    main()
