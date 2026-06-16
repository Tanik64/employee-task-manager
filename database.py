import sqlite3

conn = sqlite3.connect("employee_tasks.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS employees(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    department TEXT,
    position TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS projects(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    start_date TEXT,
    end_date TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    employee_id INTEGER,
    project_id INTEGER,
    status TEXT DEFAULT 'Pending',

    FOREIGN KEY(employee_id)
    REFERENCES employees(id),

    FOREIGN KEY(project_id)
    REFERENCES projects(id)
)
""")

conn.commit()
conn.close()

print("Database Ready")