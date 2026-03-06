"""
Data models for the Attendance Management System.
Uses dataclasses for clean, type-hinted data structures.
"""

from dataclasses import dataclass, field
from typing import Optional
from datetime import date, time, datetime


@dataclass
class Employee:
    """Employee data model."""
    id: Optional[int] = None
    emp_id: str = ""
    name: str = ""
    department: str = ""
    joining_date: str = ""
    end_date: Optional[str] = None
    title: str = "Staff"
    valid_until: Optional[str] = None
    status: str = "Active"
    photo_path: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "emp_id": self.emp_id,
            "name": self.name,
            "department": self.department,
            "joining_date": self.joining_date,
            "end_date": self.end_date,
            "title": self.title,
            "valid_until": self.valid_until,
            "status": self.status,
            "photo_path": self.photo_path
        }


@dataclass
class Attendance:
    """Attendance record data model."""
    id: Optional[int] = None
    emp_id: str = ""
    date: str = ""
    shift_in: Optional[str] = None
    shift_out: Optional[str] = None
    working_hours: float = 0.0
    late_minutes: int = 0
    early_leaving_minutes: int = 0
    status: str = "Present"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "emp_id": self.emp_id,
            "date": self.date,
            "shift_in": self.shift_in,
            "shift_out": self.shift_out,
            "working_hours": self.working_hours,
            "late_minutes": self.late_minutes,
            "early_leaving_minutes": self.early_leaving_minutes,
            "status": self.status
        }


@dataclass
class Shift:
    """Shift configuration data model."""
    id: Optional[int] = None
    name: str = "General"
    start_time: str = "09:00"
    end_time: str = "18:00"
    is_default: bool = True

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "is_default": self.is_default
        }


@dataclass
class Department:
    """Department data model."""
    id: Optional[int] = None
    name: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name
        }


@dataclass
class User:
    """System user data model."""
    id: Optional[int] = None
    username: str = ""
    password_hash: str = ""
    full_name: str = ""
    role: str = "Admin"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "username": self.username,
            "full_name": self.full_name,
            "role": self.role
        }


@dataclass
class LeaveEntry:
    """Leave calendar entry data model."""
    id: Optional[int] = None
    leave_date: str = ""
    leave_type: str = "Holiday"  # Holiday, General Leave, Emergency Leave, Maintenance Day
    scope: str = "All"  # All, Department, Title, Individual
    scope_value: str = ""  # e.g. "Engineering", "Manager", "EMP-0001"
    created_at: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "leave_date": self.leave_date,
            "leave_type": self.leave_type,
            "scope": self.scope,
            "scope_value": self.scope_value,
            "created_at": self.created_at
        }
