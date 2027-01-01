"""Week 7: rule-based campus help assistant.

A student types a question. The program breaks it into words, matches
those words against simple office rules, and then uses breadth-first
search on a small campus map to show the shortest walking route from
the Helpdesk to the office that can solve the problem.

Run with a question:  python program_01.py "I lost my library book"
Run without arguments to see sample questions, then type your own
(type quit to stop).
"""

import sys
from collections import deque

# office -> (words that suggest this office, what to bring)
OFFICES = {
    "Registration Office": (
        {"register", "registration", "admission", "enroll", "semester"},
        "Bring your student card and last semester result card.",
    ),
    "Library": (
        {"library", "book", "books", "borrow", "return", "issue"},
        "Bring your library card; books are issued for 14 days.",
    ),
    "IT Support": (
        {"wifi", "internet", "password", "lms", "computer", "login", "portal"},
        "Bring your student ID for account or LMS help.",
    ),
    "Accounts Office": (
        {"fee", "fees", "payment", "challan", "dues", "scholarship"},
        "Bring a copy of your fee challan.",
    ),
    "Exam Office": (
        {"exam", "exams", "result", "results", "datesheet", "paper", "transcript"},
        "Bring your roll number slip.",
    ),
}

# Walking connections between places on campus (undirected).
PATHS = {
    "Helpdesk": ["Library", "Registration Office", "Accounts Office"],
    "Library": ["Helpdesk", "IT Support"],
    "IT Support": ["Library"],
    "Registration Office": ["Helpdesk", "Exam Office"],
    "Accounts Office": ["Helpdesk", "Exam Office"],
    "Exam Office": ["Registration Office", "Accounts Office"],
}


def words_of(question):
    """Lowercase the question and keep only letters, digits and spaces."""
    cleaned = "".join(ch if ch.isalnum() or ch.isspace() else " " for ch in question.lower())
    return cleaned.split()


def office_for(words):
    """Return the first office whose keyword set shares a word with the question."""
    word_set = set(words)
    for office, (keywords, _advice) in OFFICES.items():
        if word_set & keywords:
            return office
    return None


def shortest_walk(start, destination):
    """Breadth-first search; parent links are used to rebuild the route."""
    if start == destination:
        return [start]
    parent = {start: None}
    frontier = deque([start])
    while frontier:
        place = frontier.popleft()
        for neighbour in PATHS.get(place, []):
            if neighbour in parent:
                continue
            parent[neighbour] = place
            if neighbour == destination:
                route = [neighbour]
                while parent[route[-1]] is not None:
                    route.append(parent[route[-1]])
                return route[::-1]
            frontier.append(neighbour)
    return []


def respond(question):
    question = question.strip()
    if not question:
        print("Please type a question first.\n")
        return
    words = words_of(question)
    print("You asked:", question)
    print("Words found:", words)
    office = office_for(words)
    if office is None:
        print("Assistant: I could not match that to an office.")
        print("Please explain it at the Helpdesk.\n")
        return
    route = shortest_walk("Helpdesk", office)
    print("Assistant: Please visit the", office + ".")
    print("Shortest route:", " -> ".join(route))
    print("Note:", OFFICES[office][1], "\n")


def main():
    if len(sys.argv) > 1:
        respond(" ".join(sys.argv[1:]))
        return
    samples = [
        "How can I register for the next semester?",
        "I forgot my LMS password and cannot login",
        "Where do I pay my fee challan?",
        "What is the canteen menu today?",
    ]
    for sample in samples:
        respond(sample)
    print("Type your own question (quit to stop):")
    while True:
        try:
            line = input("> ")
        except EOFError:
            break
        if line.strip().lower() in {"quit", "exit"}:
            break
        respond(line)


if __name__ == "__main__":
    main()
