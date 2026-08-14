import os
import sqlite3
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    jsonify
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)


# =========================================================
# FLASK CONFIGURATION
# =========================================================

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "task4-development-secret-key"
)

DATABASE = "database.db"


# =========================================================
# DATABASE
# =========================================================

def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db


# =========================================================
# LOGIN REQUIRED
# =========================================================

def login_required(f):

    @wraps(f)
    def wrapper(*args, **kwargs):

        if "user" not in session:

            flash(
                "Please login first.",
                "warning"
            )

            return redirect(
                url_for("login")
            )

        return f(*args, **kwargs)

    return wrapper


# =========================================================
# ADMIN REQUIRED
# =========================================================

def admin_required(f):

    @wraps(f)
    def wrapper(*args, **kwargs):

        if "user" not in session:

            flash(
                "Please login first.",
                "warning"
            )

            return redirect(
                url_for("login")
            )

        if session.get("role") != "admin":

            flash(
                "Access denied. Admin privileges required.",
                "danger"
            )

            return redirect(
                url_for("dashboard")
            )

        return f(*args, **kwargs)

    return wrapper


# =========================================================
# API LOGIN REQUIRED
# =========================================================

def api_login_required(f):

    @wraps(f)
    def wrapper(*args, **kwargs):

        if "user" not in session:

            return jsonify({
                "success": False,
                "error": "Authentication required"
            }), 401

        return f(*args, **kwargs)

    return wrapper


# =========================================================
# API ADMIN REQUIRED
# =========================================================

def api_admin_required(f):

    @wraps(f)
    def wrapper(*args, **kwargs):

        if "user" not in session:

            return jsonify({
                "success": False,
                "error": "Authentication required"
            }), 401

        if session.get("role") != "admin":

            return jsonify({
                "success": False,
                "error": "Admin access required"
            }), 403

        return f(*args, **kwargs)

    return wrapper


# =========================================================
# VALIDATE STUDENT DATA
# =========================================================

def validate_student(data):

    if not isinstance(data, dict):

        return "JSON body must be an object."

    name = str(
        data.get("name", "")
    ).strip()

    email = str(
        data.get("email", "")
    ).strip()

    course = str(
        data.get("course", "")
    ).strip()

    if not name:
        return "Name is required."

    if not email:
        return "Email is required."

    if not course:
        return "Course is required."

    if len(name) > 100:
        return "Name must be 100 characters or less."

    if len(email) > 150:
        return "Email must be 150 characters or less."

    if len(course) > 100:
        return "Course must be 100 characters or less."

    if "@" not in email:
        return "Please enter a valid email."

    if "." not in email.split("@")[-1]:
        return "Please enter a valid email."

    return None


# =========================================================
# HOME
# =========================================================

@app.route("/")
def index():

    if "user" in session:

        return redirect(
            url_for("dashboard")
        )

    return redirect(
        url_for("login")
    )


# =========================================================
# REGISTER
# =========================================================

@app.route(
    "/register",
    methods=["GET", "POST"]
)
def register():

    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )

        if not username or not password:

            flash(
                "Username and password are required.",
                "danger"
            )

            return render_template(
                "register.html"
            )

        if len(username) < 3:

            flash(
                "Username must contain at least 3 characters.",
                "danger"
            )

            return render_template(
                "register.html"
            )

        if len(password) < 6:

            flash(
                "Password must contain at least 6 characters.",
                "danger"
            )

            return render_template(
                "register.html"
            )

        db = get_db()

        existing_user = db.execute(
            """
            SELECT id
            FROM users
            WHERE username = ?
            """,
            (username,)
        ).fetchone()

        if existing_user:

            db.close()

            flash(
                "Username already exists.",
                "danger"
            )

            return render_template(
                "register.html"
            )

        hashed_password = generate_password_hash(
            password
        )

        db.execute(
            """
            INSERT INTO users
            (username, password, role)
            VALUES (?, ?, ?)
            """,
            (
                username,
                hashed_password,
                "user"
            )
        )

        db.commit()
        db.close()

        flash(
            "Registration successful. Please login.",
            "success"
        )

        return redirect(
            url_for("login")
        )

    return render_template(
        "register.html"
    )


# =========================================================
# LOGIN
# =========================================================

@app.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )

        db = get_db()

        user = db.execute(
            """
            SELECT *
            FROM users
            WHERE username = ?
            """,
            (username,)
        ).fetchone()

        db.close()

        if user and check_password_hash(
            user["password"],
            password
        ):

            session.clear()

            session["user"] = user["username"]
            session["user_id"] = user["id"]
            session["role"] = user["role"]

            flash(
                "Login successful.",
                "success"
            )

            return redirect(
                url_for("dashboard")
            )

        flash(
            "Invalid username or password.",
            "danger"
        )

    return render_template(
        "login.html"
    )


# =========================================================
# LOGOUT
# =========================================================

@app.route("/logout")
def logout():

    session.clear()

    flash(
        "You have been logged out.",
        "info"
    )

    return redirect(
        url_for("login")
    )


# =========================================================
# DASHBOARD
# =========================================================

@app.route("/dashboard")
@login_required
def dashboard():

    db = get_db()

    student_count = db.execute(
        """
        SELECT COUNT(*) AS total
        FROM students
        """
    ).fetchone()["total"]

    db.close()

    return render_template(
        "dashboard.html",
        student_count=student_count
    )


# =========================================================
# STUDENTS
# =========================================================

@app.route("/students")
@login_required
def students():

    db = get_db()

    students_data = db.execute(
        """
        SELECT *
        FROM students
        ORDER BY id DESC
        """
    ).fetchall()

    db.close()

    return render_template(
        "students.html",
        students=students_data
    )


# =========================================================
# ADMIN DASHBOARD
# =========================================================

@app.route("/admin")
@admin_required
def admin_dashboard():

    db = get_db()

    users = db.execute(
        """
        SELECT id, username, role
        FROM users
        ORDER BY id
        """
    ).fetchall()

    students_data = db.execute(
        """
        SELECT *
        FROM students
        ORDER BY id DESC
        """
    ).fetchall()

    db.close()

    return render_template(
        "admin.html",
        users=users,
        students=students_data
    )


# =========================================================
# ADD STUDENT
# =========================================================

@app.route(
    "/admin/add",
    methods=["GET", "POST"]
)
@admin_required
def add_student():

    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip()

        course = request.form.get(
            "course",
            ""
        ).strip()

        if not name or not email or not course:

            flash(
                "All fields are required.",
                "danger"
            )

            return render_template(
                "add_student.html"
            )

        if "@" not in email:

            flash(
                "Please enter a valid email.",
                "danger"
            )

            return render_template(
                "add_student.html"
            )

        db = get_db()

        db.execute(
            """
            INSERT INTO students
            (name, email, course)
            VALUES (?, ?, ?)
            """,
            (
                name,
                email,
                course
            )
        )

        db.commit()
        db.close()

        flash(
            "Student added successfully.",
            "success"
        )

        return redirect(
            url_for("students")
        )

    return render_template(
        "add_student.html"
    )


# =========================================================
# EDIT STUDENT
# =========================================================

@app.route(
    "/admin/edit/<int:id>",
    methods=["GET", "POST"]
)
@admin_required
def edit_student(id):

    db = get_db()

    student = db.execute(
        """
        SELECT *
        FROM students
        WHERE id = ?
        """,
        (id,)
    ).fetchone()

    if not student:

        db.close()

        flash(
            "Student not found.",
            "danger"
        )

        return redirect(
            url_for("students")
        )

    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip()

        course = request.form.get(
            "course",
            ""
        ).strip()

        if not name or not email or not course:

            db.close()

            flash(
                "All fields are required.",
                "danger"
            )

            return render_template(
                "edit_student.html",
                student=student
            )

        db.execute(
            """
            UPDATE students
            SET name = ?,
                email = ?,
                course = ?
            WHERE id = ?
            """,
            (
                name,
                email,
                course,
                id
            )
        )

        db.commit()
        db.close()

        flash(
            "Student updated successfully.",
            "success"
        )

        return redirect(
            url_for("students")
        )

    db.close()

    return render_template(
        "edit_student.html",
        student=student
    )


# =========================================================
# DELETE STUDENT
# =========================================================

@app.route(
    "/admin/delete/<int:id>",
    methods=["POST"]
)
@admin_required
def delete_student(id):

    db = get_db()

    student = db.execute(
        """
        SELECT id
        FROM students
        WHERE id = ?
        """,
        (id,)
    ).fetchone()

    if not student:

        db.close()

        flash(
            "Student not found.",
            "danger"
        )

        return redirect(
            url_for("students")
        )

    db.execute(
        """
        DELETE FROM students
        WHERE id = ?
        """,
        (id,)
    )

    db.commit()
    db.close()

    flash(
        "Student deleted successfully.",
        "success"
    )

    return redirect(
        url_for("students")
    )


# =========================================================
# API - GET ALL STUDENTS
# =========================================================

@app.route(
    "/api/students",
    methods=["GET"]
)
@api_login_required
def api_get_students():

    db = get_db()

    students_data = db.execute(
        """
        SELECT id, name, email, course
        FROM students
        ORDER BY id DESC
        """
    ).fetchall()

    db.close()

    return jsonify({
        "success": True,
        "count": len(students_data),
        "students": [
            dict(student)
            for student in students_data
        ]
    }), 200


# =========================================================
# API - GET ONE STUDENT
# =========================================================

@app.route(
    "/api/students/<int:id>",
    methods=["GET"]
)
@api_login_required
def api_get_student(id):

    db = get_db()

    student = db.execute(
        """
        SELECT id, name, email, course
        FROM students
        WHERE id = ?
        """,
        (id,)
    ).fetchone()

    db.close()

    if not student:

        return jsonify({
            "success": False,
            "error": "Student not found"
        }), 404

    return jsonify({
        "success": True,
        "student": dict(student)
    }), 200


# =========================================================
# API - POST STUDENT
# =========================================================

@app.route(
    "/api/students",
    methods=["POST"]
)
@api_admin_required
def api_add_student():

    data = request.get_json(
        silent=True
    )

    error = validate_student(data)

    if error:

        return jsonify({
            "success": False,
            "error": error
        }), 400

    db = get_db()

    cursor = db.execute(
        """
        INSERT INTO students
        (name, email, course)
        VALUES (?, ?, ?)
        """,
        (
            str(data["name"]).strip(),
            str(data["email"]).strip(),
            str(data["course"]).strip()
        )
    )

    db.commit()

    student_id = cursor.lastrowid

    db.close()

    return jsonify({
        "success": True,
        "message": "Student added successfully",
        "id": student_id
    }), 201


# =========================================================
# API - PUT STUDENT
# =========================================================

@app.route(
    "/api/students/<int:id>",
    methods=["PUT"]
)
@api_admin_required
def api_update_student(id):

    data = request.get_json(
        silent=True
    )

    error = validate_student(data)

    if error:

        return jsonify({
            "success": False,
            "error": error
        }), 400

    db = get_db()

    existing = db.execute(
        """
        SELECT id
        FROM students
        WHERE id = ?
        """,
        (id,)
    ).fetchone()

    if not existing:

        db.close()

        return jsonify({
            "success": False,
            "error": "Student not found"
        }), 404

    db.execute(
        """
        UPDATE students
        SET name = ?,
            email = ?,
            course = ?
        WHERE id = ?
        """,
        (
            str(data["name"]).strip(),
            str(data["email"]).strip(),
            str(data["course"]).strip(),
            id
        )
    )

    db.commit()
    db.close()

    return jsonify({
        "success": True,
        "message": "Student updated successfully"
    }), 200


# =========================================================
# API - DELETE STUDENT
# =========================================================

@app.route(
    "/api/students/<int:id>",
    methods=["DELETE"]
)
@api_admin_required
def api_delete_student(id):

    db = get_db()

    existing = db.execute(
        """
        SELECT id
        FROM students
        WHERE id = ?
        """,
        (id,)
    ).fetchone()

    if not existing:

        db.close()

        return jsonify({
            "success": False,
            "error": "Student not found"
        }), 404

    db.execute(
        """
        DELETE FROM students
        WHERE id = ?
        """,
        (id,)
    )

    db.commit()
    db.close()

    return jsonify({
        "success": True,
        "message": "Student deleted successfully"
    }), 200


# =========================================================
# API 404
# =========================================================

@app.errorhandler(404)
def not_found(error):

    if request.path.startswith("/api/"):

        return jsonify({
            "success": False,
            "error": "API endpoint not found"
        }), 404

    return "Page not found", 404


# =========================================================
# START SERVER
# =========================================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )