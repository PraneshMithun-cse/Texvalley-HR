"""
Reports Page — generate and export daily/monthly attendance reports.
"""

from datetime import datetime, date, timedelta

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QDateEdit, QComboBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QFrame, QFileDialog, QMessageBox, QTabWidget
)
from PySide6.QtCore import Qt, QDate

from database.db_manager import DatabaseManager
from services.attendance_service import AttendanceService
from services.report_service import ReportService


class ReportsPage(QWidget):
    """Reports page with date filtering and Excel/PDF export."""

    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db
        self.attendance_service = AttendanceService(db)
        self.report_service = ReportService(db)
        self._current_data = []
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(20)

        # ── Header ──
        header = QHBoxLayout()
        title_container = QVBoxLayout()
        title_container.setSpacing(4)

        title = QLabel("Reports")
        title.setObjectName("PageTitle")
        title_container.addWidget(title)

        subtitle = QLabel("Generate daily and monthly attendance reports with export options.")
        subtitle.setObjectName("PageSubtitle")
        title_container.addWidget(subtitle)

        header.addLayout(title_container)
        header.addStretch()
        layout.addLayout(header)

        # ── Filters Card ──
        filter_card = QFrame()
        filter_card.setObjectName("Card")
        filter_layout = QVBoxLayout(filter_card)
        filter_layout.setSpacing(16)

        filter_title = QLabel("REPORT FILTERS")
        filter_title.setObjectName("SectionTitle")
        filter_layout.addWidget(filter_title)

        filters_row = QHBoxLayout()
        filters_row.setSpacing(16)

        # Report type
        type_container = QVBoxLayout()
        type_label = QLabel("Report Type")
        type_label.setObjectName("FieldLabel")
        type_container.addWidget(type_label)
        self.report_type = QComboBox()
        self.report_type.addItems(["Daily Report", "Monthly Report", "Custom Range"])
        self.report_type.currentIndexChanged.connect(self._on_type_change)
        type_container.addWidget(self.report_type)
        filters_row.addLayout(type_container)

        # Start Date
        start_container = QVBoxLayout()
        start_label = QLabel("Start Date")
        start_label.setObjectName("FieldLabel")
        start_container.addWidget(start_label)
        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDate(QDate.currentDate())
        self.start_date.setDisplayFormat("MM/dd/yyyy")
        start_container.addWidget(self.start_date)
        filters_row.addLayout(start_container)

        # End Date
        end_container = QVBoxLayout()
        end_label = QLabel("End Date")
        end_label.setObjectName("FieldLabel")
        end_container.addWidget(end_label)
        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDate(QDate.currentDate())
        self.end_date.setDisplayFormat("MM/dd/yyyy")
        end_container.addWidget(self.end_date)
        filters_row.addLayout(end_container)

        # Department filter
        dept_container = QVBoxLayout()
        dept_label = QLabel("Department")
        dept_label.setObjectName("FieldLabel")
        dept_container.addWidget(dept_label)
        self.dept_filter = QComboBox()
        self.dept_filter.addItem("All Departments")
        departments = self.db.get_all_departments()
        self.dept_filter.addItems(departments)
        dept_container.addWidget(self.dept_filter)
        filters_row.addLayout(dept_container)

        filter_layout.addLayout(filters_row)

        # Buttons
        btn_row = QHBoxLayout()

        generate_btn = QPushButton("Generate Report")
        generate_btn.setObjectName("PrimaryBtn")
        generate_btn.clicked.connect(self._generate_report)
        btn_row.addWidget(generate_btn)

        btn_row.addStretch()

        export_excel_btn = QPushButton("Export to Excel")
        export_excel_btn.setObjectName("SuccessBtn")
        export_excel_btn.clicked.connect(self._export_excel)
        btn_row.addWidget(export_excel_btn)

        export_pdf_btn = QPushButton("Export to PDF")
        export_pdf_btn.setObjectName("DangerBtn")
        export_pdf_btn.clicked.connect(self._export_pdf)
        btn_row.addWidget(export_pdf_btn)

        filter_layout.addLayout(btn_row)
        layout.addWidget(filter_card)

        # ── Results Card ──
        results_card = QFrame()
        results_card.setObjectName("Card")
        results_layout = QVBoxLayout(results_card)
        results_layout.setSpacing(12)

        results_header = QHBoxLayout()
        self.results_title = QLabel("Report Preview")
        self.results_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #0F172A;")
        results_header.addWidget(self.results_title)
        results_header.addStretch()

        self.record_count = QLabel("0 records")
        self.record_count.setStyleSheet("color: #64748B; font-size: 12px;")
        results_header.addWidget(self.record_count)
        results_layout.addLayout(results_header)

        self.report_table = QTableWidget()
        self.report_table.setColumnCount(8)
        self.report_table.setHorizontalHeaderLabels([
            "Employee ID", "Name", "Department", "Date",
            "Shift In", "Shift Out", "Working Hours", "Status"
        ])
        self.report_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.report_table.verticalHeader().setVisible(False)
        self.report_table.setShowGrid(False)
        self.report_table.setMinimumHeight(350)
        results_layout.addWidget(self.report_table)

        layout.addWidget(results_card)

    def _on_type_change(self, index):
        """Update date fields based on report type."""
        today = QDate.currentDate()
        if index == 0:  # Daily
            self.start_date.setDate(today)
            self.end_date.setDate(today)
        elif index == 1:  # Monthly
            self.start_date.setDate(QDate(today.year(), today.month(), 1))
            self.end_date.setDate(today)
        # Custom range: let user pick

    def _generate_report(self):
        """Generate report with current filters."""
        start = self.start_date.date().toString("yyyy-MM-dd")
        end = self.end_date.date().toString("yyyy-MM-dd")

        self._current_data = self.attendance_service.get_report_data(start, end)

        # Filter by department if needed
        dept = self.dept_filter.currentText()
        if dept != "All Departments":
            self._current_data = [
                r for r in self._current_data if r.get("department") == dept
            ]

        self._display_data(self._current_data)

    def _display_data(self, data):
        """Display data in the table."""
        self.report_table.setRowCount(len(data))
        self.record_count.setText(f"{len(data)} records")

        for row, record in enumerate(data):
            items = [
                record.get("emp_id", ""),
                record.get("name", ""),
                record.get("department", ""),
                record.get("date", ""),
                record.get("shift_in", "—"),
                record.get("shift_out", "—"),
                f"{record.get('working_hours', 0):.1f}h",
                record.get("status", "Present")
            ]
            for col, value in enumerate(items):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)

                if col == 7:
                    status = str(value)
                    if status == "Late":
                        item.setForeground(Qt.GlobalColor.darkYellow)
                    elif status == "Present":
                        item.setForeground(Qt.GlobalColor.darkGreen)

                self.report_table.setItem(row, col, item)

    def _export_excel(self):
        """Export current report to Excel."""
        if not self._current_data:
            QMessageBox.warning(self, "No Data", "Please generate a report first.")
            return

        filepath, _ = QFileDialog.getSaveFileName(
            self, "Export to Excel",
            f"attendance_report_{date.today().strftime('%Y%m%d')}.xlsx",
            "Excel Files (*.xlsx)"
        )

        if filepath:
            success = self.report_service.export_to_excel(
                self._current_data, filepath, "Attendance Report"
            )
            if success:
                QMessageBox.information(self, "Success", f"Report exported to:\n{filepath}")
            else:
                QMessageBox.warning(self, "Error", "Failed to export report.")

    def _export_pdf(self):
        """Export current report to PDF."""
        if not self._current_data:
            QMessageBox.warning(self, "No Data", "Please generate a report first.")
            return

        filepath, _ = QFileDialog.getSaveFileName(
            self, "Export to PDF",
            f"attendance_report_{date.today().strftime('%Y%m%d')}.pdf",
            "PDF Files (*.pdf)"
        )

        if filepath:
            success = self.report_service.export_to_pdf(
                self._current_data, filepath, "Attendance Report"
            )
            if success:
                QMessageBox.information(self, "Success", f"Report exported to:\n{filepath}")
            else:
                QMessageBox.warning(self, "Error", "Failed to export report.")
