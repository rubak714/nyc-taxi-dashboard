"""The SQL course on the command line.

python -m sql                 list the lessons and the questions
python -m sql learn 3         show lesson 3 and its result
python -m sql check 3         check my answer to question 3
python -m sql seal FOLDER     write expected.json again from a private folder with solutions
"""

import hashlib
import json
import sys
from pathlib import Path

import duckdb

from taxi.queries import connect

HERE = Path(__file__).parent
LESSONS = HERE / "lessons"
ANSWERS = HERE / "my_answers"
EXPECTED = HERE / "expected.json"


def find(folder: Path, number: int) -> Path:
    """File 3 is the one whose name begins with 03, so nobody has to type long names."""
    return next(folder.glob(f"{number:02d}_*.sql"))


def has_query(text: str) -> bool:
    """A file with only comments is a question that has no answer yet."""
    return any(line.strip() and not line.strip().startswith("--") for line in text.splitlines())


def plain(value) -> str:
    """5, 5.0 and 5.00 are the same answer, so numbers are written in one way before comparing."""
    try:
        return f"{float(value):.2f}"
    except (TypeError, ValueError):
        return str(value)


def fingerprint(values) -> str:
    """A short code for the values. It can prove an answer without showing it."""
    return hashlib.sha256("|".join(values).encode()).hexdigest()[:16]


def describe(rows: list[tuple]) -> dict:
    """One code for each column, so a hint can name the wrong one."""
    columns = [[plain(value) for value in column] for column in zip(*rows, strict=True)]
    return {
        "rows": len(rows),
        "columns": [fingerprint(column) for column in columns],
        "any_order": fingerprint(sorted("~".join(row) for row in zip(*columns, strict=True))),
    }


def compare(rows: list[tuple], expected: dict) -> str:
    """The first thing that is wrong, in simple words. One hint at a time is enough."""
    if not rows:
        return "Not yet: the query works, but it finds no rows."
    found = describe(rows)
    if found == expected:
        return "Correct!"
    if len(found["columns"]) != len(expected["columns"]):
        return (
            f"Not yet: {len(expected['columns'])} columns are needed, not {len(found['columns'])}."
        )
    if found["rows"] != expected["rows"]:
        return f"Not yet: {expected['rows']} rows are needed, not {found['rows']}."
    if found["any_order"] == expected["any_order"]:
        return "Almost: all rows are right, only the order is not. Look at ORDER BY."
    pairs = zip(found["columns"], expected["columns"], strict=True)
    wrong = [str(place) for place, (mine, right) in enumerate(pairs, start=1) if mine != right]
    columns = " and column ".join(wrong)
    return f"Not yet: look at column {columns}. Is it the filter, the sum or the rounding?"


def learn(number: int) -> None:
    text = find(LESSONS, number).read_text(encoding="utf-8")
    print(text)
    print(connect().sql(text))


def check(number: int) -> None:
    text = find(ANSWERS, number).read_text(encoding="utf-8")
    print(text)
    if not has_query(text):
        print("There is no query in this file yet. Write it under the comments.")
        return
    con = connect()
    try:
        rows = con.execute(text).fetchall()
    except duckdb.Error as error:
        print(f"The database does not understand the query:\n{error}")
        return
    print(con.sql(text))
    print(compare(rows, json.loads(EXPECTED.read_text(encoding="utf-8"))[str(number)]))


def seal(folder: Path) -> None:
    """Keep only the codes of the right results. The solutions stay out of the repository."""
    con = connect()
    codes = {
        str(int(path.name[:2])): describe(con.execute(path.read_text(encoding="utf-8")).fetchall())
        for path in sorted(folder.glob("*.sql"))
    }
    EXPECTED.write_text(json.dumps(codes, indent=2) + "\n", encoding="utf-8", newline="\n")


def overview() -> None:
    print("Lessons (python -m sql learn 1)")
    for path in sorted(LESSONS.glob("*.sql")):
        print("  ", path.stem.replace("_", " "))
    print("\nQuestions (python -m sql check 1)")
    for path in sorted(ANSWERS.glob("*.sql")):
        state = "answered" if has_query(path.read_text(encoding="utf-8")) else "open"
        print("  ", path.stem.replace("_", " "), f"({state})")


if __name__ == "__main__":
    match sys.argv[1:]:
        case ["learn", number]:
            learn(int(number))
        case ["check", number]:
            check(int(number))
        case ["seal", folder]:
            seal(Path(folder))
        case _:
            overview()
