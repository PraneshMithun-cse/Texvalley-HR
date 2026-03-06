"""
Leave Calendar Page — Interactive monthly calendar for admin leave management.
"""

import calendar
from datetime import date, datetime

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QGridLayout, QScrollArea, QFrame, QDialog, QComboBox,
    QRadioButton, QButtonGroup, QLineEdit, QMessageBox,
    QSizePolicy, QCompleter
)
from PySide6.QtCore import Qt, Signal, QDate, QTimer
from PySide6.QtGui import QFont, QColor

from database.db_manager import DatabaseManager
from services.leave_service import LeaveService


# ── Leave Type Colors ──
LEAVE_COLORS = {
    "Holiday": "#EF4444",
    "General Leave": "#F59E0B",
    "Emergency Leave": "#3B82F6",
    "Maintenance Day": "#22C55E",
}

LEAVE_TYPES = ["Holiday", "General Leave", "Emergency Leave", "Maintenance Day"]


class ToastNotification(QLabel):
    """Temporary toast notification that auto-hides."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignCenter)
        self.setFixedHeight(44)
        self.setStyleSheet("""
            background-color: #0F172A;
            color: #FFFFFF;
            border-radius: 10px;
            font-size: 13px;
            font-weight: 500;
            padding: 0 24px;
        """)
        self.hide()
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.hide)

    def show_message(self, text: str, duration: int = 3000):
        self.setText(text)
        self.adjustSize()
        self.setMinimumWidth(max(300, self.sizeHint().width() + 48))
        if self.parent():
            pw = self.parent().width()
            self.move((pw - self.width()) // 2, 20)
        self.show()
        self.raise_()
        self._timer.start(duration)


class DayCell(QPushButton):
    """Single day cell in the calendar grid."""

    day_clicked = Signal(int)

    def __init__(self, day: int = 0, parent=None):
        super().__init__(parent)
        self.day = day
        self.leave_entries = []
        self.is_today = False
        self.setFixedSize(120, 80)
        self.setCursor(Qt.PointingHandCursor)
        self.clicked.connect(lambda: self.day_clicked.emit(self.day))
        self._update_style()

    def set_day(self, day: int, is_today: bool = False):
        self.day = day
        self.is_today = is_today
        self.leave_entries = []
        self._update_style()

    def set_leaves(self, entries: list):
        self.leave_entries = entries
        self._update_style()

    def _update_style(self):
        if self.day == 0:
            self.setText("")
            self.setEnabled(False)
            self.setStyleSheet("background: transparent; border: none;")
            return

        self.setEnabled(True)
        # Build label
        label = str(self.day)
        dots = ""
        if self.leave_entries:
            # Show colored dots
            colors = set()
            for e in self.leave_entries:
                colors.add(LEAVE_COLORS.get(e.leave_type, "#94A3B8"))
            dots_html = " ".join(
                f'<span style="color:{c}; font-size:18px;">●</span>' for c in list(colors)[:3]
            )
            dots = f'<br/>{dots_html}'

        today_border = "border: 2px solid #2563EB;" if self.is_today else "border: 1px solid #F1F5F9;"
        today_bg = "#EFF6FF" if self.is_today else "#FFFFFF"
        today_weight = "700" if self.is_today else "500"

        self.setStyleSheet(f"""
            QPushButton {{
                background: {today_bg};
                {today_border}
                border-radius: 10px;
                font-size: 14px;
                font-weight: {today_weight};
                color: #1E293B;
                text-align: left;
                padding: 8px 10px;
            }}
            QPushButton:hover {{
                background: #F8FAFC;
                border: 2px solid #CBD5E1;
            }}
        """)
        self.setText("")
        # Use rich text via a layout trick — just set text for now
        if dots:
            # Simple: day number + indicator
            self.setText(f"{self.day}")
        else:
            self.setText(str(self.day))


class LeaveModal(QDialog):
    """Modal dialog for adding/editing leave entries."""

    def __init__(self, leave_service: LeaveService, selected_date: str,
                 existing_entries: list = None, parent=None):
        super().__init__(parent)
        self.leave_service = leave_service
        self.selected_date = selected_date
        self.existing_entries = existing_entries or []
        self.setWindowTitle("Manage Leave")
        self.setFixedSize(520, 520)
        self.setStyleSheet("""
            QDialog {
                background: #FFFFFF;
                border-radius: 16px;
            }
            QLabel {
                color: #1E293B;
                font-size: 13px;
            }
            QComboBox, QLineEdit {
                background: #F8FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 13px;
                color: #1E293B;
                min-height: 20px;
            }
            QComboBox:focus, QLineEdit:focus {
                border: 2px solid #2563EB;
            }
            QRadioButton {
                font-size: 13px;
                color: #334155;
                spacing: 6px;
            }
            QRadioButton::indicator {
                width: 16px;
                height: 16px;
            }
        """)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(16)

        # Header
        header = QLabel("📅 Leave Management")
        header.setStyleSheet("font-size: 20px; font-weight: 700; color: #0F172A;")
        layout.addWidget(header)

        # Date display
        try:
            dt = datetime.strptime(self.selected_date, "%Y-%m-%d")
            formatted = dt.strftime("%A, %B %d, %Y")
        except Exception:
            formatted = self.selected_date
        date_label = QLabel(f"Date: {formatted}")
        date_label.setStyleSheet("font-size: 14px; font-weight: 600; color: #2563EB;")
        layout.addWidget(date_label)

        # Existing leaves for this date
        if self.existing_entries:
            existing_frame = QFrame()
            existing_frame.setStyleSheet("""
                QFrame {
                    background: #FEF2F2;
                    border: 1px solid #FECACA;
                    border-radius: 10px;
                    padding: 8px;
                }
            """)
            ef_layout = QVBoxLayout(existing_frame)
            ef_layout.setSpacing(6)
            ef_label = QLabel("Existing Leave Entries:")
            ef_label.setStyleSheet("font-weight: 600; color: #991B1B; font-size: 12px;")
            ef_layout.addWidget(ef_label)

            for entry in self.existing_entries:
                row = QHBoxLayout()
                color = LEAVE_COLORS.get(entry.leave_type, "#94A3B8")
                info = QLabel(f'<span style="color:{color};">●</span> {entry.leave_type} — {entry.scope}'
                              + (f': {entry.scope_value}' if entry.scope_value else ''))
                info.setStyleSheet("font-size: 12px; color: #1E293B;")
                row.addWidget(info)
                del_btn = QPushButton("✕")
                del_btn.setFixedSize(28, 28)
                del_btn.setCursor(Qt.PointingHandCursor)
                del_btn.setStyleSheet("""
                    QPushButton {
                        background: #FEE2E2; color: #DC2626;
                        border: none; border-radius: 6px;
                        font-size: 14px; font-weight: 700;
                    }
                    QPushButton:hover { background: #FECACA; }
                """)
                entry_id = entry.id
                del_btn.clicked.connect(lambda checked, eid=entry_id: self._delete_entry(eid))
                row.addWidget(del_btn)
                ef_layout.addLayout(row)
            layout.addWidget(existing_frame)

        # Separator
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color: #F1F5F9;")
        layout.addWidget(line)

        # Add New Leave section
        add_label = QLabel("Add New Leave")
        add_label.setStyleSheet("font-size: 15px; font-weight: 600; color: #0F172A;")
        layout.addWidget(add_label)

        # Leave Type
        type_label = QLabel("Leave Type")
        type_label.setStyleSheet("font-weight: 600; color: #64748B; font-size: 12px;")
        layout.addWidget(type_label)
        self.type_combo = QComboBox()
        self.type_combo.addItems(LEAVE_TYPES)
        layout.addWidget(self.type_combo)

        # Apply To
        scope_label = QLabel("Apply To")
        scope_label.setStyleSheet("font-weight: 600; color: #64748B; font-size: 12px;")
        layout.addWidget(scope_label)

        radio_row = QHBoxLayout()
        self.scope_group = QButtonGroup(self)
        self.radio_all = QRadioButton("All Employees")
        self.radio_dept = QRadioButton("Department")
        self.radio_title = QRadioButton("Job Title")
        self.radio_individual = QRadioButton("Individual")
        self.radio_all.setChecked(True)
        self.scope_group.addButton(self.radio_all, 0)
        self.scope_group.addButton(self.radio_dept, 1)
        self.scope_group.addButton(self.radio_title, 2)
        self.scope_group.addButton(self.radio_individual, 3)
        radio_row.addWidget(self.radio_all)
        radio_row.addWidget(self.radio_dept)
        radio_row.addWidget(self.radio_title)
        radio_row.addWidget(self.radio_individual)
        layout.addLayout(radio_row)

        # Dynamic scope value selector
        self.scope_combo = QComboBox()
        self.scope_combo.hide()
        layout.addWidget(self.scope_combo)

        self.emp_search = QLineEdit()
        self.emp_search.setPlaceholderText("Search employee by name or ID...")
        self.emp_search.hide()
        layout.addWidget(self.emp_search)

        # Connect radio buttons
        self.scope_group.idClicked.connect(self._on_scope_changed)

        # Preload data
        self._departments = self.leave_service.get_departments()
        self._titles = self.leave_service.get_titles()
        self._employees = self.leave_service.get_employees()
        self._emp_map = {}  # name -> emp_id
        emp_names = []
        for emp in self._employees:
            display = f"{emp.name} ({emp.emp_id})"
            emp_names.append(display)
            self._emp_map[display] = emp.emp_id

        self._completer = QCompleter(emp_names, self)
        self._completer.setCaseSensitivity(Qt.CaseInsensitive)
        self._completer.setFilterMode(Qt.MatchContains)
        self.emp_search.setCompleter(self._completer)

        layout.addStretch()

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setMinimumHeight(40)
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background: #F1F5F9; color: #475569;
                border: 1px solid #E2E8F0; border-radius: 10px;
                font-size: 13px; font-weight: 600; padding: 0 24px;
            }
            QPushButton:hover { background: #E2E8F0; }
        """)
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)

        save_btn = QPushButton("Apply Leave")
        save_btn.setMinimumHeight(40)
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.setStyleSheet("""
            QPushButton {
                background: #2563EB; color: #FFFFFF;
                border: none; border-radius: 10px;
                font-size: 13px; font-weight: 600; padding: 0 24px;
            }
            QPushButton:hover { background: #1D4ED8; }
        """)
        save_btn.clicked.connect(self._save)
        btn_row.addWidget(save_btn)

        layout.addLayout(btn_row)

    def _on_scope_changed(self, button_id: int):
        self.scope_combo.hide()
        self.emp_search.hide()
        self.scope_combo.clear()

        if button_id == 1:  # Department
            self.scope_combo.addItems(self._departments)
            self.scope_combo.show()
        elif button_id == 2:  # Title
            self.scope_combo.addItems(self._titles)
            self.scope_combo.show()
        elif button_id == 3:  # Individual
            self.emp_search.show()

    def _save(self):
        leave_type = self.type_combo.currentText()
        scope_id = self.scope_group.checkedId()

        scope = "All"
        scope_value = ""

        if scope_id == 1:
            scope = "Department"
            scope_value = self.scope_combo.currentText()
            if not scope_value:
                QMessageBox.warning(self, "Error", "Please select a department.")
                return
        elif scope_id == 2:
            scope = "Title"
            scope_value = self.scope_combo.currentText()
            if not scope_value:
                QMessageBox.warning(self, "Error", "Please select a job title.")
                return
        elif scope_id == 3:
            scope = "Individual"
            search_text = self.emp_search.text().strip()
            scope_value = self._emp_map.get(search_text, "")
            if not scope_value:
                QMessageBox.warning(self, "Error", "Please select a valid employee.")
                return

        success = self.leave_service.add_leave(
            leave_date=self.selected_date,
            leave_type=leave_type,
            scope=scope,
            scope_value=scope_value
        )

        if success:
            self.accept()
        else:
            QMessageBox.warning(self, "Error", "Failed to save leave entry.")

    def _delete_entry(self, entry_id: int):
        self.leave_service.remove_leave(entry_id)
        self.accept()  # Close and refresh


class LeaveCalendarPage(QWidget):
    """Full leave calendar management page."""

    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db
        self.leave_service = LeaveService(db)
        self.current_year = date.today().year
        self.current_month = date.today().month
        self.day_cells = []
        self._setup_ui()
        self._refresh_calendar()

    def _setup_ui(self):
        outer = QHBoxLayout(self)
        outer.setContentsMargins(24, 24, 24, 24)
        outer.setSpacing(20)

        # ── Left: Calendar Panel ──
        cal_card = QFrame()
        cal_card.setObjectName("CalendarCard")
        cal_card.setStyleSheet("""
            #CalendarCard {
                background: #FFFFFF;
                border: 1px solid #F1F5F9;
                border-radius: 16px;
            }
        """)
        cal_layout = QVBoxLayout(cal_card)
        cal_layout.setContentsMargins(24, 24, 24, 24)
        cal_layout.setSpacing(16)

        # Header Row: Nav + Month/Year
        header_row = QHBoxLayout()

        self.prev_btn = QPushButton("◀")
        self.prev_btn.setFixedSize(36, 36)
        self.prev_btn.setCursor(Qt.PointingHandCursor)
        self.prev_btn.setStyleSheet("""
            QPushButton {
                background: #F8FAFC; border: 1px solid #E2E8F0;
                border-radius: 8px; font-size: 14px; color: #475569;
            }
            QPushButton:hover { background: #E2E8F0; }
        """)
        self.prev_btn.clicked.connect(self._prev_month)
        header_row.addWidget(self.prev_btn)

        self.month_label = QLabel()
        self.month_label.setAlignment(Qt.AlignCenter)
        self.month_label.setStyleSheet("font-size: 20px; font-weight: 700; color: #0F172A;")
        header_row.addWidget(self.month_label, 1)

        self.next_btn = QPushButton("▶")
        self.next_btn.setFixedSize(36, 36)
        self.next_btn.setCursor(Qt.PointingHandCursor)
        self.next_btn.setStyleSheet("""
            QPushButton {
                background: #F8FAFC; border: 1px solid #E2E8F0;
                border-radius: 8px; font-size: 14px; color: #475569;
            }
            QPushButton:hover { background: #E2E8F0; }
        """)
        self.next_btn.clicked.connect(self._next_month)
        header_row.addWidget(self.next_btn)

        today_btn = QPushButton("Today")
        today_btn.setFixedHeight(36)
        today_btn.setCursor(Qt.PointingHandCursor)
        today_btn.setStyleSheet("""
            QPushButton {
                background: #2563EB; color: #FFFFFF;
                border: none; border-radius: 8px;
                font-size: 12px; font-weight: 600;
                padding: 0 16px;
            }
            QPushButton:hover { background: #1D4ED8; }
        """)
        today_btn.clicked.connect(self._go_today)
        header_row.addWidget(today_btn)

        cal_layout.addLayout(header_row)

        # Day-of-week headers
        dow_row = QHBoxLayout()
        dow_row.setSpacing(4)
        for day_name in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]:
            lbl = QLabel(day_name)
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setFixedHeight(30)
            weekend = day_name in ("Sat", "Sun")
            color = "#EF4444" if weekend else "#64748B"
            lbl.setStyleSheet(f"font-size: 12px; font-weight: 600; color: {color};")
            dow_row.addWidget(lbl, 1)
        cal_layout.addLayout(dow_row)

        # Calendar Grid (6 rows x 7 cols)
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(4)
        for row in range(6):
            for col in range(7):
                cell = DayCell()
                cell.day_clicked.connect(self._on_day_clicked)
                self.grid_layout.addWidget(cell, row, col)
                self.day_cells.append(cell)
        cal_layout.addLayout(self.grid_layout)

        # Legend
        legend_row = QHBoxLayout()
        legend_row.setSpacing(16)
        for lt, color in LEAVE_COLORS.items():
            dot = QLabel(f'<span style="color:{color}; font-size:16px;">●</span> {lt}')
            dot.setStyleSheet("font-size: 11px; color: #64748B;")
            legend_row.addWidget(dot)
        legend_row.addStretch()
        cal_layout.addLayout(legend_row)

        outer.addWidget(cal_card, 3)

        # ── Right: Upcoming Leaves Panel ──
        side_card = QFrame()
        side_card.setObjectName("SideCard")
        side_card.setStyleSheet("""
            #SideCard {
                background: #FFFFFF;
                border: 1px solid #F1F5F9;
                border-radius: 16px;
            }
        """)
        side_layout = QVBoxLayout(side_card)
        side_layout.setContentsMargins(20, 20, 20, 20)
        side_layout.setSpacing(12)

        side_header = QLabel("Upcoming Leaves")
        side_header.setStyleSheet("font-size: 16px; font-weight: 700; color: #0F172A;")
        side_layout.addWidget(side_header)

        self.upcoming_scroll = QScrollArea()
        self.upcoming_scroll.setWidgetResizable(True)
        self.upcoming_scroll.setStyleSheet("border: none; background: transparent;")
        self.upcoming_container = QWidget()
        self.upcoming_layout = QVBoxLayout(self.upcoming_container)
        self.upcoming_layout.setContentsMargins(0, 0, 0, 0)
        self.upcoming_layout.setSpacing(8)
        self.upcoming_layout.addStretch()
        self.upcoming_scroll.setWidget(self.upcoming_container)
        side_layout.addWidget(self.upcoming_scroll)

        outer.addWidget(side_card, 1)

        # Toast
        self.toast = ToastNotification(self)

    def _refresh_calendar(self):
        """Redraw all day cells for the current month and refresh upcoming leaves."""
        self.month_label.setText(
            f"{calendar.month_name[self.current_month]} {self.current_year}"
        )

        # Get leave entries for this month
        leaves = self.leave_service.get_month_leaves(self.current_year, self.current_month)
        # Map date -> list of entries
        leave_map = {}
        for entry in leaves:
            day_str = entry.leave_date  # "YYYY-MM-DD"
            leave_map.setdefault(day_str, []).append(entry)

        cal = calendar.Calendar(firstweekday=0)  # Monday start
        month_days = cal.monthdayscalendar(self.current_year, self.current_month)

        today = date.today()
        cell_idx = 0
        for week_idx, week in enumerate(month_days):
            for dow, day in enumerate(week):
                if cell_idx < len(self.day_cells):
                    cell = self.day_cells[cell_idx]
                    is_today = (day == today.day and
                                self.current_month == today.month and
                                self.current_year == today.year)
                    cell.set_day(day, is_today)
                    if day > 0:
                        date_key = f"{self.current_year:04d}-{self.current_month:02d}-{day:02d}"
                        cell.set_leaves(leave_map.get(date_key, []))
                    cell_idx += 1

        # Clear remaining cells
        while cell_idx < len(self.day_cells):
            self.day_cells[cell_idx].set_day(0)
            cell_idx += 1

        self._refresh_upcoming()

    def _refresh_upcoming(self):
        """Refresh the upcoming leaves side panel."""
        # Clear old
        while self.upcoming_layout.count() > 1:
            item = self.upcoming_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        today_str = date.today().strftime("%Y-%m-%d")
        upcoming = self.leave_service.get_upcoming_leaves(today_str, limit=15)

        if not upcoming:
            empty = QLabel("No upcoming leaves")
            empty.setStyleSheet("color: #94A3B8; font-size: 13px; padding: 20px 0;")
            empty.setAlignment(Qt.AlignCenter)
            self.upcoming_layout.insertWidget(0, empty)
            return

        for entry in upcoming:
            card = QFrame()
            card.setStyleSheet("""
                QFrame {
                    background: #F8FAFC;
                    border: 1px solid #F1F5F9;
                    border-radius: 10px;
                    padding: 10px;
                }
                QFrame:hover {
                    border: 1px solid #CBD5E1;
                }
            """)
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(12, 8, 12, 8)
            card_layout.setSpacing(4)

            # Date
            try:
                dt = datetime.strptime(entry.leave_date, "%Y-%m-%d")
                formatted = dt.strftime("%b %d, %Y")
            except Exception:
                formatted = entry.leave_date
            date_label = QLabel(formatted)
            date_label.setStyleSheet("font-size: 13px; font-weight: 600; color: #0F172A;")
            card_layout.addWidget(date_label)

            # Type badge + scope
            color = LEAVE_COLORS.get(entry.leave_type, "#94A3B8")
            scope_text = entry.scope
            if entry.scope_value:
                scope_text += f": {entry.scope_value}"
            info = QLabel(
                f'<span style="color:{color}; font-size:14px;">●</span> '
                f'<b>{entry.leave_type}</b> — {scope_text}'
            )
            info.setStyleSheet("font-size: 12px; color: #475569;")
            info.setWordWrap(True)
            card_layout.addWidget(info)

            self.upcoming_layout.insertWidget(self.upcoming_layout.count() - 1, card)

    def _on_day_clicked(self, day: int):
        if day <= 0:
            return
        date_str = f"{self.current_year:04d}-{self.current_month:02d}-{day:02d}"

        # Get existing leaves for this date
        all_month = self.leave_service.get_month_leaves(self.current_year, self.current_month)
        existing = [e for e in all_month if e.leave_date == date_str]

        modal = LeaveModal(self.leave_service, date_str, existing, self)
        result = modal.exec()

        if result == QDialog.Accepted:
            # Show toast
            scope_id = modal.scope_group.checkedId() if hasattr(modal, 'scope_group') else 0
            leave_type = modal.type_combo.currentText() if hasattr(modal, 'type_combo') else ""
            scope_names = {0: "All Employees", 1: "Department", 2: "Job Title", 3: "Individual"}
            scope_name = scope_names.get(scope_id, "")
            try:
                dt = datetime.strptime(date_str, "%Y-%m-%d")
                date_fmt = dt.strftime("%b %d, %Y")
            except Exception:
                date_fmt = date_str
            self.toast.show_message(
                f"✓ Leave updated for {date_fmt}"
            )
            self._refresh_calendar()

    def _prev_month(self):
        if self.current_month == 1:
            self.current_month = 12
            self.current_year -= 1
        else:
            self.current_month -= 1
        self._refresh_calendar()

    def _next_month(self):
        if self.current_month == 12:
            self.current_month = 1
            self.current_year += 1
        else:
            self.current_month += 1
        self._refresh_calendar()

    def _go_today(self):
        self.current_year = date.today().year
        self.current_month = date.today().month
        self._refresh_calendar()
