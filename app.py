from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3, os

app = Flask(__name__)
app.secret_key = "supersecretkey"  # change before production
DB_PATH = "student_portal.db"


# ---------- Database Connection ----------
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ---------- Index = Login ----------
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM Users WHERE username=? AND password=?",
            (username, password)
        ).fetchone()
        conn.close()

        if user:
            session["user_id"] = user["user_id"]
            session["username"] = user["username"]
            session["role"] = user["role"]

            flash(f"Welcome, {user['username']}!", "success")

            if user["role"] == "admin":
                return redirect(url_for("admin_dashboard"))
            elif user["role"] == "lecturer":
                return redirect(url_for("lecturer_dashboard"))
            elif user["role"] == "student":
                return redirect(url_for("student_dashboard"))
            else:
                flash("Unknown role detected!", "danger")
        else:
            flash("Invalid username or password.", "danger")

    return render_template("index.html")  # now your login page


# ---------- Logout ----------
@app.route("/logout")
def logout():
    session.clear()
    flash("You’ve been logged out.", "info")
    return redirect(url_for("index"))


# ---------- Student Dashboard ----------
@app.route("/student")
def student_dashboard():
    if session.get("role") != "student":
        return redirect(url_for("index"))

    conn = get_db_connection()
    results = conn.execute("""
        SELECT c.course_name, r.marks
        FROM Results r
        JOIN Courses c ON r.course_id = c.course_id
        WHERE r.student_id = ?
    """, (session["user_id"],)).fetchall()
    conn.close()

    results_data = [
        {"course": row["course_name"], "marks": row["marks"],
         "status": "Pass" if row["marks"] >= 50 else "Carry"}
        for row in results
    ]
    return render_template("results.html", results=results_data, username=session["username"])


# ---------- Lecturer Dashboard ----------
@app.route("/lecturer", methods=["GET", "POST"])
def lecturer_dashboard():
    if session.get("role") != "lecturer":
        return redirect(url_for("index"))

    conn = get_db_connection()
    courses = conn.execute("""
        SELECT c.course_id, c.course_name
        FROM Courses c
        JOIN LecturerCourse lc ON lc.course_id = c.course_id
        WHERE lc.lecturer_id = ?
    """, (session["user_id"],)).fetchall()

    if request.method == "POST":
        student_id = request.form["student_id"]
        course_id = request.form["course_id"]
        marks = request.form["marks"]
        conn.execute("""
            INSERT OR REPLACE INTO Results (student_id, course_id, marks)
            VALUES (?, ?, ?)
        """, (student_id, course_id, marks))
        conn.commit()
        flash("Marks updated successfully!", "success")

    conn.close()
    return render_template("upload_marks.html", courses=courses, username=session["username"])


# ---------- Admin Dashboard ----------
@app.route("/admin")
def admin_dashboard():
    if session.get("role") != "admin":
        return redirect(url_for("index"))
    return render_template("admin.html", username=session["username"])


# ---------- Manage Users ----------
@app.route("/admin/users", methods=["GET", "POST"])
def manage_users():
    if session.get("role") != "admin":
        return redirect(url_for("index"))

    conn = get_db_connection()

    if request.method == "POST":
        action = request.form["action"]
        if action == "add":
            conn.execute("INSERT INTO Users (username, password, role) VALUES (?, ?, ?)",
                         (request.form["username"], request.form["password"], request.form["role"]))
            conn.commit()
            flash("User added successfully!", "success")
        elif action == "delete":
            conn.execute("DELETE FROM Users WHERE user_id = ?", (request.form["user_id"],))
            conn.commit()
            flash("User deleted successfully!", "warning")

    users = conn.execute("SELECT * FROM Users").fetchall()
    conn.close()
    return render_template("manage_users.html", users=users, username=session["username"])


# ---------- Manage Modules ----------
@app.route("/admin/modules", methods=["GET", "POST"])
def manage_modules():
    if session.get("role") != "admin":
        return redirect(url_for("index"))

    conn = get_db_connection()

    if request.method == "POST":
        action = request.form["action"]
        if action == "add":
            conn.execute("INSERT INTO Courses (course_name) VALUES (?)", (request.form["course_name"],))
            conn.commit()
            flash("Module added successfully!", "success")
        elif action == "delete":
            conn.execute("DELETE FROM Courses WHERE course_id = ?", (request.form["course_id"],))
            conn.commit()
            flash("Module removed successfully!", "warning")

    courses = conn.execute("SELECT * FROM Courses").fetchall()
    conn.close()
    return render_template("modules.html", courses=courses, username=session["username"])


# ---------- Error Handling ----------
@app.errorhandler(404)
def not_found(e):
    return render_template("index.html", error="Page not found"), 404


if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        print("⚠️ Database file not found. Make sure 'student_portal.db' exists.")
    app.run(debug=True)
