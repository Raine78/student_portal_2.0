from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps

app = Flask(__name__)
app.secret_key = "supersecretkey"  # Required for sessions

# ----------------- HARD-CODED USERS -----------------
# username: {password, role}
users = {
    "admin1": {"password": "admin123", "role": "admin"},
    "lecturer1": {"password": "lecturer123", "role": "lecturer"},
    "student1": {"password": "student123", "role": "student"}
}

# ----------------- DECORATORS -----------------
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "username" not in session:
            flash("You need to login first", "error")
            return redirect(url_for("index"))
        return f(*args, **kwargs)
    return decorated_function

def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if session.get("role") != role:
                flash("Access denied", "error")
                # Fallback to login if role is missing
                if not session.get("role"):
                    return redirect(url_for("index"))
                return redirect(url_for(f"{session.get('role')}_dashboard"))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# ----------------- ROUTES -----------------

# Login page
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        role = request.form["role"]

        user = users.get(username)
        if user and user["password"] == password and user["role"] == role:
            session["username"] = username
            session["role"] = role
            flash(f"Welcome {username}!", "success")
            return redirect(url_for(f"{role}_dashboard"))
        else:
            flash("Invalid credentials or role", "error")
            return redirect(url_for("index"))
    return render_template("index.html")

# ----------------- DASHBOARDS -----------------
@app.route("/admin")
@login_required
@role_required("admin")
def admin_dashboard():
    return render_template("admin.html", username=session["username"], role=session["role"])

@app.route("/lecturer")
@login_required
@role_required("lecturer")
def lecturer_dashboard():
    return render_template("lecturer.html", username=session["username"], role=session["role"])

@app.route("/student")
@login_required
@role_required("student")
def student_dashboard():
    return render_template("student.html", username=session["username"], role=session["role"])

# ----------------- MANAGE USERS (Admin) -----------------
@app.route("/manageusers")
@login_required
@role_required("admin")
def manage_users():
    return render_template("manageusers.html", username=session["username"], role=session["role"])

# ----------------- MODULES (All users) -----------------
@app.route("/modules")
@login_required
def modules_page():
    return render_template("modules.html", username=session["username"], role=session["role"])

# ----------------- NEW REGISTRATION (Student) -----------------
@app.route("/newregistration", methods=["GET", "POST"])
@login_required
@role_required("student")
def new_registration():
    if request.method == "POST":
        module = request.form["module"]
        flash(f"Module {module} registered successfully!", "success")
        return redirect(url_for("new_registration"))
    return render_template("newregistration.html", username=session["username"], role=session["role"])

# ----------------- RESULTS (Student & Lecturer) -----------------
@app.route("/results")
@login_required
def results_page():
    return render_template("results.html", username=session["username"], role=session["role"])

# ----------------- UPLOAD MARKS (Lecturer) -----------------
@app.route("/uploadmarks", methods=["GET", "POST"])
@login_required
@role_required("lecturer")
def upload_marks():
    if request.method == "POST":
        student = request.form["student"]
        module = request.form["module"]
        marks = request.form["marks"]
        flash(f"Marks {marks} uploaded for {student} ({module})", "success")
        return redirect(url_for("upload_marks"))
    return render_template("uploadmarks.html", username=session["username"], role=session["role"])

# ----------------- LOGOUT -----------------
@app.route("/logout")
@login_required
def logout():
    session.clear()
    flash("Logged out successfully", "success")
    return redirect(url_for("index"))

# ----------------- RUN APP -----------------
if __name__ == "__main__":
    app.run(debug=True)
