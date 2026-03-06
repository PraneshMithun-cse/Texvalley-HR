"""
Attendance Service — business logic for attendance recording.
"""

from datetime import datetime, date
from typing import Optional, Tuple, List

from database.db_manager import DatabaseManager
from database.models import Attendance, Shift


class AttendanceService:
    """Handles attendance recording, shift-in/out, and calculations."""

    def __init__(self, db: DatabaseManager):
        self.db = db

    def process_scan(self, emp_id: str) -> Tuple[str, dict]:
        """
        Process a QR scan. Auto-determine shift-in or shift-out.
        Returns (action, details) where action is 'shift_in', 'shift_out', or 'error'.
        """
        # Check if employee exists and is active
        employee = self.db.get_employee_by_emp_id(emp_id)
        if not employee:
            return "error", {"message": f"Employee {emp_id} not found"}
        if employee.status != "Active":
            return "error", {"message": f"Employee {emp_id} is terminated"}

        # Check today's attendance
        today_str = date.today().strftime("%Y-%m-%d")

        # Check if employee is on admin-assigned leave
        leave_type = self.db.is_on_leave(emp_id, today_str)
        if leave_type:
            return "error", {
                "message": f"{employee.name} is on approved {leave_type} today"
            }

        today_record = self.db.get_attendance_today(emp_id)
        now = datetime.now()
        time_str = now.strftime("%H:%M:%S")

        if today_record is None:
            # No record → Shift In
            shift = self.db.get_default_shift()
            late_minutes = self._calculate_late_minutes(time_str, shift)
            self.db.record_shift_in(emp_id, time_str, late_minutes)

            return "shift_in", {
                "employee": employee,
                "time": time_str,
                "late_minutes": late_minutes,
                "message": f"Shift In recorded at {time_str}"
            }

        elif today_record.shift_out is None:
            # Has shift_in but no shift_out → Shift Out
            # Check if 10 minutes have passed since shift_in
            try:
                t_in = datetime.strptime(today_record.shift_in, "%H:%M:%S")
                t_now = datetime.strptime(time_str, "%H:%M:%S")
                diff_minutes = (t_now - t_in).total_seconds() / 60
                
                if 0 <= diff_minutes < 10:
                    wait_time = int(10 - diff_minutes)
                    return "error", {
                        "message": f"Wait {wait_time} min before shift out"
                    }
            except ValueError:
                pass

            shift = self.db.get_default_shift()
            working_hours = self._calculate_working_hours(
                today_record.shift_in, time_str
            )
            early_leaving = self._calculate_early_leaving(time_str, shift)
            self.db.record_shift_out(emp_id, time_str, working_hours, early_leaving)

            return "shift_out", {
                "employee": employee,
                "time": time_str,
                "working_hours": working_hours,
                "early_leaving_minutes": early_leaving,
                "message": f"Shift Out recorded at {time_str}"
            }

        else:
            return "error", {
                "message": f"Both shifts already recorded for {emp_id} today"
            }

    def _calculate_late_minutes(self, shift_in_time: str, shift: Shift) -> int:
        """Calculate minutes late based on shift start time."""
        if not shift:
            return 0
        try:
            actual = datetime.strptime(shift_in_time, "%H:%M:%S")
            scheduled = datetime.strptime(shift.start_time, "%H:%M")
            diff = (actual - scheduled).total_seconds() / 60
            return max(0, int(diff))
        except ValueError:
            return 0

    def _calculate_early_leaving(self, shift_out_time: str, shift: Shift) -> int:
        """Calculate early leaving minutes based on shift end time."""
        if not shift:
            return 0
        try:
            actual = datetime.strptime(shift_out_time, "%H:%M:%S")
            scheduled = datetime.strptime(shift.end_time, "%H:%M")
            diff = (scheduled - actual).total_seconds() / 60
            return max(0, int(diff))
        except ValueError:
            return 0

    def _calculate_working_hours(self, shift_in: str, shift_out: str) -> float:
        """Calculate working hours between shift in and shift out."""
        try:
            t_in = datetime.strptime(shift_in, "%H:%M:%S")
            t_out = datetime.strptime(shift_out, "%H:%M:%S")
            diff = (t_out - t_in).total_seconds() / 3600
            return round(max(0, diff), 2)
        except ValueError:
            return 0.0

    def is_holiday_today(self) -> str:
        """Check if today is a holiday. Returns leave_type or empty string."""
        today_str = date.today().strftime("%Y-%m-%d")
        cursor = self.db.connection.cursor()
        cursor.execute(
            "SELECT leave_type FROM leave_entries WHERE leave_date = ? AND scope = 'All' LIMIT 1",
            (today_str,)
        )
        row = cursor.fetchone()
        if row:
            return dict(row)["leave_type"]
        return ""

    def get_holiday_dates_in_range(self, start_date: str, end_date: str) -> set:
        """Get all dates that are company-wide holidays in a date range."""
        cursor = self.db.connection.cursor()
        cursor.execute(
            "SELECT DISTINCT leave_date FROM leave_entries WHERE leave_date BETWEEN ? AND ?",
            (start_date, end_date)
        )
        return {dict(row)["leave_date"] for row in cursor.fetchall()}

    def get_today_summary(self) -> dict:
        """Get today's attendance summary for dashboard. Returns zeroed on holidays."""
        holiday = self.is_holiday_today()
        total_active = self.db.get_employee_count("Active")

        if holiday:
            return {
                "total_employees": total_active,
                "present_today": 0,
                "late_arrivals": 0,
                "absent": 0,
                "is_holiday": True,
                "holiday_type": holiday
            }

        present = self.db.get_present_today_count()
        late = self.db.get_late_today_count()
        absent = total_active - present

        return {
            "total_employees": total_active,
            "present_today": present,
            "late_arrivals": late,
            "absent": max(0, absent),
            "is_holiday": False,
            "holiday_type": ""
        }

    def get_today_records(self) -> List[dict]:
        """Get today's attendance records. Returns empty list on holidays."""
        if self.is_holiday_today():
            return []
        return self.db.get_todays_attendance()

    def get_report_data(self, start_date: str, end_date: str,
                        emp_id: str = None) -> List[dict]:
        """Get attendance data for reporting, excluding holiday dates."""
        raw = self.db.get_attendance_by_date_range(start_date, end_date, emp_id)
        holiday_dates = self.get_holiday_dates_in_range(start_date, end_date)
        if not holiday_dates:
            return raw
        # Filter out records that fall on holiday dates
        return [r for r in raw if r.get("date") not in holiday_dates]
