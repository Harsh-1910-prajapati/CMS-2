from flask import Flask, render_template, request, redirect, session, url_for, flash
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import date

app = Flask(__name__)
app.secret_key = "college_erp_key_2026"

# ---------- MySQL settings (XAMPP) ----------
DB_HOST = "127.0.0.1"
DB_USER = "root"
DB_PASS = ""
DB_NAME = "college_erp_simple"
DB_PORT = 3306


def get_db():
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
        port=DB_PORT
    )


# one simple login check used by every page
def login_required(role=None):
    def wrapper(fn):
        @wraps(fn)
        def inner(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("login"))
            if role and session.get("role") not in role:
                flash("You are not allowed to open that page")
                return redirect(url_for("dashboard"))
            return fn(*args, **kwargs)
        return inner
    return wrapper


def log_activity(msg):
    db = get_db()
    cur = db.cursor()
    cur.execute("INSERT INTO activity (message) VALUES (%s)", (msg,))
    db.commit()
    cur.close()
    db.close()


def my_student_id():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT id FROM students WHERE user_id=%s", (session["user_id"],))
    row = cur.fetchone()
    cur.close()
    db.close()
    return row["id"] if row else None


@app.context_processor
def common_data():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM settings LIMIT 1")
    row = cur.fetchone()
    cur.close()
    db.close()
    return {"college": row, "today": date.today()}


# ---------------- login / logout ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        db = get_db()
        cur = db.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cur.fetchone()
        # roll number or email can also be used as username
        if not user:
            cur.execute("""SELECT u.* FROM users u
                           JOIN students s ON s.user_id = u.id
                           WHERE s.roll_no=%s OR s.email=%s""", (username, username))
            user = cur.fetchone()
        if not user:
            cur.execute("""SELECT u.* FROM users u
                           JOIN faculty f ON f.user_id = u.id
                           WHERE f.email=%s""", (username,))
            user = cur.fetchone()
        cur.close()
        db.close()
        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            log_activity(user["name"] + " logged in")
            return redirect(url_for("dashboard"))
        flash("Wrong username or password")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------- dashboard ----------------
@app.route("/dashboard")
@login_required()
def dashboard():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT COUNT(*) AS c FROM students")
    total_students = cur.fetchone()["c"]
    cur.execute("SELECT COUNT(*) AS c FROM faculty")
    total_faculty = cur.fetchone()["c"]
    cur.execute("SELECT COUNT(*) AS c FROM courses")
    total_courses = cur.fetchone()["c"]
    cur.execute("SELECT COUNT(*) AS c FROM fees WHERE paid_amount < total_amount")
    pending_fees = cur.fetchone()["c"]
    cur.execute("SELECT * FROM activity ORDER BY id DESC LIMIT 6")
    activities = cur.fetchall()

    extra = {}
    if session["role"] == "student":
        sid = my_student_id()
        cur.execute("SELECT COUNT(*) AS t, SUM(status IN ('present','late')) AS p FROM attendance WHERE student_id=%s", (sid,))
        row = cur.fetchone()
        total = row["t"] or 0
        extra["attendance"] = round((row["p"] or 0) * 100 / total) if total else 0
        cur.execute("SELECT total_amount - paid_amount AS balance FROM fees WHERE student_id=%s", (sid,))
        fee = cur.fetchone()
        extra["balance"] = fee["balance"] if fee else 0

    cur.close()
    db.close()
    return render_template("dashboard.html", total_students=total_students,
                           total_faculty=total_faculty, total_courses=total_courses,
                           pending_fees=pending_fees, activities=activities, extra=extra)


# ---------------- students ----------------
@app.route("/students")
@login_required()
def students():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("""SELECT s.*, d.name AS dept_name, c.name AS course_name
                   FROM students s
                   LEFT JOIN departments d ON s.dept_id = d.id
                   LEFT JOIN courses c ON s.course_id = c.id
                   ORDER BY s.id""")
    student_list = cur.fetchall()
    cur.execute("SELECT * FROM departments ORDER BY name")
    depts = cur.fetchall()
    cur.execute("SELECT * FROM courses ORDER BY name")
    courses = cur.fetchall()
    cur.close()
    db.close()
    return render_template("students.html", students=student_list, depts=depts, courses=courses)


@app.route("/students/add", methods=["POST"])
@login_required(["admin"])
def student_add():
    f = request.form
    db = get_db()
    cur = db.cursor()
    cur.execute("""INSERT INTO students (roll_no, name, email, phone, dept_id, course_id, semester)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                (f["roll_no"], f["name"], f["email"], f["phone"],
                 f["dept_id"], f["course_id"], f["semester"]))
    new_id = cur.lastrowid
    # every student gets a fee record
    cur.execute("INSERT INTO fees (student_id, total_amount, paid_amount) VALUES (%s, %s, %s)",
                (new_id, 50000, 0))
    db.commit()
    cur.close()
    db.close()
    log_activity("New student added: " + f["name"])
    flash("Student added")
    return redirect(url_for("students"))


@app.route("/students/edit/<int:sid>", methods=["GET", "POST"])
@login_required(["admin"])
def student_edit(sid):
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == "POST":
        f = request.form
        cur.execute("""UPDATE students SET roll_no=%s, name=%s, email=%s, phone=%s,
                       dept_id=%s, course_id=%s, semester=%s WHERE id=%s""",
                    (f["roll_no"], f["name"], f["email"], f["phone"],
                     f["dept_id"], f["course_id"], f["semester"], sid))
        db.commit()
        cur.close()
        db.close()
        log_activity("Student updated: " + f["name"])
        flash("Student updated")
        return redirect(url_for("students"))
    cur.execute("SELECT * FROM students WHERE id=%s", (sid,))
    edit_student = cur.fetchone()
    cur.execute("""SELECT s.*, d.name AS dept_name, c.name AS course_name
                   FROM students s
                   LEFT JOIN departments d ON s.dept_id = d.id
                   LEFT JOIN courses c ON s.course_id = c.id
                   ORDER BY s.id""")
    student_list = cur.fetchall()
    cur.execute("SELECT * FROM departments ORDER BY name")
    depts = cur.fetchall()
    cur.execute("SELECT * FROM courses ORDER BY name")
    courses = cur.fetchall()
    cur.close()
    db.close()
    return render_template("students.html", students=student_list, depts=depts,
                           courses=courses, edit_student=edit_student)


@app.route("/students/delete/<int:sid>")
@login_required(["admin"])
def student_delete(sid):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM students WHERE id=%s", (sid,))
    db.commit()
    cur.close()
    db.close()
    log_activity("A student record was deleted")
    flash("Student deleted")
    return redirect(url_for("students"))


# ---------------- faculty ----------------
@app.route("/faculty")
@login_required()
def faculty():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("""SELECT f.*, d.name AS dept_name FROM faculty f
                   LEFT JOIN departments d ON f.dept_id = d.id ORDER BY f.id""")
    faculty_list = cur.fetchall()
    cur.execute("SELECT * FROM departments ORDER BY name")
    depts = cur.fetchall()
    cur.close()
    db.close()
    return render_template("faculty.html", faculty=faculty_list, depts=depts)


@app.route("/faculty/add", methods=["POST"])
@login_required(["admin"])
def faculty_add():
    f = request.form
    db = get_db()
    cur = db.cursor()
    cur.execute("""INSERT INTO faculty (name, email, phone, dept_id, designation)
                   VALUES (%s, %s, %s, %s, %s)""",
                (f["name"], f["email"], f["phone"], f["dept_id"], f["designation"]))
    db.commit()
    cur.close()
    db.close()
    log_activity("New faculty added: " + f["name"])
    flash("Faculty added")
    return redirect(url_for("faculty"))


@app.route("/faculty/edit/<int:fid>", methods=["GET", "POST"])
@login_required(["admin"])
def faculty_edit(fid):
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == "POST":
        f = request.form
        cur.execute("""UPDATE faculty SET name=%s, email=%s, phone=%s, dept_id=%s,
                       designation=%s WHERE id=%s""",
                    (f["name"], f["email"], f["phone"], f["dept_id"], f["designation"], fid))
        db.commit()
        cur.close()
        db.close()
        log_activity("Faculty updated: " + f["name"])
        flash("Faculty updated")
        return redirect(url_for("faculty"))
    cur.execute("SELECT * FROM faculty WHERE id=%s", (fid,))
    edit_faculty = cur.fetchone()
    cur.execute("""SELECT f.*, d.name AS dept_name FROM faculty f
                   LEFT JOIN departments d ON f.dept_id = d.id ORDER BY f.id""")
    faculty_list = cur.fetchall()
    cur.execute("SELECT * FROM departments ORDER BY name")
    depts = cur.fetchall()
    cur.close()
    db.close()
    return render_template("faculty.html", faculty=faculty_list, depts=depts,
                           edit_faculty=edit_faculty)


@app.route("/faculty/delete/<int:fid>")
@login_required(["admin"])
def faculty_delete(fid):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM faculty WHERE id=%s", (fid,))
    db.commit()
    cur.close()
    db.close()
    log_activity("A faculty record was deleted")
    flash("Faculty deleted")
    return redirect(url_for("faculty"))


# ---------------- departments ----------------
@app.route("/departments")
@login_required()
def departments():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM departments ORDER BY id")
    dept_list = cur.fetchall()
    cur.close()
    db.close()
    return render_template("departments.html", depts=dept_list)


@app.route("/departments/add", methods=["POST"])
@login_required(["admin"])
def department_add():
    f = request.form
    db = get_db()
    cur = db.cursor()
    cur.execute("INSERT INTO departments (name, code, hod) VALUES (%s, %s, %s)",
                (f["name"], f["code"], f["hod"]))
    db.commit()
    cur.close()
    db.close()
    log_activity("New department added: " + f["name"])
    flash("Department added")
    return redirect(url_for("departments"))


@app.route("/departments/edit/<int:did>", methods=["GET", "POST"])
@login_required(["admin"])
def department_edit(did):
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == "POST":
        f = request.form
        cur.execute("UPDATE departments SET name=%s, code=%s, hod=%s WHERE id=%s",
                    (f["name"], f["code"], f["hod"], did))
        db.commit()
        cur.close()
        db.close()
        flash("Department updated")
        return redirect(url_for("departments"))
    cur.execute("SELECT * FROM departments WHERE id=%s", (did,))
    edit_dept = cur.fetchone()
    cur.execute("SELECT * FROM departments ORDER BY id")
    dept_list = cur.fetchall()
    cur.close()
    db.close()
    return render_template("departments.html", depts=dept_list, edit_dept=edit_dept)


@app.route("/departments/delete/<int:did>")
@login_required(["admin"])
def department_delete(did):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM departments WHERE id=%s", (did,))
    db.commit()
    cur.close()
    db.close()
    flash("Department deleted")
    return redirect(url_for("departments"))


# ---------------- courses + subjects ----------------
@app.route("/courses")
@login_required()
def courses():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("""SELECT c.*, d.name AS dept_name FROM courses c
                   LEFT JOIN departments d ON c.dept_id = d.id ORDER BY c.id""")
    course_list = cur.fetchall()
    cur.execute("""SELECT s.*, c.name AS course_name, f.name AS faculty_name
                   FROM subjects s
                   LEFT JOIN courses c ON s.course_id = c.id
                   LEFT JOIN faculty f ON s.faculty_id = f.id
                   ORDER BY s.id""")
    subject_list = cur.fetchall()
    cur.execute("SELECT * FROM departments ORDER BY name")
    depts = cur.fetchall()
    cur.execute("SELECT * FROM faculty ORDER BY name")
    faculty_list = cur.fetchall()
    cur.close()
    db.close()
    return render_template("courses.html", courses=course_list, subjects=subject_list,
                           depts=depts, faculty=faculty_list)


@app.route("/courses/add", methods=["POST"])
@login_required(["admin"])
def course_add():
    f = request.form
    db = get_db()
    cur = db.cursor()
    cur.execute("INSERT INTO courses (name, code, dept_id, duration) VALUES (%s, %s, %s, %s)",
                (f["name"], f["code"], f["dept_id"], f["duration"]))
    db.commit()
    cur.close()
    db.close()
    log_activity("New course added: " + f["name"])
    flash("Course added")
    return redirect(url_for("courses"))


@app.route("/courses/edit/<int:cid>", methods=["GET", "POST"])
@login_required(["admin"])
def course_edit(cid):
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == "POST":
        f = request.form
        cur.execute("UPDATE courses SET name=%s, code=%s, dept_id=%s, duration=%s WHERE id=%s",
                    (f["name"], f["code"], f["dept_id"], f["duration"], cid))
        db.commit()
        cur.close()
        db.close()
        flash("Course updated")
        return redirect(url_for("courses"))
    cur.execute("SELECT * FROM courses WHERE id=%s", (cid,))
    edit_course = cur.fetchone()
    cur.execute("""SELECT c.*, d.name AS dept_name FROM courses c
                   LEFT JOIN departments d ON c.dept_id = d.id ORDER BY c.id""")
    course_list = cur.fetchall()
    cur.execute("""SELECT s.*, c.name AS course_name, f.name AS faculty_name
                   FROM subjects s
                   LEFT JOIN courses c ON s.course_id = c.id
                   LEFT JOIN faculty f ON s.faculty_id = f.id
                   ORDER BY s.id""")
    subject_list = cur.fetchall()
    cur.execute("SELECT * FROM departments ORDER BY name")
    depts = cur.fetchall()
    cur.execute("SELECT * FROM faculty ORDER BY name")
    faculty_list = cur.fetchall()
    cur.close()
    db.close()
    return render_template("courses.html", courses=course_list, subjects=subject_list,
                           depts=depts, faculty=faculty_list, edit_course=edit_course)


@app.route("/courses/delete/<int:cid>")
@login_required(["admin"])
def course_delete(cid):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM courses WHERE id=%s", (cid,))
    db.commit()
    cur.close()
    db.close()
    flash("Course deleted")
    return redirect(url_for("courses"))


@app.route("/subjects/add", methods=["POST"])
@login_required(["admin"])
def subject_add():
    f = request.form
    db = get_db()
    cur = db.cursor()
    cur.execute("""INSERT INTO subjects (name, code, course_id, semester, faculty_id)
                   VALUES (%s, %s, %s, %s, %s)""",
                (f["name"], f["code"], f["course_id"], f["semester"], f["faculty_id"]))
    db.commit()
    cur.close()
    db.close()
    log_activity("New subject added: " + f["name"])
    flash("Subject added")
    return redirect(url_for("courses"))


@app.route("/subjects/edit/<int:sid>", methods=["GET", "POST"])
@login_required(["admin"])
def subject_edit(sid):
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == "POST":
        f = request.form
        cur.execute("""UPDATE subjects SET name=%s, code=%s, course_id=%s,
                       semester=%s, faculty_id=%s WHERE id=%s""",
                    (f["name"], f["code"], f["course_id"], f["semester"], f["faculty_id"], sid))
        db.commit()
        cur.close()
        db.close()
        flash("Subject updated")
        return redirect(url_for("courses"))
    cur.execute("SELECT * FROM subjects WHERE id=%s", (sid,))
    edit_subject = cur.fetchone()
    cur.execute("""SELECT c.*, d.name AS dept_name FROM courses c
                   LEFT JOIN departments d ON c.dept_id = d.id ORDER BY c.id""")
    course_list = cur.fetchall()
    cur.execute("""SELECT s.*, c.name AS course_name, f.name AS faculty_name
                   FROM subjects s
                   LEFT JOIN courses c ON s.course_id = c.id
                   LEFT JOIN faculty f ON s.faculty_id = f.id
                   ORDER BY s.id""")
    subject_list = cur.fetchall()
    cur.execute("SELECT * FROM departments ORDER BY name")
    depts = cur.fetchall()
    cur.execute("SELECT * FROM faculty ORDER BY name")
    faculty_list = cur.fetchall()
    cur.close()
    db.close()
    return render_template("courses.html", courses=course_list, subjects=subject_list,
                           depts=depts, faculty=faculty_list, edit_subject=edit_subject)


@app.route("/subjects/delete/<int:sid>")
@login_required(["admin"])
def subject_delete(sid):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM subjects WHERE id=%s", (sid,))
    db.commit()
    cur.close()
    db.close()
    flash("Subject deleted")
    return redirect(url_for("courses"))


# ---------------- attendance ----------------
@app.route("/attendance")
@login_required()
def attendance():
    db = get_db()
    cur = db.cursor(dictionary=True)
    if session["role"] == "student":
        sid = my_student_id()
        cur.execute("""SELECT a.*, sub.name AS subject_name FROM attendance a
                       JOIN subjects sub ON a.subject_id = sub.id
                       WHERE a.student_id=%s ORDER BY a.att_date DESC""", (sid,))
        records = cur.fetchall()
        total = len(records)
        attended = 0
        for r in records:
            if r["status"] in ("present", "late"):
                attended += 1
        percent = round(attended * 100 / total) if total else 0
        cur.close()
        db.close()
        return render_template("attendance.html", records=records, percent=percent,
                               total=total, attended=attended)
    cur.execute("SELECT id, roll_no, name FROM students ORDER BY roll_no")
    students = cur.fetchall()
    cur.execute("SELECT id, name, code FROM subjects ORDER BY name")
    subjects = cur.fetchall()
    cur.execute("""SELECT a.*, st.name AS student_name, st.roll_no, sub.name AS subject_name
                   FROM attendance a
                   JOIN students st ON a.student_id = st.id
                   JOIN subjects sub ON a.subject_id = sub.id
                   ORDER BY a.id DESC LIMIT 20""")
    records = cur.fetchall()
    cur.close()
    db.close()
    return render_template("attendance.html", students=students, subjects=subjects,
                           records=records)


@app.route("/attendance/mark", methods=["POST"])
@login_required(["admin", "faculty"])
def attendance_mark():
    f = request.form
    db = get_db()
    cur = db.cursor()
    cur.execute("""INSERT INTO attendance (student_id, subject_id, att_date, status, marked_by)
                   VALUES (%s, %s, %s, %s, %s)""",
                (f["student_id"], f["subject_id"], f["att_date"], f["status"], session["name"]))
    db.commit()
    cur.close()
    db.close()
    log_activity("Attendance marked for " + f["att_date"])
    flash("Attendance saved")
    return redirect(url_for("attendance"))


# ---------------- exams + results ----------------
@app.route("/exams")
@login_required()
def exams():
    db = get_db()
    cur = db.cursor(dictionary=True)
    if session["role"] == "student":
        sid = my_student_id()
        cur.execute("""SELECT r.*, e.name AS exam_name, e.max_marks, sub.name AS subject_name
                       FROM results r
                       JOIN exams e ON r.exam_id = e.id
                       JOIN subjects sub ON e.subject_id = sub.id
                       WHERE r.student_id=%s ORDER BY r.id DESC""", (sid,))
        my_results = cur.fetchall()
        cur.close()
        db.close()
        return render_template("exams.html", my_results=my_results)
    cur.execute("""SELECT e.*, sub.name AS subject_name FROM exams e
                   JOIN subjects sub ON e.subject_id = sub.id ORDER BY e.id DESC""")
    all_exams = cur.fetchall()
    cur.execute("SELECT id, roll_no, name FROM students ORDER BY roll_no")
    students = cur.fetchall()
    cur.execute("SELECT id, name FROM subjects ORDER BY name")
    subjects = cur.fetchall()
    cur.execute("""SELECT r.*, st.name AS student_name, e.name AS exam_name
                   FROM results r
                   JOIN students st ON r.student_id = st.id
                   JOIN exams e ON r.exam_id = e.id
                   ORDER BY r.id DESC LIMIT 15""")
    all_results = cur.fetchall()
    cur.close()
    db.close()
    return render_template("exams.html", all_exams=all_exams, students=students,
                           subjects=subjects, all_results=all_results)


@app.route("/exams/add", methods=["POST"])
@login_required(["admin"])
def exam_add():
    f = request.form
    db = get_db()
    cur = db.cursor()
    cur.execute("INSERT INTO exams (name, subject_id, exam_date, max_marks) VALUES (%s, %s, %s, %s)",
                (f["name"], f["subject_id"], f["exam_date"], f["max_marks"]))
    db.commit()
    cur.close()
    db.close()
    log_activity("New exam added: " + f["name"])
    flash("Exam added")
    return redirect(url_for("exams"))


@app.route("/results/add", methods=["POST"])
@login_required(["admin"])
def result_add():
    f = request.form
    db = get_db()
    cur = db.cursor()
    cur.execute("INSERT INTO results (exam_id, student_id, marks, grade) VALUES (%s, %s, %s, %s)",
                (f["exam_id"], f["student_id"], f["marks"], f["grade"]))
    db.commit()
    cur.close()
    db.close()
    log_activity("Result entered for a student")
    flash("Result saved")
    return redirect(url_for("exams"))


# ---------------- fees ----------------
@app.route("/fees")
@login_required()
def fees():
    db = get_db()
    cur = db.cursor(dictionary=True)
    if session["role"] == "student":
        sid = my_student_id()
        cur.execute("""SELECT f.*, s.roll_no, s.name FROM fees f
                       JOIN students s ON f.student_id = s.id
                       WHERE f.student_id=%s""", (sid,))
        my_fees = cur.fetchone()
        cur.close()
        db.close()
        return render_template("fees.html", my_fees=my_fees)
    cur.execute("""SELECT f.*, s.roll_no, s.name FROM fees f
                   JOIN students s ON f.student_id = s.id ORDER BY s.roll_no""")
    fee_list = cur.fetchall()
    cur.execute("SELECT id, roll_no, name FROM students ORDER BY roll_no")
    students = cur.fetchall()
    cur.close()
    db.close()
    return render_template("fees.html", fees=fee_list, students=students)


@app.route("/fees/pay", methods=["POST"])
@login_required(["admin"])
def fee_pay():
    f = request.form
    db = get_db()
    cur = db.cursor()
    cur.execute("UPDATE fees SET paid_amount = paid_amount + %s WHERE student_id=%s",
                (f["amount"], f["student_id"]))
    db.commit()
    cur.close()
    db.close()
    log_activity("Fee payment of " + f["amount"] + " recorded")
    flash("Payment recorded")
    return redirect(url_for("fees"))


# ---------------- timetable ----------------
@app.route("/timetable")
@login_required()
def timetable():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("""SELECT t.*, c.name AS course_name, sub.name AS subject_name,
                   f.name AS faculty_name FROM timetable t
                   LEFT JOIN courses c ON t.course_id = c.id
                   LEFT JOIN subjects sub ON t.subject_id = sub.id
                   LEFT JOIN faculty f ON t.faculty_id = f.id
                   ORDER BY FIELD(t.day_name,'Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'),
                   t.start_time""")
    slots = cur.fetchall()
    cur.execute("SELECT * FROM courses ORDER BY name")
    courses = cur.fetchall()
    cur.execute("SELECT * FROM subjects ORDER BY name")
    subjects = cur.fetchall()
    cur.execute("SELECT * FROM faculty ORDER BY name")
    faculty_list = cur.fetchall()
    cur.close()
    db.close()
    return render_template("timetable.html", slots=slots, courses=courses,
                           subjects=subjects, faculty=faculty_list)


@app.route("/timetable/add", methods=["POST"])
@login_required(["admin"])
def timetable_add():
    f = request.form
    db = get_db()
    cur = db.cursor()
    cur.execute("""INSERT INTO timetable (course_id, subject_id, day_name, start_time,
                   end_time, room, faculty_id) VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                (f["course_id"], f["subject_id"], f["day_name"], f["start_time"],
                 f["end_time"], f["room"], f["faculty_id"]))
    db.commit()
    cur.close()
    db.close()
    flash("Class added to timetable")
    return redirect(url_for("timetable"))


@app.route("/timetable/delete/<int:tid>")
@login_required(["admin"])
def timetable_delete(tid):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM timetable WHERE id=%s", (tid,))
    db.commit()
    cur.close()
    db.close()
    flash("Class removed")
    return redirect(url_for("timetable"))


# ---------------- notices ----------------
@app.route("/notices", methods=["GET", "POST"])
@login_required()
def notices():
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == "POST":
        if session["role"] != "admin":
            flash("Only admin can post a notice")
            return redirect(url_for("notices"))
        cur.execute("INSERT INTO notices (title, message, posted_on) VALUES (%s, %s, %s)",
                    (request.form["title"], request.form["message"], date.today()))
        db.commit()
        flash("Notice posted")
    cur.execute("SELECT * FROM notices ORDER BY id DESC")
    notice_list = cur.fetchall()
    cur.close()
    db.close()
    return render_template("notices.html", notices=notice_list)


@app.route("/notices/delete/<int:nid>")
@login_required(["admin"])
def notice_delete(nid):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM notices WHERE id=%s", (nid,))
    db.commit()
    cur.close()
    db.close()
    flash("Notice deleted")
    return redirect(url_for("notices"))


# ---------------- events ----------------
@app.route("/events", methods=["GET", "POST"])
@login_required()
def events():
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == "POST":
        if session["role"] != "admin":
            flash("Only admin can add an event")
            return redirect(url_for("events"))
        cur.execute("""INSERT INTO events (title, description, event_date, venue)
                       VALUES (%s, %s, %s, %s)""",
                    (request.form["title"], request.form["description"],
                     request.form["event_date"], request.form["venue"]))
        db.commit()
        flash("Event added")
    cur.execute("SELECT * FROM events ORDER BY event_date")
    event_list = cur.fetchall()
    cur.close()
    db.close()
    return render_template("events.html", events=event_list)


@app.route("/events/delete/<int:eid>")
@login_required(["admin"])
def event_delete(eid):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM events WHERE id=%s", (eid,))
    db.commit()
    cur.close()
    db.close()
    flash("Event deleted")
    return redirect(url_for("events"))


# ---------------- library ----------------
@app.route("/library")
@login_required()
def library():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM books ORDER BY title")
    books = cur.fetchall()
    if session["role"] == "student":
        sid = my_student_id()
        cur.execute("""SELECT i.*, b.title, b.author FROM issued_books i
                       JOIN books b ON i.book_id = b.id
                       WHERE i.student_id=%s ORDER BY i.id DESC""", (sid,))
        issued = cur.fetchall()
        cur.close()
        db.close()
        return render_template("library.html", books=books, issued=issued)
    cur.execute("""SELECT i.*, b.title, s.name AS student_name, s.roll_no
                   FROM issued_books i
                   JOIN books b ON i.book_id = b.id
                   JOIN students s ON i.student_id = s.id
                   ORDER BY i.id DESC""")
    issued = cur.fetchall()
    cur.execute("SELECT id, roll_no, name FROM students ORDER BY roll_no")
    students = cur.fetchall()
    cur.close()
    db.close()
    return render_template("library.html", books=books, issued=issued, students=students)


@app.route("/books/add", methods=["POST"])
@login_required(["admin"])
def book_add():
    f = request.form
    db = get_db()
    cur = db.cursor()
    cur.execute("""INSERT INTO books (title, author, isbn, total_copies, available)
                   VALUES (%s, %s, %s, %s, %s)""",
                (f["title"], f["author"], f["isbn"], f["total_copies"], f["total_copies"]))
    db.commit()
    cur.close()
    db.close()
    flash("Book added")
    return redirect(url_for("library"))


@app.route("/library/issue", methods=["POST"])
@login_required(["admin"])
def book_issue():
    f = request.form
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM books WHERE id=%s", (f["book_id"],))
    book = cur.fetchone()
    if book and book["available"] > 0:
        cur.execute("""INSERT INTO issued_books (book_id, student_id, issue_date, status)
                       VALUES (%s, %s, %s, 'issued')""",
                    (f["book_id"], f["student_id"], date.today()))
        cur.execute("UPDATE books SET available = available - 1 WHERE id=%s", (f["book_id"],))
        db.commit()
        flash("Book issued")
    else:
        flash("No copy available")
    cur.close()
    db.close()
    return redirect(url_for("library"))


@app.route("/library/return/<int:iid>")
@login_required(["admin"])
def book_return(iid):
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM issued_books WHERE id=%s", (iid,))
    row = cur.fetchone()
    if row and row["status"] == "issued":
        cur.execute("UPDATE issued_books SET status='returned', return_date=%s WHERE id=%s",
                    (date.today(), iid))
        cur.execute("UPDATE books SET available = available + 1 WHERE id=%s", (row["book_id"],))
        db.commit()
        flash("Book returned")
    cur.close()
    db.close()
    return redirect(url_for("library"))


# ---------------- complaints ----------------
@app.route("/complaints", methods=["GET", "POST"])
@login_required()
def complaints():
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == "POST":
        if session["role"] != "student":
            flash("Only students can submit a complaint")
            return redirect(url_for("complaints"))
        cur.execute("""INSERT INTO complaints (student_id, subject, message, status, created_on)
                       VALUES (%s, %s, %s, 'open', %s)""",
                    (my_student_id(), request.form["subject"],
                     request.form["message"], date.today()))
        db.commit()
        flash("Complaint submitted")
    if session["role"] == "student":
        cur.execute("""SELECT * FROM complaints WHERE student_id=%s ORDER BY id DESC""",
                    (my_student_id(),))
    else:
        cur.execute("""SELECT c.*, s.name AS student_name, s.roll_no FROM complaints c
                       JOIN students s ON c.student_id = s.id ORDER BY c.id DESC""")
    complaint_list = cur.fetchall()
    cur.close()
    db.close()
    return render_template("complaints.html", complaints=complaint_list)


@app.route("/complaints/reply/<int:cid>", methods=["POST"])
@login_required(["admin"])
def complaint_reply(cid):
    db = get_db()
    cur = db.cursor()
    cur.execute("UPDATE complaints SET reply=%s, status='closed' WHERE id=%s",
                (request.form["reply"], cid))
    db.commit()
    cur.close()
    db.close()
    flash("Reply sent and complaint closed")
    return redirect(url_for("complaints"))


# ---------------- reports ----------------
@app.route("/reports")
@login_required()
def reports():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("""SELECT s.*, d.name AS dept_name FROM students s
                   LEFT JOIN departments d ON s.dept_id = d.id ORDER BY s.roll_no""")
    student_list = cur.fetchall()
    cur.execute("""SELECT s.roll_no, s.name, COUNT(a.id) AS total,
                   SUM(CASE WHEN a.status IN ('present','late') THEN 1 ELSE 0 END) AS attended
                   FROM students s LEFT JOIN attendance a ON a.student_id = s.id
                   GROUP BY s.id ORDER BY s.roll_no""")
    attendance = cur.fetchall()
    for row in attendance:
        total = row["total"] or 0
        row["percent"] = round((row["attended"] or 0) * 100 / total) if total else 0
    cur.execute("""SELECT f.*, s.roll_no, s.name,
                   f.total_amount - f.paid_amount AS balance
                   FROM fees f JOIN students s ON f.student_id = s.id ORDER BY s.roll_no""")
    fee_list = cur.fetchall()
    collected = 0
    for row in fee_list:
        collected += row["paid_amount"]
    cur.close()
    db.close()
    return render_template("reports.html", students=student_list, attendance=attendance,
                           fees=fee_list, collected=collected)


# ---------------- settings ----------------
@app.route("/settings", methods=["GET", "POST"])
@login_required(["admin"])
def settings():
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == "POST":
        cur.execute("UPDATE settings SET college_name=%s, academic_year=%s WHERE id=1",
                    (request.form["college_name"], request.form["academic_year"]))
        db.commit()
        flash("Settings saved")
    cur.execute("SELECT * FROM settings LIMIT 1")
    row = cur.fetchone()
    cur.close()
    db.close()
    return render_template("settings.html", row=row)


@app.route("/settings/password", methods=["POST"])
@login_required(["admin"])
def change_password():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM users WHERE id=%s", (session["user_id"],))
    user = cur.fetchone()
    if check_password_hash(user["password"], request.form["old_password"]):
        cur.execute("UPDATE users SET password=%s WHERE id=%s",
                    (generate_password_hash(request.form["new_password"]), session["user_id"]))
        db.commit()
        flash("Password changed")
    else:
        flash("Old password is wrong")
    cur.close()
    db.close()
    return redirect(url_for("settings"))


# ---------------- profile ----------------
@app.route("/profile", methods=["GET", "POST"])
@login_required()
def profile():
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == "POST":
        f = request.form
        cur.execute("UPDATE users SET name=%s, email=%s, phone=%s WHERE id=%s",
                    (f["name"], f["email"], f["phone"], session["user_id"]))
        if f["password"]:
            cur.execute("UPDATE users SET password=%s WHERE id=%s",
                        (generate_password_hash(f["password"]), session["user_id"]))
        # keep the linked student/faculty record in sync
        if session["role"] == "student":
            cur.execute("UPDATE students SET name=%s, email=%s, phone=%s WHERE user_id=%s",
                        (f["name"], f["email"], f["phone"], session["user_id"]))
        if session["role"] == "faculty":
            cur.execute("UPDATE faculty SET name=%s, email=%s, phone=%s WHERE user_id=%s",
                        (f["name"], f["email"], f["phone"], session["user_id"]))
        db.commit()
        session["name"] = f["name"]
        flash("Profile updated")
        cur.close()
        db.close()
        return redirect(url_for("profile"))
    cur.execute("SELECT * FROM users WHERE id=%s", (session["user_id"],))
    user = cur.fetchone()
    cur.close()
    db.close()
    return render_template("profile.html", user=user)


if __name__ == "__main__":
    app.run(debug=True)
