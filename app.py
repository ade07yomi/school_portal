import sqlite3
from functools import wraps
from pathlib import Path

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
)

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "school_portal.db"

app = Flask(__name__)
app.secret_key = "replace-this-with-a-random-secret"


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_number TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                student_class TEXT NOT NULL,
                email TEXT
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                subject TEXT NOT NULL,
                ca REAL NOT NULL,
                exam REAL NOT NULL,
                FOREIGN KEY (student_id)
                    REFERENCES students(id),
                UNIQUE (student_id, subject)
            )
        """)

        admin = db.execute(
            "SELECT id FROM users WHERE username = ?",
            ("admin",),
        ).fetchone()

        if admin is None:
            db.execute(
                """
                INSERT INTO users (username, password, role)
                VALUES (?, ?, ?)
                """,
                ("admin", "admin123", "admin"),
            )


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


def admin_required(function):
    @wraps(function)
    @login_required
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Administrator access is required.", "error")
            return redirect(url_for("dashboard"))

        return function(*args, **kwargs)

    return wrapper


def calculate_grade(total):
    if total >= 70:
        return "A"
    elif total >= 60:
        return "B"
    elif total >= 50:
        return "C"
    elif total >= 45:
        return "D"
    elif total >= 40:
        return "E"
    else:
        return "F"


@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        with get_db() as db:
            user = db.execute(
                """
                SELECT * FROM users
                WHERE username = ? AND password = ?
                """,
                (username, password),
            ).fetchone()

        if user:
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]

            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    with get_db() as db:
        student_count = db.execute(
            "SELECT COUNT(*) FROM students"
        ).fetchone()[0]

        score_count = db.execute(
            "SELECT COUNT(*) FROM scores"
        ).fetchone()[0]

        recent_students = db.execute(
            """
            SELECT * FROM students
            ORDER BY id DESC
            LIMIT 5
            """
        ).fetchall()

    return render_template(
        "dashboard.html",
        student_count=student_count,
        score_count=score_count,
        recent_students=recent_students,
    )


@app.route("/students", methods=["GET", "POST"])
@admin_required
def students():
    if request.method == "POST":
        student_number = request.form.get(
            "student_number", ""
        ).strip()

        full_name = request.form.get(
            "full_name", ""
        ).strip()

        student_class = request.form.get(
            "student_class", ""
        ).strip()

        email = request.form.get("email", "").strip()

        if not student_number or not full_name or not student_class:
            flash("Complete all required student fields.", "error")
        else:
            try:
                with get_db() as db:
                    db.execute(
                        """
                        INSERT INTO students (
                            student_number,
                            full_name,
                            student_class,
                            email
                        )
                        VALUES (?, ?, ?, ?)
                        """,
                        (
                            student_number,
                            full_name,
                            student_class,
                            email,
                        ),
                    )

                flash("Student registered successfully.", "success")

            except sqlite3.IntegrityError:
                flash(
                    "That student number already exists.",
                    "error",
                )

        return redirect(url_for("students"))

    search = request.args.get("search", "").strip()

    with get_db() as db:
        student_records = db.execute(
            """
            SELECT * FROM students
            WHERE student_number LIKE ?
               OR full_name LIKE ?
               OR student_class LIKE ?
            ORDER BY full_name
            """,
            (
                f"%{search}%",
                f"%{search}%",
                f"%{search}%",
            ),
        ).fetchall()

    return render_template(
        "students.html",
        students=student_records,
        search=search,
    )


@app.route("/students/delete/<int:student_id>", methods=["POST"])
@admin_required
def delete_student(student_id):
    with get_db() as db:
        db.execute(
            "DELETE FROM scores WHERE student_id = ?",
            (student_id,),
        )

        db.execute(
            "DELETE FROM students WHERE id = ?",
            (student_id,),
        )

    flash("Student record deleted.", "success")
    return redirect(url_for("students"))


@app.route("/scores", methods=["GET", "POST"])
@admin_required
def scores():
    if request.method == "POST":
        student_id = request.form.get("student_id", type=int)
        subject = request.form.get("subject", "").strip()
        ca = request.form.get("ca", type=float)
        exam = request.form.get("exam", type=float)

        if (
            not student_id
            or not subject
            or ca is None
            or exam is None
            or not 0 <= ca <= 40
            or not 0 <= exam <= 60
        ):
            flash(
                "Enter a valid student, subject, CA (0–40) "
                "and examination score (0–60).",
                "error",
            )

            return redirect(url_for("scores"))

        try:
            with get_db() as db:
                student = db.execute(
                    "SELECT id FROM students WHERE id = ?",
                    (student_id,),
                ).fetchone()

                if student is None:
                    flash("Select a valid student.", "error")
                    return redirect(url_for("scores"))

                db.execute(
                    """
                    INSERT INTO scores (
                        student_id,
                        subject,
                        ca,
                        exam
                    )
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(student_id, subject)
                    DO UPDATE SET
                        ca = excluded.ca,
                        exam = excluded.exam
                    """,
                    (student_id, subject, ca, exam),
                )

            flash("Academic score saved.", "success")

        except sqlite3.IntegrityError:
            flash("Unable to save this score.", "error")

        return redirect(url_for("scores"))

    with get_db() as db:
        student_records = db.execute(
            """
            SELECT id, student_number, full_name
            FROM students
            ORDER BY full_name
            """
        ).fetchall()

        score_records = db.execute(
            """
            SELECT
                scores.id,
                students.full_name,
                students.student_number,
                scores.subject,
                scores.ca,
                scores.exam,
                scores.ca + scores.exam AS total
            FROM scores
            JOIN students
                ON students.id = scores.student_id
            ORDER BY students.full_name, scores.subject
            """
        ).fetchall()

    return render_template(
        "scores.html",
        students=student_records,
        scores=score_records,
        calculate_grade=calculate_grade,
    )


@app.route("/reports/<int:student_id>")
@login_required
def report(student_id):
    with get_db() as db:
        student = db.execute(
            "SELECT * FROM students WHERE id = ?",
            (student_id,),
        ).fetchone()

        score_records = db.execute(
            """
            SELECT
                subject,
                ca,
                exam,
                ca + exam AS total
            FROM scores
            WHERE student_id = ?
            ORDER BY subject
            """,
            (student_id,),
        ).fetchall()

    if student is None:
        flash("Student record not found.", "error")
        return redirect(url_for("dashboard"))

    results = []

    for score in score_records:
        results.append({
            "subject": score["subject"],
            "ca": score["ca"],
            "exam": score["exam"],
            "total": score["total"],
            "grade": calculate_grade(score["total"]),
        })

    return render_template(
        "report.html",
        student=student,
        results=results,
    )


if __name__ == "__main__":
    initialize_database()
    app.run(debug=True)