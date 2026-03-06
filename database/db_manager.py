"""
Database Manager for the Attendance Management System.
Handles SQLite connection, schema creation, and all CRUD operations.
"""

import sqlite3
import os
from typing import List, Optional, Tuple
from datetime import datetime, date

from database.models import Employee, Attendance, Shift, Department, User, LeaveEntry


class DatabaseManager:
    """Manages SQLite database connection and operations."""

    def __init__(self, db_path: str = None):
        if db_path is None:
            app_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            db_path = os.path.join(app_dir, "attendance_pro.db")
        self.db_path = db_path
        self.connection = None
        self._connect()
        self._create_tables()
        self._seed_defaults()

    def _connect(self):
        """Establish database connection."""
        self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA journal_mode=WAL")
        self.connection.execute("PRAGMA foreign_keys=ON")
        
        # Automatic Migrations
        try:
            self.connection.execute("ALTER TABLE employees ADD COLUMN title TEXT DEFAULT 'Staff'")
            self.connection.commit()
        except sqlite3.OperationalError:
            pass  # Column likely already exists
            
        try:
            self.connection.execute("ALTER TABLE employees ADD COLUMN valid_until TEXT")
            self.connection.commit()
        except sqlite3.OperationalError:
            pass  # Column likely already exists

    def _create_tables(self):
        """Create all database tables."""
        cursor = self.connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS departments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                emp_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                joining_date TEXT NOT NULL,
                end_date TEXT,
                title TEXT DEFAULT 'Staff',
                valid_until TEXT,
                status TEXT DEFAULT 'Active',
                photo_path TEXT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                emp_id TEXT NOT NULL,
                date TEXT NOT NULL,
                shift_in TEXT,
                shift_out TEXT,
                working_hours REAL DEFAULT 0.0,
                late_minutes INTEGER DEFAULT 0,
                early_leaving_minutes INTEGER DEFAULT 0,
                status TEXT DEFAULT 'Present',
                FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS shifts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                is_default INTEGER DEFAULT 0
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                full_name TEXT,
                role TEXT DEFAULT 'Admin'
            )
        """)

        # Create indexes for performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_attendance_emp_id ON attendance(emp_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_attendance_date ON attendance(date)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_employees_status ON employees(status)")

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS leave_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                leave_date TEXT NOT NULL,
                leave_type TEXT NOT NULL DEFAULT 'Holiday',
                scope TEXT NOT NULL DEFAULT 'All',
                scope_value TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_leave_date ON leave_entries(leave_date)")

        self.connection.commit()

    def _seed_defaults(self):
        """Seed default data if tables are empty."""
        cursor = self.connection.cursor()

        # Default departments
        cursor.execute("SELECT COUNT(*) FROM departments")
        if cursor.fetchone()[0] == 0:
            departments = [
                "Human Resources", "Engineering", "Marketing",
                "Operations", "Finance", "Sales",
                "Customer Support", "Administration"
            ]
            for dept in departments:
                cursor.execute("INSERT INTO departments (name) VALUES (?)", (dept,))

        # Default shift
        cursor.execute("SELECT COUNT(*) FROM shifts")
        if cursor.fetchone()[0] == 0:
            cursor.execute(
                "INSERT INTO shifts (name, start_time, end_time, is_default) VALUES (?, ?, ?, ?)",
                ("General", "09:00", "18:00", 1)
            )

        self.connection.commit()

    # ──────── Employee Operations ────────

    def get_next_emp_id(self) -> str:
        """Generate next employee ID in format EMP-XXXX."""
        cursor = self.connection.cursor()
        cursor.execute("SELECT emp_id FROM employees ORDER BY id DESC LIMIT 1")
        row = cursor.fetchone()
        if row:
            last_num = int(row["emp_id"].split("-")[1])
            return f"EMP-{last_num + 1:04d}"
        return "EMP-0001"

    def add_employee(self, employee: Employee) -> bool:
        """Insert a new employee."""
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                """INSERT INTO employees (emp_id, name, department, joining_date, title, valid_until, status, photo_path)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (employee.emp_id, employee.name, employee.department,
                 employee.joining_date, employee.title, employee.valid_until, 
                 employee.status, employee.photo_path)
            )
            self.connection.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def get_all_employees(self, status_filter: str = None, search: str = "",
                          page: int = 1, per_page: int = 10) -> Tuple[List[Employee], int]:
        """Get employees with optional filtering, search, and pagination."""
        cursor = self.connection.cursor()
        conditions = []
        params = []

        if status_filter:
            conditions.append("status = ?")
            params.append(status_filter)

        if search:
            conditions.append("(name LIKE ? OR emp_id LIKE ? OR department LIKE ?)")
            search_param = f"%{search}%"
            params.extend([search_param, search_param, search_param])

        where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""

        # Total count
        cursor.execute(f"SELECT COUNT(*) FROM employees{where_clause}", params)
        total = cursor.fetchone()[0]

        # Paginated results
        offset = (page - 1) * per_page
        cursor.execute(
            f"SELECT * FROM employees{where_clause} ORDER BY id DESC LIMIT ? OFFSET ?",
            params + [per_page, offset]
        )

        employees = []
        for row in cursor.fetchall():
            row_dict = dict(row)
            employees.append(Employee(
                id=row_dict["id"], emp_id=row_dict["emp_id"], name=row_dict["name"],
                department=row_dict["department"], joining_date=row_dict["joining_date"],
                end_date=row_dict["end_date"], title=row_dict.get("title", "Staff"),
                valid_until=row_dict.get("valid_until"), status=row_dict["status"],
                photo_path=row_dict["photo_path"]
            ))

        return employees, total

    def get_employee_by_emp_id(self, emp_id: str) -> Optional[Employee]:
        """Fetch a single employee by their emp_id."""
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM employees WHERE emp_id = ?", (emp_id,))
        row = cursor.fetchone()
        if row:
            row_dict = dict(row)
            return Employee(
                id=row_dict["id"], emp_id=row_dict["emp_id"], name=row_dict["name"],
                department=row_dict["department"], joining_date=row_dict["joining_date"],
                end_date=row_dict["end_date"], title=row_dict.get("title", "Staff"),
                valid_until=row_dict.get("valid_until"), status=row_dict["status"],
                photo_path=row_dict["photo_path"]
            )
        return None

    def terminate_employee(self, emp_id: str) -> bool:
        """Terminate an employee: set end_date and status."""
        try:
            cursor = self.connection.cursor()
            today = date.today().strftime("%Y-%m-%d")
            cursor.execute(
                "UPDATE employees SET end_date = ?, status = 'Terminated' WHERE emp_id = ?",
                (today, emp_id)
            )
            self.connection.commit()
            return cursor.rowcount > 0
        except Exception:
            return False

    def delete_all_employees(self) -> bool:
        """Delete all employees and reset auto-increment."""
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM attendance")
            cursor.execute("DELETE FROM employees")
            cursor.execute("DELETE FROM sqlite_sequence WHERE name IN ('employees', 'attendance')")
            self.connection.commit()
            return True
        except Exception:
            return False

    def get_employee_count(self, status: str = None) -> int:
        """Get total employee count, optionally filtered by status."""
        cursor = self.connection.cursor()
        if status:
            cursor.execute("SELECT COUNT(*) FROM employees WHERE status = ?", (status,))
        else:
            cursor.execute("SELECT COUNT(*) FROM employees")
        return cursor.fetchone()[0]

    def update_employee_photo(self, emp_id: str, photo_path: str) -> bool:
        """Update employee photo path."""
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "UPDATE employees SET photo_path = ? WHERE emp_id = ?",
                (photo_path, emp_id)
            )
            self.connection.commit()
            return cursor.rowcount > 0
        except Exception:
            return False

    # ──────── Attendance Operations ────────

    def get_attendance_today(self, emp_id: str) -> Optional[Attendance]:
        """Get today's attendance record for an employee."""
        cursor = self.connection.cursor()
        today = date.today().strftime("%Y-%m-%d")
        cursor.execute(
            "SELECT * FROM attendance WHERE emp_id = ? AND date = ?",
            (emp_id, today)
        )
        row = cursor.fetchone()
        if row:
            return Attendance(
                id=row["id"], emp_id=row["emp_id"], date=row["date"],
                shift_in=row["shift_in"], shift_out=row["shift_out"],
                working_hours=row["working_hours"], late_minutes=row["late_minutes"],
                early_leaving_minutes=row["early_leaving_minutes"], status=row["status"]
            )
        return None

    def record_shift_in(self, emp_id: str, time_str: str, late_minutes: int = 0) -> bool:
        """Record shift-in for an employee."""
        try:
            cursor = self.connection.cursor()
            today = date.today().strftime("%Y-%m-%d")
            status = "Late" if late_minutes > 0 else "Present"
            cursor.execute(
                """INSERT INTO attendance (emp_id, date, shift_in, late_minutes, status)
                   VALUES (?, ?, ?, ?, ?)""",
                (emp_id, today, time_str, late_minutes, status)
            )
            self.connection.commit()
            return True
        except Exception:
            return False

    def record_shift_out(self, emp_id: str, time_str: str,
                         working_hours: float, early_leaving: int = 0) -> bool:
        """Record shift-out for an employee."""
        try:
            cursor = self.connection.cursor()
            today = date.today().strftime("%Y-%m-%d")
            cursor.execute(
                """UPDATE attendance SET shift_out = ?, working_hours = ?,
                   early_leaving_minutes = ? WHERE emp_id = ? AND date = ?""",
                (time_str, working_hours, early_leaving, emp_id, today)
            )
            self.connection.commit()
            return cursor.rowcount > 0
        except Exception:
            return False

    def get_todays_attendance(self) -> List[dict]:
        """Get all attendance records for today with employee names."""
        cursor = self.connection.cursor()
        today = date.today().strftime("%Y-%m-%d")
        cursor.execute("""
            SELECT a.*, e.name, e.department
            FROM attendance a
            JOIN employees e ON a.emp_id = e.emp_id
            WHERE a.date = ?
            ORDER BY a.shift_in DESC
        """, (today,))

        results = []
        for row in cursor.fetchall():
            results.append(dict(row))
        return results

    def get_present_today_count(self) -> int:
        """Count employees present today."""
        cursor = self.connection.cursor()
        today = date.today().strftime("%Y-%m-%d")
        cursor.execute(
            "SELECT COUNT(DISTINCT emp_id) FROM attendance WHERE date = ?",
            (today,)
        )
        return cursor.fetchone()[0]

    def get_late_today_count(self) -> int:
        """Count late arrivals today."""
        cursor = self.connection.cursor()
        today = date.today().strftime("%Y-%m-%d")
        cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE date = ? AND late_minutes > 0",
            (today,)
        )
        return cursor.fetchone()[0]

    def get_attendance_by_date_range(self, start_date: str, end_date: str,
                                     emp_id: str = None) -> List[dict]:
        """Get attendance records within a date range."""
        cursor = self.connection.cursor()
        if emp_id:
            cursor.execute("""
                SELECT a.*, e.name, e.department
                FROM attendance a
                JOIN employees e ON a.emp_id = e.emp_id
                WHERE a.date BETWEEN ? AND ? AND a.emp_id = ?
                ORDER BY a.date DESC, a.shift_in DESC
            """, (start_date, end_date, emp_id))
        else:
            cursor.execute("""
                SELECT a.*, e.name, e.department
                FROM attendance a
                JOIN employees e ON a.emp_id = e.emp_id
                WHERE a.date BETWEEN ? AND ?
                ORDER BY a.date DESC, a.shift_in DESC
            """, (start_date, end_date))

        return [dict(row) for row in cursor.fetchall()]

    # ──────── Shift Operations ────────

    def get_default_shift(self) -> Optional[Shift]:
        """Get the default shift configuration."""
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM shifts WHERE is_default = 1")
        row = cursor.fetchone()
        if row:
            return Shift(
                id=row["id"], name=row["name"],
                start_time=row["start_time"], end_time=row["end_time"],
                is_default=bool(row["is_default"])
            )
        return None

    def get_all_shifts(self) -> List[Shift]:
        """Get all shift configurations."""
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM shifts ORDER BY id")
        shifts = []
        for row in cursor.fetchall():
            shifts.append(Shift(
                id=row["id"], name=row["name"],
                start_time=row["start_time"], end_time=row["end_time"],
                is_default=bool(row["is_default"])
            ))
        return shifts

    def update_shift(self, shift: Shift) -> bool:
        """Update a shift configuration."""
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                """UPDATE shifts SET name = ?, start_time = ?, end_time = ?,
                   is_default = ? WHERE id = ?""",
                (shift.name, shift.start_time, shift.end_time,
                 1 if shift.is_default else 0, shift.id)
            )
            self.connection.commit()
            return True
        except Exception:
            return False

    def add_shift(self, shift: Shift) -> bool:
        """Add a new shift."""
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "INSERT INTO shifts (name, start_time, end_time, is_default) VALUES (?, ?, ?, ?)",
                (shift.name, shift.start_time, shift.end_time, 1 if shift.is_default else 0)
            )
            self.connection.commit()
            return True
        except Exception:
            return False

    # ──────── Department Operations ────────

    def get_all_departments(self) -> List[str]:
        """Get all department names."""
        cursor = self.connection.cursor()
        cursor.execute("SELECT name FROM departments ORDER BY name")
        return [row["name"] for row in cursor.fetchall()]

    def add_department(self, name: str) -> bool:
        """Add a new department."""
        try:
            cursor = self.connection.cursor()
            cursor.execute("INSERT INTO departments (name) VALUES (?)", (name,))
            self.connection.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def delete_department(self, name: str) -> bool:
        """Delete a department."""
        try:
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM departments WHERE name = ?", (name,))
            self.connection.commit()
            return cursor.rowcount > 0
        except Exception:
            return False

    # ──────── Utility ────────

    def close(self):
        """Close the database connection."""
        if self.connection:
            self.connection.close()

    # ── Leave Management ──

    def add_leave_entry(self, entry: LeaveEntry) -> bool:
        """Insert a new leave entry."""
        try:
            self.connection.execute(
                """INSERT INTO leave_entries (leave_date, leave_type, scope, scope_value)
                   VALUES (?, ?, ?, ?)""",
                (entry.leave_date, entry.leave_type, entry.scope, entry.scope_value)
            )
            self.connection.commit()
            return True
        except Exception:
            return False

    def get_leave_entries_for_month(self, year: int, month: int) -> list:
        """Get all leave entries for a given month."""
        prefix = f"{year:04d}-{month:02d}"
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT * FROM leave_entries WHERE leave_date LIKE ? ORDER BY leave_date",
            (f"{prefix}%",)
        )
        entries = []
        for row in cursor.fetchall():
            d = dict(row)
            entries.append(LeaveEntry(
                id=d["id"], leave_date=d["leave_date"],
                leave_type=d["leave_type"], scope=d["scope"],
                scope_value=d.get("scope_value", ""),
                created_at=d.get("created_at")
            ))
        return entries

    def get_leave_entries_from_date(self, from_date: str, limit: int = 20) -> list:
        """Get upcoming leave entries from a date onward."""
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT * FROM leave_entries WHERE leave_date >= ? ORDER BY leave_date LIMIT ?",
            (from_date, limit)
        )
        entries = []
        for row in cursor.fetchall():
            d = dict(row)
            entries.append(LeaveEntry(
                id=d["id"], leave_date=d["leave_date"],
                leave_type=d["leave_type"], scope=d["scope"],
                scope_value=d.get("scope_value", ""),
                created_at=d.get("created_at")
            ))
        return entries

    def delete_leave_entry(self, entry_id: int) -> bool:
        """Delete a leave entry by ID."""
        try:
            self.connection.execute("DELETE FROM leave_entries WHERE id = ?", (entry_id,))
            self.connection.commit()
            return True
        except Exception:
            return False

    def is_on_leave(self, emp_id: str, check_date: str) -> str:
        """Check if an employee is on leave for a given date. Returns leave_type or empty string."""
        cursor = self.connection.cursor()
        # Get employee details for scope matching
        emp = self.get_employee_by_emp_id(emp_id)
        if not emp:
            return ""

        cursor.execute(
            "SELECT * FROM leave_entries WHERE leave_date = ?", (check_date,)
        )
        for row in cursor.fetchall():
            d = dict(row)
            scope = d["scope"]
            scope_value = d.get("scope_value", "")
            if scope == "All":
                return d["leave_type"]
            elif scope == "Department" and emp.department == scope_value:
                return d["leave_type"]
            elif scope == "Title" and emp.title == scope_value:
                return d["leave_type"]
            elif scope == "Individual" and emp.emp_id == scope_value:
                return d["leave_type"]
        return ""

    def get_all_titles(self) -> list:
        """Get all unique job titles from employees."""
        cursor = self.connection.cursor()
        cursor.execute("SELECT DISTINCT title FROM employees WHERE status = 'Active' ORDER BY title")
        return [row["title"] for row in cursor.fetchall()]
