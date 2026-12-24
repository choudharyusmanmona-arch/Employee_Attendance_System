
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from pathlib import Path
from datetime import date, datetime

# ================= DATABASE =================

DB_NAME = Path(__file__).resolve().parent / "attendance.db"


def get_connection():
    con = sqlite3.connect(DB_NAME)
    con.execute("PRAGMA foreign_keys = ON")
    return con


def initialize_database():
    con = get_connection()
    cur = con.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS Employees (
            employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            contact TEXT NOT NULL,
            joining_date TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS Attendance (
            attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL,
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL
                CHECK(status IN ('Present', 'Absent', 'Leave')),
            FOREIGN KEY(employee_id)
                REFERENCES Employees(employee_id)
                ON DELETE CASCADE,
            UNIQUE(employee_id, attendance_date)
        )
    """)

    con.commit()
    con.close()


# ================= MAIN APPLICATION =================

class AttendanceSystem:

    def __init__(self, root):
        self.root = root
        self.root.title("Employee Attendance Management System")
        self.root.geometry("1150x720")
        self.root.minsize(950, 600)
        self.root.configure(bg="#eef2f7")

        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.style.configure(
            "Treeview",
            rowheight=27,
            font=("Arial", 10)
        )
        self.style.configure(
            "Treeview.Heading",
            font=("Arial", 10, "bold")
        )
        self.style.configure(
            "TNotebook.Tab",
            font=("Arial", 10, "bold"),
            padding=[12, 8]
        )

        self.employee_map = {}

        self.create_header()
        self.create_tabs()
        self.refresh_all()

    # ================= HEADER =================

    def create_header(self):
        header = tk.Frame(self.root, bg="#17365d", height=75)
        header.pack(fill="x")

        tk.Label(
            header,
            text="EMPLOYEE ATTENDANCE MANAGEMENT SYSTEM",
            font=("Arial", 19, "bold"),
            fg="white",
            bg="#17365d"
        ).pack(pady=20)

    # ================= TABS =================

    def create_tabs(self):
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=12, pady=12)

        self.dashboard_tab = ttk.Frame(self.tabs)
        self.employee_tab = ttk.Frame(self.tabs)
        self.attendance_tab = ttk.Frame(self.tabs)
        self.records_tab = ttk.Frame(self.tabs)
        self.reports_tab = ttk.Frame(self.tabs)

        self.tabs.add(self.dashboard_tab, text="Dashboard")
        self.tabs.add(self.employee_tab, text="Employees")
        self.tabs.add(self.attendance_tab, text="Mark Attendance")
        self.tabs.add(self.records_tab, text="Attendance Records")
        self.tabs.add(self.reports_tab, text="Reports")

        self.create_dashboard()
        self.create_employee_section()
        self.create_attendance_section()
        self.create_records_section()
        self.create_reports_section()

    # ================= DASHBOARD =================

    def create_dashboard(self):
        tab = self.dashboard_tab

        ttk.Label(
            tab,
            text="Dashboard Overview",
            font=("Arial", 19, "bold")
        ).pack(pady=20)

        cards = ttk.Frame(tab)
        cards.pack(fill="x", padx=25, pady=15)

        self.total_label = self.create_card(
            cards, "Total Employees", "0"
        )
        self.present_label = self.create_card(
            cards, "Present Today", "0"
        )
        self.absent_label = self.create_card(
            cards, "Absent Today", "0"
        )
        self.leave_label = self.create_card(
            cards, "On Leave Today", "0"
        )

        ttk.Label(
            tab,
            text="Today's attendance summary",
            font=("Arial", 12, "bold")
        ).pack(pady=20)

        self.dashboard_date = ttk.Label(
            tab, text="", font=("Arial", 11)
        )
        self.dashboard_date.pack()

    def create_card(self, parent, title, value):
        card = tk.Frame(
            parent,
            bg="white",
            highlightbackground="#d1d5db",
            highlightthickness=1
        )
        card.pack(
            side="left", expand=True, fill="both",
            padx=7, pady=5
        )

        tk.Label(
            card,
            text=title,
            bg="white",
            fg="#555555",
            font=("Arial", 10, "bold")
        ).pack(pady=(18, 8))

        label = tk.Label(
            card,
            text=value,
            bg="white",
            fg="#17365d",
            font=("Arial", 25, "bold")
        )
        label.pack(pady=(0, 18))

        return label

    def update_dashboard(self):
        con = get_connection()
        cur = con.cursor()

        cur.execute("SELECT COUNT(*) FROM Employees")
        total = cur.fetchone()[0]

        today = date.today().isoformat()

        counts = {"Present": 0, "Absent": 0, "Leave": 0}

        cur.execute("""
            SELECT status, COUNT(*)
            FROM Attendance
            WHERE attendance_date = ?
            GROUP BY status
        """, (today,))

        for status, count in cur.fetchall():
            counts[status] = count

        con.close()

        self.total_label.config(text=str(total))
        self.present_label.config(text=str(counts["Present"]))
        self.absent_label.config(text=str(counts["Absent"]))
        self.leave_label.config(text=str(counts["Leave"]))

        self.dashboard_date.config(
            text="Date: " + today
        )

    # ================= EMPLOYEE MANAGEMENT =================

    def create_employee_section(self):
        tab = self.employee_tab

        ttk.Label(
            tab,
            text="Employee Management",
            font=("Arial", 17, "bold")
        ).pack(pady=12)

        form = ttk.LabelFrame(
            tab, text="Employee Information", padding=12
        )
        form.pack(fill="x", padx=15, pady=5)

        self.emp_name = tk.StringVar()
        self.emp_department = tk.StringVar()
        self.emp_contact = tk.StringVar()
        self.emp_joining = tk.StringVar(value=date.today().isoformat())

        fields = [
            ("Name", self.emp_name),
            ("Department", self.emp_department),
            ("Contact Number", self.emp_contact),
            ("Joining Date (YYYY-MM-DD)", self.emp_joining)
        ]

        for i, (label, variable) in enumerate(fields):
            row = i // 2
            col = (i % 2) * 2

            ttk.Label(form, text=label).grid(
                row=row, column=col,
                padx=8, pady=8, sticky="w"
            )

            ttk.Entry(
                form, textvariable=variable, width=30
            ).grid(
                row=row, column=col + 1,
                padx=8, pady=8
            )

        buttons = ttk.Frame(tab)
        buttons.pack(pady=8)

        ttk.Button(
            buttons, text="Add Employee",
            command=self.add_employee
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons, text="Update Employee",
            command=self.update_employee
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons, text="Delete Employee",
            command=self.delete_employee
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons, text="Clear Fields",
            command=self.clear_employee_fields
        ).pack(side="left", padx=5)

        search_frame = ttk.Frame(tab)
        search_frame.pack(fill="x", padx=15, pady=8)

        ttk.Label(
            search_frame, text="Search Employee:"
        ).pack(side="left", padx=5)

        self.search_var = tk.StringVar()

        search_entry = ttk.Entry(
            search_frame, textvariable=self.search_var, width=35
        )
        search_entry.pack(side="left", padx=5)

        search_entry.bind(
            "<KeyRelease>",
            lambda event: self.load_employees()
        )

        ttk.Button(
            search_frame, text="Show All",
            command=self.show_all_employees
        ).pack(side="left", padx=5)

        columns = (
            "ID", "Name", "Department", "Contact", "Joining Date"
        )

        self.employee_tree = ttk.Treeview(
            tab, columns=columns, show="headings", height=11
        )

        for col in columns:
            self.employee_tree.heading(col, text=col)
            self.employee_tree.column(col, width=150, anchor="center")

        self.employee_tree.pack(
            fill="both", expand=True, padx=15, pady=8
        )

        self.employee_tree.bind(
            "<<TreeviewSelect>>",
            self.select_employee
        )

    def valid_date(self, value):
        try:
            datetime.strptime(value, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def add_employee(self):
        name = self.emp_name.get().strip()
        department = self.emp_department.get().strip()
        contact = self.emp_contact.get().strip()
        joining = self.emp_joining.get().strip()

        if not all([name, department, contact, joining]):
            messagebox.showwarning(
                "Missing Information",
                "Please fill all employee fields."
            )
            return

        if not self.valid_date(joining):
            messagebox.showerror(
                "Invalid Date",
                "Date format must be YYYY-MM-DD."
            )
            return

        try:
            con = get_connection()
            con.execute("""
                INSERT INTO Employees
                (name, department, contact, joining_date)
                VALUES (?, ?, ?, ?)
            """, (name, department, contact, joining))
            con.commit()
            con.close()

            messagebox.showinfo(
                "Success", "Employee added successfully!"
            )

            self.clear_employee_fields()
            self.refresh_all()

        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    def load_employees(self):
        for item in self.employee_tree.get_children():
            self.employee_tree.delete(item)

        search = self.search_var.get().strip()

        con = get_connection()
        cur = con.cursor()

        cur.execute("""
            SELECT employee_id, name, department,
                   contact, joining_date
            FROM Employees
            WHERE name LIKE ?
               OR department LIKE ?
               OR CAST(employee_id AS TEXT) LIKE ?
            ORDER BY employee_id
        """, (f"%{search}%", f"%{search}%", f"%{search}%"))

        rows = cur.fetchall()
        con.close()

        for row in rows:
            self.employee_tree.insert("", "end", values=row)

    def select_employee(self, event=None):
        selected = self.employee_tree.selection()

        if not selected:
            return

        values = self.employee_tree.item(
            selected[0], "values"
        )

        self.emp_name.set(values[1])
        self.emp_department.set(values[2])
        self.emp_contact.set(values[3])
        self.emp_joining.set(values[4])

    def get_selected_employee_id(self):
        selected = self.employee_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Selection Required",
                "Please select an employee from the table."
            )
            return None

        return int(
            self.employee_tree.item(
                selected[0], "values"
            )[0]
        )

    def update_employee(self):
        employee_id = self.get_selected_employee_id()

        if employee_id is None:
            return

        name = self.emp_name.get().strip()
        department = self.emp_department.get().strip()
        contact = self.emp_contact.get().strip()
        joining = self.emp_joining.get().strip()

        if not all([name, department, contact, joining]):
            messagebox.showwarning(
                "Missing Information",
                "Please fill all employee fields."
            )
            return

        if not self.valid_date(joining):
            messagebox.showerror(
                "Invalid Date",
                "Date format must be YYYY-MM-DD."
            )
            return

        con = get_connection()
        con.execute("""
            UPDATE Employees
            SET name=?, department=?, contact=?, joining_date=?
            WHERE employee_id=?
        """, (name, department, contact, joining, employee_id))

        con.commit()
        con.close()

        messagebox.showinfo(
            "Success", "Employee updated successfully!"
        )

        self.clear_employee_fields()
        self.refresh_all()

    def delete_employee(self):
        employee_id = self.get_selected_employee_id()

        if employee_id is None:
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Delete this employee and all their attendance records?"
        )

        if not confirm:
            return

        con = get_connection()
        con.execute(
            "DELETE FROM Employees WHERE employee_id=?",
            (employee_id,)
        )
        con.commit()
        con.close()

        messagebox.showinfo(
            "Success", "Employee deleted successfully!"
        )

        self.clear_employee_fields()
        self.refresh_all()

    def clear_employee_fields(self):
        self.emp_name.set("")
        self.emp_department.set("")
        self.emp_contact.set("")
        self.emp_joining.set(date.today().isoformat())

        for item in self.employee_tree.selection():
            self.employee_tree.selection_remove(item)

    def show_all_employees(self):
        self.search_var.set("")
        self.load_employees()

    # ================= ATTENDANCE MANAGEMENT =================

    def create_attendance_section(self):
        tab = self.attendance_tab

        ttk.Label(
            tab,
            text="Mark Employee Attendance",
            font=("Arial", 17, "bold")
        ).pack(pady=20)

        form = ttk.LabelFrame(
            tab, text="Attendance Information", padding=20
        )
        form.pack(fill="x", padx=40, pady=15)

        ttk.Label(
            form, text="Select Employee:"
        ).grid(row=0, column=0, padx=10, pady=12, sticky="w")

        self.att_employee = tk.StringVar()

        self.employee_combo = ttk.Combobox(
            form,
            textvariable=self.att_employee,
            state="readonly",
            width=35
        )
        self.employee_combo.grid(
            row=0, column=1, padx=10, pady=12
        )

        ttk.Label(
            form, text="Attendance Date (YYYY-MM-DD):"
        ).grid(row=1, column=0, padx=10, pady=12, sticky="w")

        self.att_date = tk.StringVar(
            value=date.today().isoformat()
        )

        ttk.Entry(
            form, textvariable=self.att_date, width=38
        ).grid(row=1, column=1, padx=10, pady=12)

        ttk.Label(
            form, text="Attendance Status:"
        ).grid(row=2, column=0, padx=10, pady=12, sticky="w")

        self.att_status = tk.StringVar(value="Present")

        ttk.Combobox(
            form,
            textvariable=self.att_status,
            values=["Present", "Absent", "Leave"],
            state="readonly",
            width=35
        ).grid(row=2, column=1, padx=10, pady=12)

        buttons = ttk.Frame(tab)
        buttons.pack(pady=15)

        ttk.Button(
            buttons, text="Mark Attendance",
            command=self.mark_attendance
        ).pack(side="left", padx=8)

        ttk.Button(
            buttons, text="Update Selected Attendance",
            command=self.update_attendance
        ).pack(side="left", padx=8)

        ttk.Button(
            buttons, text="Clear",
            command=self.clear_attendance_fields
        ).pack(side="left", padx=8)

        ttk.Label(
            tab,
            text="Note: One employee can have only one attendance record per day.",
            font=("Arial", 10, "italic")
        ).pack(pady=10)

    def load_employee_combo(self):
        con = get_connection()
        cur = con.cursor()

        cur.execute("""
            SELECT employee_id, name
            FROM Employees ORDER BY name
        """)

        rows = cur.fetchall()
        con.close()

        self.employee_map = {
            f"{row[0]} - {row[1]}": row[0]
            for row in rows
        }

        self.employee_combo["values"] = list(
            self.employee_map.keys()
        )

        if self.att_employee.get() not in self.employee_map:
            self.att_employee.set("")

    def mark_attendance(self):
        selected = self.att_employee.get()

        if selected not in self.employee_map:
            messagebox.showwarning(
                "Missing Employee",
                "Please select an employee."
            )
            return

        attendance_date = self.att_date.get().strip()
        status = self.att_status.get()

        if not self.valid_date(attendance_date):
            messagebox.showerror(
                "Invalid Date",
                "Date format must be YYYY-MM-DD."
            )
            return

        employee_id = self.employee_map[selected]

        try:
            con = get_connection()
            con.execute("""
                INSERT INTO Attendance
                (employee_id, attendance_date, status)
                VALUES (?, ?, ?)
            """, (employee_id, attendance_date, status))

            con.commit()
            con.close()

            messagebox.showinfo(
                "Success", "Attendance marked successfully!"
            )

            self.refresh_all()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Duplicate Attendance",
                "Attendance already exists for this employee on this date."
            )

        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    def update_attendance(self):
        selected = self.records_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Selection Required",
                "Please select a record from Attendance Records first."
            )
            return

        record = self.records_tree.item(
            selected[0], "values"
        )

        attendance_id = record[0]
        selected_employee = self.att_employee.get()

        if selected_employee not in self.employee_map:
            messagebox.showwarning(
                "Missing Employee",
                "Please select an employee."
            )
            return

        attendance_date = self.att_date.get().strip()
        status = self.att_status.get()

        if not self.valid_date(attendance_date):
            messagebox.showerror(
                "Invalid Date",
                "Date format must be YYYY-MM-DD."
            )
            return

        employee_id = self.employee_map[selected_employee]

        try:
            con = get_connection()
            con.execute("""
                UPDATE Attendance
                SET employee_id=?, attendance_date=?, status=?
                WHERE attendance_id=?
            """, (
                employee_id, attendance_date,
                status, attendance_id
            ))

            con.commit()
            con.close()

            messagebox.showinfo(
                "Success", "Attendance updated successfully!"
            )

            self.refresh_all()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Duplicate Attendance",
                "This employee already has attendance for this date."
            )

        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    def clear_attendance_fields(self):
        self.att_employee.set("")
        self.att_date.set(date.today().isoformat())
        self.att_status.set("Present")

    # ================= ATTENDANCE RECORDS =================

    def create_records_section(self):
        tab = self.records_tab

        ttk.Label(
            tab,
            text="Attendance Records",
            font=("Arial", 17, "bold")
        ).pack(pady=15)

        buttons = ttk.Frame(tab)
        buttons.pack(pady=5)

        ttk.Button(
            buttons, text="Refresh Records",
            command=self.load_records
        ).pack(side="left", padx=5)

        ttk.Label(
            buttons,
            text="Select a record to update it in Mark Attendance."
        ).pack(side="left", padx=10)

        columns = (
            "Attendance ID", "Employee ID",
            "Employee Name", "Department",
            "Date", "Status"
        )

        self.records_tree = ttk.Treeview(
            tab, columns=columns,
            show="headings", height=18
        )

        for col in columns:
            self.records_tree.heading(col, text=col)
            self.records_tree.column(
                col, width=155, anchor="center"
            )

        self.records_tree.pack(
            fill="both", expand=True, padx=15, pady=12
        )

        self.records_tree.bind(
            "<<TreeviewSelect>>",
            self.select_attendance_record
        )

    def load_records(self):
        for item in self.records_tree.get_children():
            self.records_tree.delete(item)

        con = get_connection()
        cur = con.cursor()

        cur.execute("""
            SELECT a.attendance_id, e.employee_id,
                   e.name, e.department,
                   a.attendance_date, a.status
            FROM Attendance a
            JOIN Employees e
              ON a.employee_id = e.employee_id
            ORDER BY a.attendance_date DESC,
                     a.attendance_id DESC
        """)

        rows = cur.fetchall()
        con.close()

        for row in rows:
            self.records_tree.insert("", "end", values=row)

    def select_attendance_record(self, event=None):
        selected = self.records_tree.selection()

        if not selected:
            return

        values = self.records_tree.item(
            selected[0], "values"
        )

        employee_id = int(values[1])

        for label, emp_id in self.employee_map.items():
            if emp_id == employee_id:
                self.att_employee.set(label)
                break

        self.att_date.set(values[4])
        self.att_status.set(values[5])

    # ================= REPORTS =================

    def create_reports_section(self):
        tab = self.reports_tab

        ttk.Label(
            tab,
            text="Attendance Reports",
            font=("Arial", 17, "bold")
        ).pack(pady=12)

        form = ttk.LabelFrame(
            tab, text="Report Filters", padding=12
        )
        form.pack(fill="x", padx=15, pady=8)

        ttk.Label(
            form, text="Daily Date (YYYY-MM-DD):"
        ).grid(row=0, column=0, padx=8, pady=8)

        self.report_date = tk.StringVar(
            value=date.today().isoformat()
        )

        ttk.Entry(
            form, textvariable=self.report_date, width=20
        ).grid(row=0, column=1, padx=8)

        ttk.Label(
            form, text="Monthly Period (YYYY-MM):"
        ).grid(row=0, column=2, padx=8)

        self.report_month = tk.StringVar(
            value=date.today().strftime("%Y-%m")
        )

        ttk.Entry(
            form, textvariable=self.report_month, width=15
        ).grid(row=0, column=3, padx=8)

        buttons = ttk.Frame(tab)
        buttons.pack(pady=8)

        ttk.Button(
            buttons, text="Daily Report",
            command=self.daily_report
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons, text="Monthly Report",
            command=self.monthly_report
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons, text="Employee Summary",
            command=self.employee_summary
        ).pack(side="left", padx=5)

        self.report_info = ttk.Label(
            tab, text="Select a report to display results.",
            font=("Arial", 10, "bold")
        )
        self.report_info.pack(pady=8)

        self.report_tree = ttk.Treeview(
            tab, show="headings", height=14
        )
        self.report_tree.pack(
            fill="both", expand=True, padx=15, pady=10
        )

    def display_report(self, columns, rows, info):
        self.report_tree.delete(
            *self.report_tree.get_children()
        )

        self.report_tree["columns"] = columns

        for col in columns:
            self.report_tree.heading(col, text=col)
            self.report_tree.column(
                col, width=145, anchor="center"
            )

        for row in rows:
            self.report_tree.insert("", "end", values=row)

        self.report_info.config(text=info)

    def daily_report(self):
        selected_date = self.report_date.get().strip()

        if not self.valid_date(selected_date):
            messagebox.showerror(
                "Invalid Date",
                "Use YYYY-MM-DD format."
            )
            return

        con = get_connection()
        cur = con.cursor()

        cur.execute("""
            SELECT e.employee_id, e.name,
                   e.department, a.status
            FROM Attendance a
            JOIN Employees e
              ON a.employee_id = e.employee_id
            WHERE a.attendance_date = ?
            ORDER BY e.name
        """, (selected_date,))

        rows = cur.fetchall()

        counts = {"Present": 0, "Absent": 0, "Leave": 0}

        for row in rows:
            counts[row[3]] += 1

        con.close()

        info = (
            f"Daily Report: {selected_date} | "
            f"Present: {counts['Present']} | "
            f"Absent: {counts['Absent']} | "
            f"Leave: {counts['Leave']}"
        )

        self.display_report(
            ("Employee ID", "Name", "Department", "Status"),
            rows, info
        )

    def monthly_report(self):
        month = self.report_month.get().strip()

        try:
            datetime.strptime(month, "%Y-%m")
        except ValueError:
            messagebox.showerror(
                "Invalid Month",
                "Use YYYY-MM format, e.g. 2026-12."
            )
            return

        con = get_connection()
        cur = con.cursor()

        cur.execute("""
            SELECT e.employee_id, e.name, e.department,
                SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END),
                SUM(CASE WHEN a.status='Absent' THEN 1 ELSE 0 END),
                SUM(CASE WHEN a.status='Leave' THEN 1 ELSE 0 END)
            FROM Employees e
            LEFT JOIN Attendance a
              ON e.employee_id = a.employee_id
             AND substr(a.attendance_date, 1, 7) = ?
            GROUP BY e.employee_id
            ORDER BY e.employee_id
        """, (month,))

        rows = cur.fetchall()
        con.close()

        total_present = sum(row[3] for row in rows)
        total_absent = sum(row[4] for row in rows)
        total_leave = sum(row[5] for row in rows)

        info = (
            f"Monthly Report: {month} | "
            f"Present: {total_present} | "
            f"Absent: {total_absent} | "
            f"Leave: {total_leave}"
        )

        self.display_report(
            (
                "Employee ID", "Name", "Department",
                "Present Days", "Absent Days", "Leave Days"
            ),
            rows, info
        )

    def employee_summary(self):
        con = get_connection()
        cur = con.cursor()

        cur.execute("""
            SELECT e.employee_id, e.name, e.department,
                SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END),
                SUM(CASE WHEN a.status='Absent' THEN 1 ELSE 0 END),
                SUM(CASE WHEN a.status='Leave' THEN 1 ELSE 0 END),
                COUNT(a.attendance_id)
            FROM Employees e
            LEFT JOIN Attendance a
              ON e.employee_id = a.employee_id
            GROUP BY e.employee_id
            ORDER BY e.employee_id
        """)

        data = cur.fetchall()
        con.close()

        rows = []

        for row in data:
            present = row[3]
            total = row[6]

            percentage = (
                (present / total) * 100 if total > 0 else 0
            )

            rows.append((
                row[0], row[1], row[2],
                row[3], row[4], row[5],
                f"{percentage:.2f}%"
            ))

        self.display_report(
            (
                "Employee ID", "Name", "Department",
                "Present", "Absent", "Leave",
                "Attendance %"
            ),
            rows,
            "Employee Attendance Summary (based on recorded attendance)"
        )

    # ================= REFRESH ALL =================

    def refresh_all(self):
        self.load_employees()
        self.load_employee_combo()
        self.load_records()
        self.update_dashboard()


# ================= RUN APPLICATION =================

if __name__ == "__main__":
    initialize_database()

    root = tk.Tk()
    app = AttendanceSystem(root)

    root.mainloop()
