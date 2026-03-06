"""
Employee Management Page — the main CRUD page for employees.
Includes add-employee form, QR generation, ID card preview, and employee table.
Matches the reference admin dashboard design exactly.
"""

import os
import io
from datetime import date
import time

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QComboBox, QDateEdit, QTableWidget, QTableWidgetItem, QHeaderView,
    QFrame, QFileDialog, QMessageBox, QSpacerItem, QSizePolicy,
    QAbstractItemView, QScrollArea
)
from PySide6.QtCore import Qt, QDate, QBuffer, QByteArray, QThread, Signal as QSignal, QTimer
from PySide6.QtGui import QPixmap, QImage

from database.db_manager import DatabaseManager
from services.employee_service import EmployeeService
from services.qr_service import QRService


class QRWorker(QThread):
    """Background thread for QR code generation."""
    finished = QSignal(bool, str, bytes)  # success, emp_id, qr_bytes

    def __init__(self, emp_id):
        super().__init__()
        self.emp_id = emp_id
        self._is_cancelled = False

    def run(self):
        # Build in a 3-second delay to make it feel like a process
        # Check for cancellation every 100ms
        for _ in range(30):
            if self._is_cancelled:
                self.finished.emit(False, "", b"")
                return
            time.sleep(0.1)

        # Generate QR code purely in memory (safe for background thread)
        try:
            qr_bytes = QRService.generate_qr_bytes(self.emp_id)
            self.finished.emit(True, self.emp_id, qr_bytes)
        except Exception:
            self.finished.emit(False, "", b"")


class LoadingSpinner(QLabel):
    """Animated loading spinner overlay."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignCenter)
        self.setFixedSize(180, 180)
        self._angle = 0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._rotate)
        self.setStyleSheet("""
            background-color: rgba(248, 249, 252, 0.9);
            border: 2px solid #E8ECF4;
            border-radius: 12px;
            font-size: 13px;
            font-weight: 600;
            color: #2563EB;
        """)
        self.hide()

    def start(self):
        self._angle = 0
        self._timer.start(80)
        self.show()
        self._rotate()

    def stop(self):
        self._timer.stop()
        self.hide()

    def _rotate(self):
        dots = [".", "..", "...", "...."]
        self._angle = (self._angle + 1) % len(dots)
        self.setText(f"Generating{dots[self._angle]}")


class EmployeesPage(QWidget):
    """Employee management page matching the admin dashboard design."""

    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db
        self.employee_service = EmployeeService(db)
        self.current_page = 1
        self.per_page = 10
        self.total_records = 0
        self.current_qr_bytes = None
        self.current_emp_id = ""
        self._setup_ui()
        self._refresh_table()

    def _setup_ui(self):
        # Wrap entire page in a scroll area
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        scroll_content = QWidget()
        layout = QVBoxLayout(scroll_content)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(20)

        # ── Header ──
        header = QHBoxLayout()
        title_container = QVBoxLayout()
        title_container.setSpacing(4)

        title = QLabel("Employee Management")
        title.setObjectName("PageTitle")
        title_container.addWidget(title)

        subtitle = QLabel("Register new staff and manage workforce database.")
        subtitle.setObjectName("PageSubtitle")
        title_container.addWidget(subtitle)

        header.addLayout(title_container)
        header.addStretch()

        export_btn = QPushButton("  Export Data  ")
        export_btn.setObjectName("SecondaryBtn")
        export_btn.setMinimumWidth(120)
        export_btn.clicked.connect(self._export_data)
        header.addWidget(export_btn)

        import_btn = QPushButton("  Bulk Import  ")
        import_btn.setObjectName("PrimaryBtn")
        import_btn.setMinimumWidth(120)
        import_btn.clicked.connect(self._bulk_import)
        header.addWidget(import_btn)

        reset_btn = QPushButton("  Bulk Reset  ")
        reset_btn.setObjectName("DangerBtn")
        reset_btn.setMinimumWidth(120)
        reset_btn.clicked.connect(self._bulk_reset)
        reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #EF4444; 
                color: white; 
                border-radius: 6px; 
                padding: 6px 12px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #DC2626; }
        """)
        header.addWidget(reset_btn)

        layout.addLayout(header)

        # ── Add Employee Form Card ──
        form_card = QFrame()
        form_card.setObjectName("Card")
        form_layout = QVBoxLayout(form_card)
        form_layout.setSpacing(16)

        section_title = QLabel("ADD NEW EMPLOYEE")
        section_title.setObjectName("SectionTitle")
        form_layout.addWidget(section_title)

        # Form + QR Preview row
        form_row = QHBoxLayout()
        form_row.setSpacing(24)

        # Left: Form fields
        fields_container = QWidget()
        fields_layout = QVBoxLayout(fields_container)
        fields_layout.setContentsMargins(0, 0, 0, 0)
        fields_layout.setSpacing(12)

        # Row 1: Name + ID
        row1 = QHBoxLayout()
        row1.setSpacing(16)

        name_container = QVBoxLayout()
        name_label = QLabel("Employee Name")
        name_label.setObjectName("FieldLabel")
        name_container.addWidget(name_label)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. Michael Scott")
        self.name_input.setMinimumHeight(36)
        name_container.addWidget(self.name_input)
        row1.addLayout(name_container)

        id_container = QVBoxLayout()
        id_label = QLabel("Employee ID")
        id_label.setObjectName("FieldLabel")
        id_container.addWidget(id_label)
        self.id_input = QLineEdit()
        self.id_input.setReadOnly(True)
        self.id_input.setPlaceholderText("EMP-0000")
        self.id_input.setMinimumHeight(36)
        self._update_next_id()
        id_container.addWidget(self.id_input)
        row1.addLayout(id_container)

        fields_layout.addLayout(row1)

        # Row 2: Department + Job Title
        row2 = QHBoxLayout()
        row2.setSpacing(16)

        dept_container = QVBoxLayout()
        dept_label = QLabel("Department")
        dept_label.setObjectName("FieldLabel")
        dept_container.addWidget(dept_label)
        self.dept_combo = QComboBox()
        self.dept_combo.setMinimumHeight(36)
        departments = self.employee_service.get_departments()
        self.dept_combo.addItems(departments)
        dept_container.addWidget(self.dept_combo)
        row2.addLayout(dept_container)

        title_container = QVBoxLayout()
        title_label = QLabel("Job Title")
        title_label.setObjectName("FieldLabel")
        title_container.addWidget(title_label)
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("e.g. Software Engineer")
        self.title_input.setMinimumHeight(36)
        title_container.addWidget(self.title_input)
        row2.addLayout(title_container)

        fields_layout.addLayout(row2)

        # Row 3: Joining Date
        row3 = QHBoxLayout()
        row3.setSpacing(16)

        date_container = QVBoxLayout()
        date_label = QLabel("Joining Date")
        date_label.setObjectName("FieldLabel")
        date_container.addWidget(date_label)
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setDisplayFormat("MM/dd/yyyy")
        self.date_input.setMinimumHeight(36)
        date_container.addWidget(self.date_input)
        row3.addLayout(date_container)

        fields_layout.addLayout(row3)

        # Buttons row
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        generate_btn = QPushButton("  Generate QR Code  ")
        generate_btn.setObjectName("PrimaryBtn")
        generate_btn.setMinimumWidth(160)
        generate_btn.setMinimumHeight(38)
        generate_btn.clicked.connect(self._generate_qr)
        btn_row.addWidget(generate_btn)

        clear_btn = QPushButton("  Clear Form  ")
        clear_btn.setObjectName("SecondaryBtn")
        clear_btn.setMinimumWidth(100)
        clear_btn.setMinimumHeight(38)
        clear_btn.clicked.connect(self._clear_form)
        btn_row.addWidget(clear_btn)

        btn_row.addStretch()
        fields_layout.addLayout(btn_row)

        form_row.addWidget(fields_container, 2)

        # Right: QR Preview
        qr_container = QVBoxLayout()
        qr_container.setAlignment(Qt.AlignCenter)

        self.qr_preview = QLabel()
        self.qr_preview.setFixedSize(180, 180)
        self.qr_preview.setAlignment(Qt.AlignCenter)
        self.qr_preview.setStyleSheet("""
            background-color: #F8FAFC;
            border: 2px dashed #D1D5DB;
            border-radius: 12px;
            color: #94A3B8;
            font-size: 12px;
        """)
        self.qr_preview.setText("Preview will appear\nafter generating")
        qr_container.addWidget(self.qr_preview)

        # Loading spinner overlay (sits on top of qr_preview)
        self.loading_spinner = LoadingSpinner(self.qr_preview)
        self.loading_spinner.move(0, 0)

        preview_hint = QLabel("Preview will update after generating")
        preview_hint.setStyleSheet("color: #94A3B8; font-size: 11px; font-style: italic;")
        preview_hint.setAlignment(Qt.AlignCenter)
        qr_container.addWidget(preview_hint)

        self.print_btn = QPushButton("  Print QR / ID Card  ")
        self.print_btn.setObjectName("SecondaryBtn")
        self.print_btn.setMinimumWidth(160)
        self.print_btn.setMinimumHeight(36)
        self.print_btn.setEnabled(False)
        self.print_btn.clicked.connect(self._print_id_card)
        qr_container.addWidget(self.print_btn)

        form_row.addLayout(qr_container)
        form_layout.addLayout(form_row)

        layout.addWidget(form_card)

        # ── Employee Table Card ──
        table_card = QFrame()
        table_card.setObjectName("Card")
        table_layout = QVBoxLayout(table_card)
        table_layout.setSpacing(16)

        # Table header
        table_header = QHBoxLayout()
        table_title = QLabel("Active Employee List")
        table_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #0F172A;")
        table_header.addWidget(table_title)
        table_header.addStretch()

        self.search_input = QLineEdit()
        self.search_input.setObjectName("SearchInput")
        self.search_input.setPlaceholderText("Search employees...")
        self.search_input.setFixedWidth(250)
        self.search_input.setMinimumHeight(36)
        self.search_input.textChanged.connect(self._on_search)
        table_header.addWidget(self.search_input)

        table_layout.addLayout(table_header)

        # Table — 7 columns, last one is Actions with both buttons
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "EMPLOYEE ID", "NAME", "DEPARTMENT",
            "JOINING DATE", "END DATE", "STATUS", "ACTIONS"
        ])

        # Column sizing: stretch main content, fixed for Actions
        header_view = self.table.horizontalHeader()
        header_view.setSectionResizeMode(0, QHeaderView.Interactive)
        header_view.setSectionResizeMode(1, QHeaderView.Stretch)
        header_view.setSectionResizeMode(2, QHeaderView.Stretch)
        header_view.setSectionResizeMode(3, QHeaderView.Interactive)
        header_view.setSectionResizeMode(4, QHeaderView.Interactive)
        header_view.setSectionResizeMode(5, QHeaderView.Interactive)
        header_view.setSectionResizeMode(6, QHeaderView.Fixed)

        self.table.setColumnWidth(0, 110)
        self.table.setColumnWidth(3, 120)
        self.table.setColumnWidth(4, 120)
        self.table.setColumnWidth(5, 90)
        self.table.setColumnWidth(6, 200)

        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setAlternatingRowColors(False)
        self.table.setShowGrid(False)
        self.table.setMinimumHeight(350)
        table_layout.addWidget(self.table)

        # Pagination
        pagination_row = QHBoxLayout()
        self.page_info = QLabel("Showing 0 of 0 employees")
        self.page_info.setStyleSheet("color: #64748B; font-size: 12px;")
        pagination_row.addWidget(self.page_info)
        pagination_row.addStretch()

        self.prev_btn = QPushButton("<")
        self.prev_btn.setObjectName("PageBtn")
        self.prev_btn.setFixedSize(32, 32)
        self.prev_btn.clicked.connect(self._prev_page)
        pagination_row.addWidget(self.prev_btn)

        self.page_buttons_layout = QHBoxLayout()
        self.page_buttons_layout.setSpacing(4)
        pagination_row.addLayout(self.page_buttons_layout)

        self.next_btn = QPushButton(">")
        self.next_btn.setObjectName("PageBtn")
        self.next_btn.setFixedSize(32, 32)
        self.next_btn.clicked.connect(self._next_page)
        pagination_row.addWidget(self.next_btn)

        table_layout.addLayout(pagination_row)
        layout.addWidget(table_card)

        scroll_area.setWidget(scroll_content)
        outer_layout.addWidget(scroll_area)

    def _update_next_id(self):
        """Update the auto-generated Employee ID field."""
        next_id = self.employee_service.get_next_id()
        self.id_input.setText(next_id)
        self.current_emp_id = next_id

    def _generate_qr(self):
        """Generate QR code and add employee to database (threaded)."""
        name = self.name_input.text().strip()
        department = self.dept_combo.currentText()
        joining_date = self.date_input.date().toString("yyyy-MM-dd")
        job_title = self.title_input.text().strip() or "Staff"

        if not name:
            QMessageBox.warning(self, "Validation Error", "Please enter the employee name.")
            return

        # Show loading spinner
        self.loading_spinner.start()

        # Run in background thread
        if hasattr(self, '_qr_worker') and self._qr_worker.isRunning():
            return
            
        # Store current form data in instance variables to use after thread finishes
        self._pending_emp_name = name
        self._pending_emp_dept = department
        self._pending_emp_date = joining_date
        self._pending_emp_title = job_title
        self._pending_emp_id = self.id_input.text().strip()
            
        self._qr_worker = QRWorker(self._pending_emp_id)
        self._qr_worker.finished.connect(self._on_qr_generated)
        self._qr_worker.start()

    def _on_qr_generated(self, success: bool, emp_id: str, qr_bytes: bytes):
        """Handle QR generation completion from background thread."""
        self.loading_spinner.stop()

        if not success or not getattr(self, '_pending_emp_name', None):
            return # Was cancelled or failed

        # Now that thread is done, safely interact with the database in the MAIN thread
        db_success, new_emp_id = self.employee_service.add_employee(
            name=self._pending_emp_name,
            department=self._pending_emp_dept,
            joining_date=self._pending_emp_date,
            title=getattr(self, '_pending_emp_title', 'Staff')
        )

        if not db_success:
            QMessageBox.warning(self, "Error", "Failed to add employee. ID may already exist.")
            return

        self.current_qr_bytes = qr_bytes
        self.current_emp_id = new_emp_id

        pixmap = QPixmap()
        pixmap.loadFromData(QByteArray(qr_bytes))
        self.qr_preview.setPixmap(pixmap.scaled(
            160, 160, Qt.KeepAspectRatio, Qt.SmoothTransformation
        ))
        self.qr_preview.setStyleSheet("""
            background-color: #FFFFFF;
            border: 2px solid #E2E8F0;
            border-radius: 12px;
            padding: 8px;
        """)

        self.print_btn.setEnabled(True)

        QMessageBox.information(
            self, "Employee Added",
            f"Employee {self._pending_emp_name} ({new_emp_id}) has been registered successfully!"
        )

        self._refresh_table()
        self._update_next_id()

    def _clear_form(self):
        """Clear form fields."""
        if hasattr(self, '_qr_worker') and self._qr_worker.isRunning():
            self._qr_worker._is_cancelled = True
            self.loading_spinner.stop()
            
        self.name_input.clear()
        self.title_input.clear()
        self.dept_combo.setCurrentIndex(0)
        self.date_input.setDate(QDate.currentDate())
        self._update_next_id()
        self.qr_preview.setPixmap(QPixmap())
        self.qr_preview.setText("Preview will appear\nafter generating")
        self.qr_preview.setStyleSheet("""
            background-color: #F8FAFC;
            border: 2px dashed #D1D5DB;
            border-radius: 12px;
            color: #94A3B8;
            font-size: 12px;
        """)
        self.print_btn.setEnabled(False)
        self.current_qr_bytes = None
        
        # Reset any pending inserts
        self._pending_emp_name = None
        self._pending_emp_dept = None
        self._pending_emp_date = None
        self._pending_emp_title = None
        self._pending_emp_id = None

    def _print_id_card(self):
        """Generate and save an ID card for the current employee."""
        if not self.current_emp_id:
            return

        employee = self.employee_service.get_employee(self.current_emp_id)
        if not employee:
            return

        card_img = QRService.generate_id_card(
            emp_id=employee.emp_id,
            name=employee.name,
            department=employee.department,
            title=employee.title,
            photo_path=employee.photo_path,
            qr_data=employee.emp_id
        )

        filepath, _ = QFileDialog.getSaveFileName(
            self, "Save ID Card",
            f"IDCard_{employee.emp_id}.png",
            "PNG Image (*.png);;PDF File (*.pdf)"
        )

        if filepath:
            card_img.save(filepath)
            QMessageBox.information(self, "Success", f"ID Card saved to:\n{filepath}")

    def _refresh_table(self):
        """Refresh the employee table."""
        search = self.search_input.text().strip() if hasattr(self, 'search_input') else ""
        employees, total = self.employee_service.get_employees(
            search=search, page=self.current_page, per_page=self.per_page
        )
        self.total_records = total

        self.table.setRowCount(len(employees))

        for row, emp in enumerate(employees):
            # Employee ID (blue text)
            id_item = QTableWidgetItem(emp.emp_id)
            id_item.setForeground(Qt.GlobalColor.blue)
            id_item.setFlags(id_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 0, id_item)

            # Name
            name_item = QTableWidgetItem(emp.name)
            name_item.setFlags(name_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 1, name_item)

            # Department
            dept_item = QTableWidgetItem(emp.department)
            dept_item.setFlags(dept_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 2, dept_item)

            # Joining Date
            jd = emp.joining_date
            try:
                from datetime import datetime
                dt = datetime.strptime(jd, "%Y-%m-%d")
                jd = dt.strftime("%b %d, %Y")
            except (ValueError, TypeError):
                pass
            join_item = QTableWidgetItem(jd)
            join_item.setFlags(join_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 3, join_item)

            # End Date
            end_date = emp.end_date or "—"
            if end_date != "—":
                try:
                    dt = datetime.strptime(end_date, "%Y-%m-%d")
                    end_date = dt.strftime("%b %d, %Y")
                except (ValueError, TypeError):
                    pass
            ed_item = QTableWidgetItem(end_date)
            if emp.end_date:
                ed_item.setForeground(Qt.GlobalColor.red)
            ed_item.setFlags(ed_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 4, ed_item)

            # Status
            status_item = QTableWidgetItem(emp.status)
            status_item.setTextAlignment(Qt.AlignCenter)
            if emp.status == "Active":
                status_item.setForeground(Qt.GlobalColor.darkGreen)
            else:
                status_item.setForeground(Qt.GlobalColor.gray)
            status_item.setFlags(status_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 5, status_item)

            # Actions column — container widget with Print + Terminate side by side
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(4, 4, 4, 4)
            actions_layout.setSpacing(8)

            print_btn = QPushButton("Print")
            print_btn.setStyleSheet("""
                QPushButton {
                    background-color: #FFFFFF;
                    color: #374151;
                    border: 1px solid #D1D5DB;
                    border-radius: 6px;
                    padding: 4px 12px;
                    font-size: 12px;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background-color: #F1F5F9;
                    border-color: #3B82F6;
                    color: #3B82F6;
                }
                QPushButton:disabled {
                    color: #D1D5DB;
                    border-color: #E5E7EB;
                }
            """)
            print_btn.setToolTip("Print ID Card")
            print_btn.setCursor(Qt.PointingHandCursor)
            print_btn.setFixedHeight(28)
            emp_id_for_print = emp.emp_id
            print_btn.clicked.connect(lambda checked, eid=emp_id_for_print: self._print_for_employee(eid))
            if emp.status == "Terminated":
                print_btn.setEnabled(False)
            actions_layout.addWidget(print_btn)

            term_btn = QPushButton("Terminate")
            term_btn.setStyleSheet("""
                QPushButton {
                    background-color: #FFFFFF;
                    color: #EF4444;
                    border: 1px solid #FCA5A5;
                    border-radius: 6px;
                    padding: 4px 12px;
                    font-size: 12px;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background-color: #FEF2F2;
                    border-color: #EF4444;
                }
                QPushButton:disabled {
                    color: #D1D5DB;
                    border-color: #E5E7EB;
                }
            """)
            term_btn.setToolTip("Terminate Employee")
            term_btn.setCursor(Qt.PointingHandCursor)
            term_btn.setFixedHeight(28)
            emp_id_for_term = emp.emp_id
            term_btn.clicked.connect(lambda checked, eid=emp_id_for_term: self._terminate_employee(eid))
            if emp.status == "Terminated":
                term_btn.setEnabled(False)
            actions_layout.addWidget(term_btn)

            self.table.setCellWidget(row, 6, actions_widget)

            # Set row height
            self.table.setRowHeight(row, 55)

        # Update pagination info
        start = (self.current_page - 1) * self.per_page + 1 if total > 0 else 0
        end = min(self.current_page * self.per_page, total)
        self.page_info.setText(f"Showing {start}-{end} of {total} employees")
        self._update_pagination()

    def _update_pagination(self):
        """Update pagination buttons."""
        while self.page_buttons_layout.count():
            item = self.page_buttons_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        total_pages = max(1, (self.total_records + self.per_page - 1) // self.per_page)

        for page in range(1, total_pages + 1):
            btn = QPushButton(str(page))
            if page == self.current_page:
                btn.setObjectName("PageBtnActive")
            else:
                btn.setObjectName("PageBtn")
            btn.setFixedSize(32, 32)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked, p=page: self._go_to_page(p))
            self.page_buttons_layout.addWidget(btn)

        self.prev_btn.setEnabled(self.current_page > 1)
        self.next_btn.setEnabled(self.current_page < total_pages)

    def _prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self._refresh_table()

    def _next_page(self):
        total_pages = max(1, (self.total_records + self.per_page - 1) // self.per_page)
        if self.current_page < total_pages:
            self.current_page += 1
            self._refresh_table()

    def _go_to_page(self, page: int):
        self.current_page = page
        self._refresh_table()

    def _on_search(self, text: str):
        """Handle search input changes."""
        self.current_page = 1
        self._refresh_table()

    def _terminate_employee(self, emp_id: str):
        """Terminate an employee with confirmation."""
        employee = self.employee_service.get_employee(emp_id)
        if not employee:
            return

        reply = QMessageBox.question(
            self, "Confirm Termination",
            f"Are you sure you want to terminate employee:\n\n"
            f"Name: {employee.name}\n"
            f"ID: {employee.emp_id}\n"
            f"Department: {employee.department}\n\n"
            f"This will set the end date to today and mark them as Terminated.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            success = self.employee_service.terminate_employee(emp_id)
            if success:
                QMessageBox.information(self, "Success",
                                         f"Employee {employee.name} has been terminated.")
                self._refresh_table()
            else:
                QMessageBox.warning(self, "Error", "Failed to terminate employee.")

    def _print_for_employee(self, emp_id: str):
        """Print ID card for a specific employee from the table."""
        employee = self.employee_service.get_employee(emp_id)
        if not employee:
            return

        card_img = QRService.generate_id_card(
            emp_id=employee.emp_id,
            name=employee.name,
            department=employee.department,
            title=employee.title,
            photo_path=employee.photo_path,
            qr_data=employee.emp_id
        )

        filepath, _ = QFileDialog.getSaveFileName(
            self, "Save ID Card",
            f"IDCard_{employee.emp_id}.png",
            "PNG Image (*.png)"
        )

        if filepath:
            card_img.save(filepath)
            QMessageBox.information(self, "Success", f"ID Card saved to:\n{filepath}")

    def _export_data(self):
        """Export employee data."""
        from services.report_service import ReportService
        report_service = ReportService(self.db)

        filepath, filter_used = QFileDialog.getSaveFileName(
            self, "Export Employee Data",
            "employees_export.xlsx",
            "Excel File (*.xlsx);;PDF File (*.pdf)"
        )

        if not filepath:
            return

        employees, total = self.employee_service.get_employees(per_page=10000)
        data = []
        for emp in employees:
            data.append({
                "emp_id": emp.emp_id,
                "name": emp.name,
                "department": emp.department,
                "date": emp.joining_date,
                "shift_in": emp.status,
                "shift_out": emp.end_date or "—",
                "working_hours": 0,
                "status": emp.status
            })

        if filepath.endswith(".pdf"):
            success = report_service.export_to_pdf(data, filepath, "Employee Directory")
        else:
            success = report_service.export_to_excel(data, filepath, "Employee Directory")

        if success:
            QMessageBox.information(self, "Success", f"Data exported to:\n{filepath}")
        else:
            QMessageBox.warning(self, "Error", "Failed to export data.")

    def _bulk_import(self):
        """Placeholder for bulk import functionality."""
        QMessageBox.information(
            self, "Bulk Import",
            "Bulk import allows you to import employees from a CSV/Excel file.\n\n"
            "Expected columns: Name, Department, Joining Date\n\n"
            "This feature will be available in a future update."
        )

    def _bulk_reset(self):
        """Delete all employees from the database."""
        reply = QMessageBox.question(
            self, "Confirm Bulk Reset",
            "Are you absolutely sure you want to delete ALL employees?\n\n"
            "This action cannot be undone and will permanently erase all employee records "
            "from the system. Employee ID counters will also be reset.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            success = self.employee_service.delete_all_employees()
            if success:
                QMessageBox.information(self, "Success", "All employee records have been successfully reset.")
                self.current_page = 1
                self._refresh_table()
                self._update_next_id()
            else:
                QMessageBox.warning(self, "Error", "Failed to reset employee records.")

    def showEvent(self, event):
        """Refresh when page becomes visible."""
        super().showEvent(event)
        self._refresh_table()
        self._update_next_id()
