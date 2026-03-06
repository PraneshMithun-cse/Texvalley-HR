"""
Main Window — top-level application window with sidebar + stacked pages.
"""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QStackedWidget
)
from PySide6.QtCore import Qt

from database.db_manager import DatabaseManager
from ui.sidebar import SidebarWidget
from ui.pages.dashboard import DashboardPage
from ui.pages.employees import EmployeesPage
from ui.pages.attendance import AttendancePage
from ui.pages.reports import ReportsPage
from ui.pages.leave_calendar import LeaveCalendarPage
from ui.pages.settings import SettingsPage


class MainWindow(QMainWindow):
    """Main application window with sidebar navigation and stacked pages."""

    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("Texvalley-HR — Employee Attendance Management System")
        self.setMinimumSize(1100, 700)
        self.resize(1400, 850)
        self._setup_ui()

    def _setup_ui(self):
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.sidebar = SidebarWidget()
        self.sidebar.page_changed.connect(self._switch_page)
        main_layout.addWidget(self.sidebar)

        # Stacked pages (no separator — the sidebar border handles it)
        self.stack = QStackedWidget()
        self.stack.setObjectName("PageContainer")

        # Create pages
        self.dashboard_page = DashboardPage(self.db)
        self.employees_page = EmployeesPage(self.db)
        self.attendance_page = AttendancePage(self.db)
        self.reports_page = ReportsPage(self.db)
        self.leave_page = LeaveCalendarPage(self.db)
        self.settings_page = SettingsPage(self.db)

        self.stack.addWidget(self.dashboard_page)   # 0
        self.stack.addWidget(self.employees_page)    # 1
        self.stack.addWidget(self.attendance_page)   # 2
        self.stack.addWidget(self.reports_page)       # 3
        self.stack.addWidget(self.leave_page)         # 4
        self.stack.addWidget(self.settings_page)      # 5

        main_layout.addWidget(self.stack, 1)

    def _switch_page(self, index: int):
        """Switch to the selected page."""
        if 0 <= index < self.stack.count():
            self.stack.setCurrentIndex(index)

    def closeEvent(self, event):
        """Clean up on window close."""
        if hasattr(self.attendance_page, 'scanner_active') and self.attendance_page.scanner_active:
            self.attendance_page._stop_scanner()
        self.db.close()
        super().closeEvent(event)
