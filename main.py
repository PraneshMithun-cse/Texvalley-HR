"""
Texvalley-HR — QR-Based Employee Attendance Management System
Main application entry point.
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from database.db_manager import DatabaseManager
from ui.main_window import MainWindow
from ui.styles import get_stylesheet


def main():
    """Launch the Texvalley-HR application."""
    # Enable High DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("Texvalley-HR")
    app.setOrganizationName("AttendancePro")

    # Set default font — use Inter if available, fallback to system sans-serif
    for font_name in ["Inter", "SF Pro Display", "Helvetica Neue", "Roboto", "Arial"]:
        font = QFont(font_name, 10)
        if font.exactMatch() or font_name == "Arial":
            break
    font.setStyleHint(QFont.SansSerif)
    app.setFont(font)

    # Apply global stylesheet
    app.setStyleSheet(get_stylesheet())

    # Initialize database
    db = DatabaseManager()

    # Create and show main window
    window = MainWindow(db)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
