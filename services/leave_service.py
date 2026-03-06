"""
Leave Management Service — business logic for admin leave calendar.
"""

from typing import List, Optional
from database.db_manager import DatabaseManager
from database.models import LeaveEntry


class LeaveService:
    """Handles leave management business logic."""

    def __init__(self, db: DatabaseManager):
        self.db = db

    def add_leave(self, leave_date: str, leave_type: str,
                  scope: str, scope_value: str = "") -> bool:
        """Add a new leave entry."""
        entry = LeaveEntry(
            leave_date=leave_date,
            leave_type=leave_type,
            scope=scope,
            scope_value=scope_value
        )
        return self.db.add_leave_entry(entry)

    def get_month_leaves(self, year: int, month: int) -> List[LeaveEntry]:
        """Get all leave entries for a given month."""
        return self.db.get_leave_entries_for_month(year, month)

    def get_upcoming_leaves(self, from_date: str, limit: int = 20) -> List[LeaveEntry]:
        """Get upcoming leave entries."""
        return self.db.get_leave_entries_from_date(from_date, limit)

    def remove_leave(self, entry_id: int) -> bool:
        """Remove a leave entry."""
        return self.db.delete_leave_entry(entry_id)

    def check_employee_leave(self, emp_id: str, check_date: str) -> str:
        """Check if an employee is on leave. Returns leave_type or empty string."""
        return self.db.is_on_leave(emp_id, check_date)

    def get_departments(self) -> list:
        """Get all department names."""
        return self.db.get_all_departments()

    def get_titles(self) -> list:
        """Get all unique job titles."""
        return self.db.get_all_titles()

    def get_employees(self) -> list:
        """Get all active employees for individual leave assignment."""
        employees, _ = self.db.get_all_employees(status_filter="Active", per_page=9999)
        return employees
