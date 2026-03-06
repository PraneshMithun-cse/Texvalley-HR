"""
Employee Service — business logic for employee management.
"""

from database.db_manager import DatabaseManager
from database.models import Employee
from typing import List, Tuple, Optional


class EmployeeService:
    """Handles employee business logic."""

    def __init__(self, db: DatabaseManager):
        self.db = db

    def get_next_id(self) -> str:
        """Get next auto-generated employee ID."""
        return self.db.get_next_emp_id()

    def add_employee(self, name: str, department: str,
                     joining_date: str, title: str = "Staff", 
                     valid_until: str = None, photo_path: str = None) -> Tuple[bool, str]:
        """Add a new employee and return (success, emp_id)."""
        emp_id = self.db.get_next_emp_id()
        employee = Employee(
            emp_id=emp_id,
            name=name,
            department=department,
            joining_date=joining_date,
            title=title,
            valid_until=valid_until,
            status="Active",
            photo_path=photo_path
        )
        success = self.db.add_employee(employee)
        return success, emp_id

    def get_employees(self, status_filter: str = None, search: str = "",
                      page: int = 1, per_page: int = 10) -> Tuple[List[Employee], int]:
        """Get paginated employee list."""
        return self.db.get_all_employees(status_filter, search, page, per_page)

    def get_employee(self, emp_id: str) -> Optional[Employee]:
        """Get single employee by ID."""
        return self.db.get_employee_by_emp_id(emp_id)

    def terminate_employee(self, emp_id: str) -> bool:
        """Terminate an employee."""
        return self.db.terminate_employee(emp_id)

    def delete_all_employees(self) -> bool:
        """Delete all employees from the database."""
        return self.db.delete_all_employees()

    def get_total_count(self) -> int:
        """Get total active employee count."""
        return self.db.get_employee_count("Active")

    def get_departments(self) -> List[str]:
        """Get all departments."""
        return self.db.get_all_departments()

    def update_photo(self, emp_id: str, photo_path: str) -> bool:
        """Update employee photo."""
        return self.db.update_employee_photo(emp_id, photo_path)
