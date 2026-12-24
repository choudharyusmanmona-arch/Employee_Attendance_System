
print("DATABASE PROGRAM STARTED")

import sqlite3
import os

print("SQLite module imported successfully")

DB_NAME = "attendance.db"

connection = sqlite3.connect(DB_NAME)
cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS Employees (
    employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    department TEXT NOT NULL,
    contact TEXT NOT NULL,
    joining_date TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS Attendance (
    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    attendance_date TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('Present', 'Absent', 'Leave')),
    FOREIGN KEY(employee_id) REFERENCES Employees(employee_id)
        ON DELETE CASCADE,
    UNIQUE(employee_id, attendance_date)
)
""")

connection.commit()

print("Database created successfully!")
print("Employees table created!")
print("Attendance table created!")
print("Database location:", os.path.abspath(DB_NAME))

connection.close()

print("DATABASE PROGRAM FINISHED")
