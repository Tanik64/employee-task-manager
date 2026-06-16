from flask import Flask, render_template, request, redirect
import sqlite3
import os

app = Flask(__name__)

# Database path (works locally and on PythonAnywhere)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE = os.path.join(
    BASE_DIR,
    "employee_tasks.db"
)


def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# ======================================
# DASHBOARD + EMPLOYEES
# ======================================

@app.route("/")
def home():

    search = request.args.get("search", "")

    conn = get_connection()

    employees = conn.execute("""
        SELECT *
        FROM employees
        WHERE name LIKE ?
        ORDER BY id DESC
    """, (f"%{search}%",)).fetchall()

    employee_count = conn.execute(
        "SELECT COUNT(*) FROM employees"
    ).fetchone()[0]

    project_count = conn.execute(
        "SELECT COUNT(*) FROM projects"
    ).fetchone()[0]

    task_count = conn.execute(
        "SELECT COUNT(*) FROM tasks"
    ).fetchone()[0]

    completed_count = conn.execute("""
        SELECT COUNT(*)
        FROM tasks
        WHERE status='Completed'
    """).fetchone()[0]

    pending_count = conn.execute("""
        SELECT COUNT(*)
        FROM tasks
        WHERE status='Pending'
    """).fetchone()[0]

    conn.close()

    return render_template(
        "employees.html",
        employees=employees,
        employee_count=employee_count,
        project_count=project_count,
        task_count=task_count,
        completed_count=completed_count,
        pending_count=pending_count,
        search=search
    )


# ======================================
# EMPLOYEE CRUD
# ======================================

@app.route("/employee/add", methods=["POST"])
def add_employee():

    conn = get_connection()

    conn.execute("""
        INSERT INTO employees
        (name,email,department,position)
        VALUES(?,?,?,?)
    """,
    (
        request.form["name"],
        request.form["email"],
        request.form["department"],
        request.form["position"]
    ))

    conn.commit()
    conn.close()

    return redirect("/")


@app.route("/employee/edit/<int:id>", methods=["POST"])
def edit_employee(id):

    conn = get_connection()

    conn.execute("""
        UPDATE employees
        SET
            name=?,
            email=?,
            department=?,
            position=?
        WHERE id=?
    """,
    (
        request.form["name"],
        request.form["email"],
        request.form["department"],
        request.form["position"],
        id
    ))

    conn.commit()
    conn.close()

    return redirect("/")


@app.route("/employee/delete/<int:id>")
def delete_employee(id):

    conn = get_connection()

    conn.execute(
        "DELETE FROM employees WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/")


# ======================================
# EMPLOYEE DETAILS
# ======================================

@app.route("/employee/<int:id>")
def employee_details(id):

    conn = get_connection()

    employee = conn.execute("""
        SELECT *
        FROM employees
        WHERE id=?
    """, (id,)).fetchone()

    if employee is None:
        conn.close()
        return "Employee not found"

    tasks = conn.execute("""
        SELECT
            tasks.title,
            tasks.status,
            projects.name AS project_name

        FROM tasks

        LEFT JOIN projects
        ON tasks.project_id = projects.id

        WHERE tasks.employee_id=?
    """, (id,)).fetchall()

    conn.close()

    return render_template(
        "employee_details.html",
        employee=employee,
        tasks=tasks
    )


# ======================================
# PROJECTS
# ======================================

@app.route("/projects")
def projects():

    conn = get_connection()

    projects = conn.execute("""
        SELECT *
        FROM projects
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template(
        "projects.html",
        projects=projects
    )


@app.route("/project/add", methods=["POST"])
def add_project():

    conn = get_connection()

    conn.execute("""
        INSERT INTO projects
        (name,description,start_date,end_date)
        VALUES(?,?,?,?)
    """,
    (
        request.form["name"],
        request.form["description"],
        request.form["start_date"],
        request.form["end_date"]
    ))

    conn.commit()
    conn.close()

    return redirect("/projects")


@app.route("/project/edit/<int:id>", methods=["POST"])
def edit_project(id):

    conn = get_connection()

    conn.execute("""
        UPDATE projects
        SET
            name=?,
            description=?,
            start_date=?,
            end_date=?
        WHERE id=?
    """,
    (
        request.form["name"],
        request.form["description"],
        request.form["start_date"],
        request.form["end_date"],
        id
    ))

    conn.commit()
    conn.close()

    return redirect("/projects")


@app.route("/project/delete/<int:id>")
def delete_project(id):

    conn = get_connection()

    conn.execute(
        "DELETE FROM projects WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/projects")


# ======================================
# PROJECT DETAILS
# ======================================

@app.route("/project/<int:id>")
def project_details(id):

    conn = get_connection()

    project = conn.execute("""
        SELECT *
        FROM projects
        WHERE id=?
    """, (id,)).fetchone()

    if project is None:
        conn.close()
        return "Project not found"

    tasks = conn.execute("""
        SELECT
            tasks.title,
            tasks.status,
            employees.name AS employee_name

        FROM tasks

        LEFT JOIN employees
        ON tasks.employee_id = employees.id

        WHERE tasks.project_id=?
    """, (id,)).fetchall()

    conn.close()

    return render_template(
        "project_details.html",
        project=project,
        tasks=tasks
    )


# ======================================
# TASKS
# ======================================

@app.route("/tasks")
def tasks():

    status_filter = request.args.get("status", "")

    conn = get_connection()

    query = """
        SELECT
            tasks.id,
            tasks.title,
            tasks.description,
            employees.name AS employee_name,
            projects.name AS project_name,
            tasks.status

        FROM tasks

        LEFT JOIN employees
        ON tasks.employee_id = employees.id

        LEFT JOIN projects
        ON tasks.project_id = projects.id
    """

    params = []

    if status_filter:
        query += " WHERE tasks.status=? "
        params.append(status_filter)

    query += " ORDER BY tasks.id DESC "

    tasks = conn.execute(
        query,
        params
    ).fetchall()

    employees = conn.execute(
        "SELECT * FROM employees"
    ).fetchall()

    projects = conn.execute(
        "SELECT * FROM projects"
    ).fetchall()

    conn.close()

    return render_template(
        "tasks.html",
        tasks=tasks,
        employees=employees,
        projects=projects,
        status_filter=status_filter
    )


@app.route("/task/add", methods=["POST"])
def add_task():

    conn = get_connection()

    conn.execute("""
        INSERT INTO tasks
        (title,description,employee_id,project_id,status)
        VALUES(?,?,?,?,?)
    """,
    (
        request.form["title"],
        request.form["description"],
        request.form["employee_id"],
        request.form["project_id"],
        request.form["status"]
    ))

    conn.commit()
    conn.close()

    return redirect("/tasks")


@app.route("/task/edit/<int:id>", methods=["POST"])
def edit_task(id):

    conn = get_connection()

    conn.execute("""
        UPDATE tasks
        SET
            title=?,
            description=?,
            status=?
        WHERE id=?
    """,
    (
        request.form["title"],
        request.form["description"],
        request.form["status"],
        id
    ))

    conn.commit()
    conn.close()

    return redirect("/tasks")


@app.route("/task/delete/<int:id>")
def delete_task(id):

    conn = get_connection()

    conn.execute(
        "DELETE FROM tasks WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/tasks")


if __name__ == "__main__":
    app.run(debug=True)