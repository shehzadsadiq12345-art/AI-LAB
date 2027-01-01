"""Week 8: campus guide with scored keyword matching.

This is the integrated practical version of the Week 7 idea. Instead
of stopping at the first matching word, every office earns one point
per matched keyword and the highest-scoring office wins. The answer
includes office timings, a short description, and the shortest route
from the Main Gate found with breadth-first search.

Run with a question:  python program_01.py "exam result transcript"
Run without arguments for sample questions plus interactive input.
"""

import sys
from collections import deque

# Each office: keywords, opening hours, and what it handles.
OFFICE_INFO = [
    ("Admission Office", {"admission", "apply", "enroll", "registration", "register"},
     "9 AM - 4 PM", "New admissions and semester registration."),
    ("Library", {"library", "book", "borrow", "journal", "return"},
     "8 AM - 8 PM", "Book issue/return and the reading hall."),
    ("IT Helpdesk", {"wifi", "password", "lms", "email", "portal", "login"},
     "9 AM - 5 PM", "LMS, portal, email and Wi-Fi account problems."),
    ("Finance Office", {"fee", "challan", "payment", "scholarship", "dues"},
     "9 AM - 3 PM", "Fee payment, challans and scholarship queries."),
    ("Examination Office", {"exam", "result", "datesheet", "transcript", "paper"},
     "9 AM - 4 PM", "Results, datesheets and transcripts."),
]

LINKS = {
    "Main Gate": ["Library", "Admission Office"],
    "Library": ["Main Gate", "IT Helpdesk"],
    "IT Helpdesk": ["Library", "Examination Office"],
    "Admission Office": ["Main Gate", "Finance Office"],
    "Finance Office": ["Admission Office", "Examination Office"],
    "Examination Office": ["Finance Office", "IT Helpdesk"],
}


def tokenise(text):
    return "".join(ch if ch.isalnum() or ch.isspace() else " " for ch in text.lower()).split()


def best_office(words):
    """Score every office by keyword hits; return (office row, score)."""
    word_set = set(words)
    winner, winner_score = None, 0
    for row in OFFICE_INFO:
        score = len(word_set & row[1])
        if score > winner_score:
            winner, winner_score = row, score
    return winner, winner_score


def route_between(start, goal):
    """BFS that remembers where each place was reached from."""
    came_from = {start: None}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        if current == goal:
            break
        for nxt in LINKS.get(current, []):
            if nxt not in came_from:
                came_from[nxt] = current
                queue.append(nxt)
    if goal not in came_from:
        return []
    path, step = [], goal
    while step is not None:
        path.append(step)
        step = came_from[step]
    return path[::-1]


def answer(question):
    if not question.strip():
        print("Please enter a question.\n")
        return
    office, score = best_office(tokenise(question))
    print("Question:", question)
    if office is None:
        print("Guide: I am not sure about this. Please ask at the Main Gate desk.\n")
        return
    name, _keywords, timing, description = office
    print(f"Guide: go to the {name} ({timing}). Matched keywords: {score}")
    print("Route:", " -> ".join(route_between("Main Gate", name)))
    print("About:", description, "\n")


def main():
    if len(sys.argv) > 1:
        answer(" ".join(sys.argv[1:]))
        return
    for sample in [
        "I want to apply for admission in BSAI",
        "My LMS password is not working",
        "When will the exam result and transcript be available?",
        "Is there a bus to the city centre?",
    ]:
        answer(sample)
    print("Type your own question (quit to stop):")
    while True:
        try:
            line = input("> ")
        except EOFError:
            break
        if line.strip().lower() in {"quit", "exit"}:
            break
        answer(line)


if __name__ == "__main__":
    main()
