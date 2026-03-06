"""
Settings Page — shift configuration, department management, and app preferences.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QTimeEdit, QListWidget, QListWidgetItem,
    QFrame, QMessageBox, QGroupBox, QFormLayout, QCheckBox
)
from PySide6.QtCore import Qt, QTime

from database.db_manager import DatabaseManager
from database.models import Shift


class SettingsPage(QWidget):
    """Settings page for system configuration."""

    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db
        self._setup_ui()
        self._load_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(20)

        # ── Header ──
        header = QHBoxLayout()
        title_container = QVBoxLayout()
        title_container.setSpacing(4)

        title = QLabel("Settings")
        title.setObjectName("PageTitle")
        title_container.addWidget(title)

        subtitle = QLabel("Configure shift timings, departments, and application preferences.")
        subtitle.setObjectName("PageSubtitle")
        title_container.addWidget(subtitle)

        header.addLayout(title_container)
        header.addStretch()
        layout.addLayout(header)

        # ── Content Row ──
        content_row = QHBoxLayout()
        content_row.setSpacing(20)

        # Left: Shift Configuration
        shift_card = QFrame()
        shift_card.setObjectName("Card")
        shift_layout = QVBoxLayout(shift_card)
        shift_layout.setSpacing(16)

        shift_title = QLabel("SHIFT CONFIGURATION")
        shift_title.setObjectName("SectionTitle")
        shift_layout.addWidget(shift_title)

        shift_desc = QLabel("Configure default working hours and shift timings.")
        shift_desc.setStyleSheet("color: #64748B; font-size: 12px;")
        shift_layout.addWidget(shift_desc)

        # Shift Name
        name_label = QLabel("Shift Name")
        name_label.setObjectName("FieldLabel")
        shift_layout.addWidget(name_label)
        self.shift_name = QLineEdit()
        self.shift_name.setPlaceholderText("e.g., General Shift")
        shift_layout.addWidget(self.shift_name)

        # Start Time
        start_label = QLabel("Start Time")
        start_label.setObjectName("FieldLabel")
        shift_layout.addWidget(start_label)
        self.shift_start = QTimeEdit()
        self.shift_start.setDisplayFormat("hh:mm AP")
        self.shift_start.setTime(QTime(9, 0))
        shift_layout.addWidget(self.shift_start)

        # End Time
        end_label = QLabel("End Time")
        end_label.setObjectName("FieldLabel")
        shift_layout.addWidget(end_label)
        self.shift_end = QTimeEdit()
        self.shift_end.setDisplayFormat("hh:mm AP")
        self.shift_end.setTime(QTime(18, 0))
        shift_layout.addWidget(self.shift_end)

        # Save Shift Button
        save_shift_btn = QPushButton("Save Shift Settings")
        save_shift_btn.setObjectName("PrimaryBtn")
        save_shift_btn.clicked.connect(self._save_shift)
        shift_layout.addWidget(save_shift_btn)

        shift_layout.addStretch()
        content_row.addWidget(shift_card)

        # Right: Department Management
        dept_card = QFrame()
        dept_card.setObjectName("Card")
        dept_layout = QVBoxLayout(dept_card)
        dept_layout.setSpacing(16)

        dept_title = QLabel("DEPARTMENT MANAGEMENT")
        dept_title.setObjectName("SectionTitle")
        dept_layout.addWidget(dept_title)

        dept_desc = QLabel("Add or remove departments for employee categorization.")
        dept_desc.setStyleSheet("color: #64748B; font-size: 12px;")
        dept_layout.addWidget(dept_desc)

        # Add department
        add_row = QHBoxLayout()
        self.dept_input = QLineEdit()
        self.dept_input.setPlaceholderText("New department name...")
        add_row.addWidget(self.dept_input)

        add_btn = QPushButton("Add")
        add_btn.setObjectName("PrimaryBtn")
        add_btn.clicked.connect(self._add_department)
        add_row.addWidget(add_btn)
        dept_layout.addLayout(add_row)

        # Department list
        self.dept_list = QListWidget()
        self.dept_list.setStyleSheet("""
            QListWidget {
                border: 1px solid #D1D5DB;
                border-radius: 8px;
                padding: 4px;
                background-color: #FFFFFF;
            }
            QListWidget::item {
                padding: 8px 12px;
                border-bottom: 1px solid #F1F5F9;
                font-size: 13px;
            }
            QListWidget::item:selected {
                background-color: #EFF6FF;
                color: #3B82F6;
            }
        """)
        dept_layout.addWidget(self.dept_list)

        # Remove button
        remove_btn = QPushButton("Remove Selected")
        remove_btn.setObjectName("DangerBtn")
        remove_btn.clicked.connect(self._remove_department)
        dept_layout.addWidget(remove_btn)

        content_row.addWidget(dept_card)
        layout.addLayout(content_row)

        # ── App Preferences ──
        prefs_card = QFrame()
        prefs_card.setObjectName("Card")
        prefs_layout = QVBoxLayout(prefs_card)
        prefs_layout.setSpacing(12)

        prefs_title = QLabel("APPLICATION PREFERENCES")
        prefs_title.setObjectName("SectionTitle")
        prefs_layout.addWidget(prefs_title)

        prefs_row = QHBoxLayout()
        prefs_row.setSpacing(20)

        # Late tolerance
        late_container = QVBoxLayout()
        late_label = QLabel("Late Tolerance (minutes)")
        late_label.setObjectName("FieldLabel")
        late_container.addWidget(late_label)
        self.late_tolerance = QLineEdit("5")
        self.late_tolerance.setPlaceholderText("5")
        late_container.addWidget(self.late_tolerance)
        prefs_row.addLayout(late_container)

        # Company name
        company_container = QVBoxLayout()
        company_label = QLabel("Company Name")
        company_label.setObjectName("FieldLabel")
        company_container.addWidget(company_label)
        self.company_name = QLineEdit()
        self.company_name.setPlaceholderText("Your Company Name")
        company_container.addWidget(self.company_name)
        prefs_row.addLayout(company_container)

        prefs_layout.addLayout(prefs_row)

        # Auto backup
        self.auto_backup = QCheckBox("Enable automatic daily database backup")
        self.auto_backup.setStyleSheet("font-size: 13px; color: #374151; padding: 4px;")
        prefs_layout.addWidget(self.auto_backup)

        layout.addWidget(prefs_card)
        layout.addStretch()

    def _load_data(self):
        """Load current settings."""
        # Load shift
        shift = self.db.get_default_shift()
        if shift:
            self.shift_name.setText(shift.name)
            try:
                start = QTime.fromString(shift.start_time, "HH:mm")
                end = QTime.fromString(shift.end_time, "HH:mm")
                if start.isValid():
                    self.shift_start.setTime(start)
                if end.isValid():
                    self.shift_end.setTime(end)
            except Exception:
                pass

        # Load departments
        departments = self.db.get_all_departments()
        self.dept_list.clear()
        for dept in departments:
            self.dept_list.addItem(dept)

    def _save_shift(self):
        """Save shift configuration."""
        name = self.shift_name.text().strip()
        if not name:
            QMessageBox.warning(self, "Validation Error", "Please enter a shift name.")
            return

        shift = self.db.get_default_shift()
        if shift:
            shift.name = name
            shift.start_time = self.shift_start.time().toString("HH:mm")
            shift.end_time = self.shift_end.time().toString("HH:mm")
            success = self.db.update_shift(shift)
        else:
            new_shift = Shift(
                name=name,
                start_time=self.shift_start.time().toString("HH:mm"),
                end_time=self.shift_end.time().toString("HH:mm"),
                is_default=True
            )
            success = self.db.add_shift(new_shift)

        if success:
            QMessageBox.information(self, "Success", "Shift settings saved successfully!")
        else:
            QMessageBox.warning(self, "Error", "Failed to save shift settings.")

    def _add_department(self):
        """Add a new department."""
        name = self.dept_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Validation Error", "Please enter a department name.")
            return

        if self.db.add_department(name):
            self.dept_list.addItem(name)
            self.dept_input.clear()
            QMessageBox.information(self, "Success", f"Department '{name}' added.")
        else:
            QMessageBox.warning(self, "Error", "Department already exists or failed to add.")

    def _remove_department(self):
        """Remove selected department."""
        current = self.dept_list.currentItem()
        if not current:
            QMessageBox.warning(self, "No Selection", "Please select a department to remove.")
            return

        name = current.text()
        reply = QMessageBox.question(
            self, "Confirm Removal",
            f"Remove department '{name}'?\n\n"
            "Existing employees in this department will not be affected.",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            if self.db.delete_department(name):
                self.dept_list.takeItem(self.dept_list.row(current))
            else:
                QMessageBox.warning(self, "Error", "Failed to remove department.")
