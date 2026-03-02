from flask import Flask, request, jsonify, render_template, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = "communityconnect_secret"

# -------------------------
# Database Connection
# -------------------------
def get_db_connection():
    conn = sqlite3.connect('communityconnect.db', timeout=10)
    conn.row_factory = sqlite3.Row
    return conn

# -------------------------
# Initialize Database
# -------------------------
def init_db():
    conn = get_db_connection()

    # Users Table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            skills TEXT,
            location TEXT
        )
    ''')

    # Projects Table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            location TEXT,
            required_skills TEXT
        )
    ''')

    # Applications Table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            project_id INTEGER,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (project_id) REFERENCES projects(id)
        )
    ''')

    # Default Admin
    admin = conn.execute(
        "SELECT * FROM users WHERE email=?",
        ("admin@cc.com",)
    ).fetchone()

    if not admin:
        conn.execute(
            "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
            ("Admin", "admin@cc.com", "admin123", "admin")
        )

    conn.commit()
    conn.close()

init_db()

# -------------------------
# HOME PAGE
# -------------------------
@app.route("/")
def home():
    return render_template("home.html")

# -------------------------
# REGISTER
# -------------------------
@app.route("/register")
def register_page():
    return render_template("register.html")

@app.route("/register_user", methods=["POST"])
def register_user():
    data = request.form
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO users (name, email, password, role, skills, location) VALUES (?, ?, ?, ?, ?, ?)",
        (data["name"], data["email"], data["password"],
         "volunteer", data["skills"], data["location"])
    )
    conn.commit()
    conn.close()
    return redirect(url_for("login_page"))

# -------------------------
# LOGIN
# -------------------------
@app.route("/login")
def login_page():
    return render_template("login.html")

@app.route("/login_user", methods=["POST"])
def login_user():
    email = request.form["email"]
    password = request.form["password"]

    conn = get_db_connection()
    user = conn.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (email, password)
    ).fetchone()
    conn.close()

    if user:
        session["user_id"] = user["id"]
        session["role"] = user["role"]
        session["name"] = user["name"]

        if user["role"] == "admin":
            return redirect(url_for("admin_dashboard"))
        else:
            return redirect(url_for("dashboard"))
    return "Invalid Credentials"

# -------------------------
# VOLUNTEER DASHBOARD (WITH SEARCH)
# -------------------------
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session or session["role"] != "volunteer":
        return redirect(url_for("login_page"))

    location = request.args.get("location")
    skill = request.args.get("skill")

    conn = get_db_connection()

    query = "SELECT * FROM projects WHERE 1=1"
    params = []

    if location:
        query += " AND location LIKE ?"
        params.append(f"%{location}%")

    if skill:
        query += " AND required_skills LIKE ?"
        params.append(f"%{skill}%")

    projects = conn.execute(query, params).fetchall()
    conn.close()

    return render_template("dashboard.html", projects=projects)

@app.route("/apply/<int:project_id>")
def apply(project_id):
    if "user_id" not in session:
        return redirect(url_for("login_page"))

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO applications (user_id, project_id) VALUES (?, ?)",
        (session["user_id"], project_id)
    )
    conn.commit()
    conn.close()

    return redirect(url_for("dashboard"))

# -------------------------
# ADMIN DASHBOARD
# -------------------------
@app.route("/admin/dashboard")
def admin_dashboard():
    if "user_id" not in session or session["role"] != "admin":
        return redirect(url_for("login_page"))

    conn = get_db_connection()
    projects = conn.execute("SELECT * FROM projects").fetchall()
    applications = conn.execute('''
        SELECT users.name AS volunteer_name,
               projects.title AS project_title
        FROM applications
        JOIN users ON applications.user_id = users.id
        JOIN projects ON applications.project_id = projects.id
    ''').fetchall()
    conn.close()

    return render_template("admin_dashboard.html",
                           projects=projects,
                           applications=applications)

@app.route("/add_project", methods=["POST"])
def add_project():
    if session.get("role") != "admin":
        return redirect(url_for("login_page"))

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO projects (title, description, location, required_skills) VALUES (?, ?, ?, ?)",
        (request.form["title"],
         request.form["description"],
         request.form["location"],
         request.form["required_skills"])
    )
    conn.commit()
    conn.close()

    return redirect(url_for("admin_dashboard"))

# -------------------------
# LOGOUT
# -------------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

# -------------------------
# RUN
# -------------------------
if __name__ == "__main__":
    app.run(debug=True)