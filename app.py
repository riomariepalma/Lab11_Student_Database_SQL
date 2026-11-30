from flask import Flask, render_template, request
import sqlite3
from pathlib import Path

app = Flask(__name__)
DB_PATH = Path(__file__).with_name("students.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS courses (
    course_code TEXT PRIMARY KEY,
    description TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    course TEXT NOT NULL,
    year_level INTEGER NOT NULL,
    FOREIGN KEY (course) REFERENCES courses(course_code)
);
"""

COURSES = [
    ("BS CE", "Civil Engineering"),
    ("BS ECE", "Electronics Engineering"),
    ("BS CpE", "Computer Engineering"),
    # BS ME is intentionally not added, to demonstrate LEFT JOIN / missing course.
]

STUDENTS = [
    ("John Price", "BS CE", 4),           # rowid 1
    ("Kate Laswell", "BS CE", 2),         # rowid 2
    ("Simon Riley", "BS ECE", 4),         # rowid 3
    ("Peter James Cruz", "BS CpE", 3),    # rowid 4
    ("Joe Graves", "BS ME", 4),           # rowid 5
    ("Mark Anthony Lee", "BS CpE", 2),    # rowid 6
    ("John Price", "BS CE", 2),           # rowid 7
    ("Joseph Dunn", "BS ECE", 1),         # rowid 8
    ("Kate Laswell", "BS CpE", 1),        # rowid 9
    ("Peter James Cruz", "BS CE", 3),     # rowid 10
]

QUERY_TITLES = {
    1: "Students in the highest year level",
    2: "Students enrolled in Engineering courses",
    3: "Courses with more than one student",
    4: "Graduation status using CASE",
    5: "All students with course descriptions (LEFT JOIN)",
    6: "Count students with three-part names",
    7: "Highest year level by course",
    8: "Students with even-numbered row IDs",
    9: "Names with at least two lowercase e's",
    10: "Students whose course has no matching course record",
    11: "Course count and average year level",
    12: "Student initials and full names",
    13: "Dynamic name search",
    14: "Most popular course",
    15: "Unique courses for names containing 'a', Years 2–4",
    16: "Student(s) with the longest name",
    17: "BS CE students in the lowest year level",
    18: "Students in courses with Computer in the description",
    19: "Error handling for a nonexistent table",
    20: "Course(s) with the highest enrollment, including ties",
}

QUERIES = {
1: """SELECT full_name, course, year_level
FROM students
WHERE year_level = (SELECT MAX(year_level) FROM students)
ORDER BY id""",
2: """SELECT full_name, course
FROM students
WHERE course IN (
    SELECT course_code FROM courses
    WHERE description LIKE '%Engineering%'
)
ORDER BY id""",
3: """SELECT course, COUNT(*) AS total
FROM students
GROUP BY course
HAVING total > 1
ORDER BY course""",
4: """SELECT full_name, year_level,
CASE WHEN year_level >= 4 THEN 'Graduating'
     ELSE 'Regular' END AS status
FROM students
ORDER BY id""",
5: """SELECT s.full_name, s.course, c.description
FROM students AS s
LEFT JOIN courses AS c ON s.course = c.course_code
ORDER BY s.id""",
6: """SELECT COUNT(*) AS total_three_part_names
FROM students
WHERE TRIM(full_name) LIKE '% % %'""",
7: """SELECT course, MAX(year_level) AS highest_year_level
FROM students
GROUP BY course
ORDER BY highest_year_level DESC, course""",
8: """SELECT id, full_name, course, year_level
FROM students
WHERE id % 2 = 0
ORDER BY id""",
9: """SELECT full_name
FROM students
WHERE LENGTH(full_name) - LENGTH(REPLACE(full_name, 'e', '')) >= 2
ORDER BY id""",
10: """SELECT s.full_name, s.course
FROM students AS s
WHERE NOT EXISTS (
    SELECT 1 FROM courses AS c
    WHERE c.course_code = s.course
)
ORDER BY s.id""",
11: """SELECT course, COUNT(*) AS total,
       ROUND(AVG(year_level), 2) AS average_year_level
FROM students
GROUP BY course
ORDER BY course""",
12: """SELECT SUBSTR(full_name, 1, 1) || '.' AS initial, full_name
FROM students
ORDER BY id""",
# Query 13 is parameterized separately using the keyword field.
13: """SELECT full_name, course, year_level
FROM students
WHERE full_name LIKE ?
ORDER BY id
LIMIT 1""",
14: """SELECT course, COUNT(*) AS total
FROM students
GROUP BY course
ORDER BY total DESC, course
LIMIT 1""",
15: """SELECT DISTINCT course
FROM students
WHERE LOWER(full_name) LIKE '%a%'
  AND year_level BETWEEN 2 AND 4
ORDER BY course""",
16: """SELECT full_name, LENGTH(full_name) AS name_length
FROM students
WHERE LENGTH(full_name) = (SELECT MAX(LENGTH(full_name)) FROM students)
ORDER BY id""",
17: """SELECT COUNT(*) AS total
FROM students
WHERE course = 'BS CE'
  AND year_level = (
      SELECT MIN(year_level) FROM students WHERE course = 'BS CE'
  )""",
18: """SELECT s.full_name, s.course, c.description
FROM students AS s
JOIN courses AS c ON s.course = c.course_code
WHERE c.description LIKE '%Computer%'
ORDER BY s.id""",
19: """SELECT * FROM unknown_table""",
20: """SELECT course, COUNT(*) AS total
FROM students
GROUP BY course
HAVING COUNT(*) = (
    SELECT MAX(course_total)
    FROM (SELECT COUNT(*) AS course_total FROM students GROUP BY course)
)
ORDER BY course""",
}

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def initialize_database():
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(SCHEMA)
        conn.execute("DELETE FROM students")
        conn.execute("DELETE FROM courses")
        conn.executemany("INSERT INTO courses(course_code, description) VALUES (?, ?)", COURSES)
        conn.executemany(
            "INSERT INTO students(full_name, course, year_level) VALUES (?, ?, ?)",
            STUDENTS
        )
        conn.commit()

@app.route("/", methods=["GET", "POST"])
def index():
    selected = request.form.get("query_no", "1")
    keyword = request.form.get("keyword", "John")
    result = None
    error = None
    columns = []
    rows = []
    if request.method == "POST":
        try:
            number = int(selected)
            with connect() as conn:
                if number == 13:
                    cursor = conn.execute(QUERIES[number], (f"%{keyword}%",))
                else:
                    cursor = conn.execute(QUERIES[number])
                rows = [dict(row) for row in cursor.fetchall()]
                columns = list(rows[0].keys()) if rows else [d[0] for d in (cursor.description or [])]
                result = f"Query {number} executed successfully."
        except sqlite3.Error as exc:
            error = f"SQLite error: {exc}"
    return render_template(
        "index.html",
        titles=QUERY_TITLES,
        selected=selected,
        keyword=keyword,
        result=result,
        error=error,
        columns=columns,
        rows=rows
    )

@app.route("/reset", methods=["POST"])
def reset():
    initialize_database()
    return render_template(
        "index.html", titles=QUERY_TITLES, selected="1", keyword="John",
        result="Sample database has been reset.", error=None, columns=[], rows=[]
    )

if __name__ == "__main__":
    initialize_database()
    app.run(debug=True)
