"""
Attendance Scanner Page — QR scanning via webcam with live feed and attendance log.
Wrapped in QScrollArea for consistent alignment across different screen sizes.
"""

import cv2
import numpy as np
import time
from datetime import datetime

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame, QMessageBox,
    QScrollArea, QSizePolicy, QApplication
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QImage, QPixmap

from database.db_manager import DatabaseManager
from services.attendance_service import AttendanceService


class AttendancePage(QWidget):
    """QR scanning page with webcam feed and attendance recording."""

    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db
        self.attendance_service = AttendanceService(db)
        self.scanner_active = False
        self.cap = None
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._process_frame)
        self._last_scanned = ""
        self._cooldown = 0
        
        # Kiosk mode and external scanner state
        self.kiosk_mode_active = False
        self._key_buffer = ""
        self._last_key_time = 0.0
        
        # QR Detector
        self.qr_detector = cv2.QRCodeDetector()
        
        self._setup_ui()
        self.setFocusPolicy(Qt.StrongFocus)
        self.setFocus()

    def _setup_ui(self):
        # ── Outer scroll area for resize stability ──
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)

        scroll_content = QWidget()
        layout = QVBoxLayout(scroll_content)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(20)

        # ── Header ──
        header = QHBoxLayout()
        title_container = QVBoxLayout()
        title_container.setSpacing(4)

        title = QLabel("Attendance Scanner")
        title.setObjectName("PageTitle")
        title_container.addWidget(title)

        subtitle = QLabel("Scan employee QR codes for automatic attendance recording.")
        subtitle.setObjectName("PageSubtitle")
        title_container.addWidget(subtitle)

        header.addLayout(title_container)
        header.addStretch()

        # Reset button
        reset_btn = QPushButton("  Reset Application  ")
        reset_btn.setObjectName("DangerBtn")
        reset_btn.setMinimumWidth(140)
        reset_btn.setMinimumHeight(38)
        reset_btn.setToolTip("Reset all attendance data and start fresh")
        reset_btn.clicked.connect(self._reset_application)
        header.addWidget(reset_btn)

        layout.addLayout(header)

        # ── Scanner + Result Row ──
        scanner_row = QHBoxLayout()
        scanner_row.setSpacing(20)

        # Left: Camera Feed
        self.camera_card = QFrame()
        self.camera_card.setObjectName("Card")
        camera_layout = QVBoxLayout(self.camera_card)
        camera_layout.setSpacing(12)

        cam_title = QLabel("Camera Feed")
        cam_title.setStyleSheet("font-size: 14px; font-weight: 600; color: #0F172A;")
        camera_layout.addWidget(cam_title)

        self.camera_view = QLabel()
        self.camera_view.setMinimumSize(400, 300)
        self.camera_view.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.camera_view.setAlignment(Qt.AlignCenter)
        self.camera_view.setStyleSheet("""
            background-color: #1E293B;
            border-radius: 10px;
            color: #94A3B8;
            font-size: 14px;
        """)
        self.camera_view.setText("Camera not active\nClick 'Start Scanner' to begin")
        camera_layout.addWidget(self.camera_view)

        # Scanner controls
        controls = QHBoxLayout()
        controls.setSpacing(12)

        self.start_btn = QPushButton("  Start Scanner  ")
        self.start_btn.setObjectName("PrimaryBtn")
        self.start_btn.setMinimumWidth(140)
        self.start_btn.setMinimumHeight(38)
        self.start_btn.clicked.connect(self._toggle_scanner)
        controls.addWidget(self.start_btn)

        self.status_indicator = QLabel()
        self.status_indicator.setFixedSize(10, 10)
        self.status_indicator.setStyleSheet("background: #94A3B8; border-radius: 5px;")
        controls.addWidget(self.status_indicator)

        self.status_label = QLabel("Scanner Inactive")
        self.status_label.setStyleSheet("color: #94A3B8; font-size: 13px;")
        controls.addWidget(self.status_label)
        controls.addStretch()

        camera_layout.addLayout(controls)

        # Manual scan input (works when camera is not available)
        manual_frame = QFrame()
        manual_frame.setStyleSheet("""
            QFrame {
                background: #F8F9FC;
                border: 1px solid #E8ECF4;
                border-radius: 8px;
                padding: 8px;
            }
        """)
        manual_layout = QHBoxLayout(manual_frame)
        manual_layout.setContentsMargins(12, 8, 12, 8)
        manual_layout.setSpacing(10)

        manual_label = QLabel("Manual Scan:")
        manual_label.setStyleSheet("font-size: 12px; font-weight: 600; color: #374151; border: none; background: transparent;")
        manual_layout.addWidget(manual_label)

        self.manual_input = QLineEdit()
        self.manual_input.setPlaceholderText("Enter Employee ID (e.g. EMP-0001)")
        self.manual_input.setMinimumHeight(34)
        self.manual_input.returnPressed.connect(self._manual_scan)
        manual_layout.addWidget(self.manual_input, 1)

        manual_btn = QPushButton("  Record Scan  ")
        manual_btn.setObjectName("PrimaryBtn")
        manual_btn.setMinimumHeight(34)
        manual_btn.clicked.connect(self._manual_scan)
        manual_layout.addWidget(manual_btn)

        camera_layout.addWidget(manual_frame)

        scanner_row.addWidget(self.camera_card, 2)

        # Right: Scan Result
        result_card = QFrame()
        result_card.setObjectName("Card")
        result_layout = QVBoxLayout(result_card)
        result_layout.setSpacing(12)

        result_title = QLabel("Last Scan Result")
        result_title.setStyleSheet("font-size: 14px; font-weight: 600; color: #0F172A;")
        result_layout.addWidget(result_title)

        # Status badge
        self.result_icon = QLabel("READY")
        self.result_icon.setAlignment(Qt.AlignCenter)
        self.result_icon.setFixedHeight(48)
        self.result_icon.setStyleSheet("""
            font-size: 20px;
            font-weight: 700;
            color: #94A3B8;
            background: #F1F5F9;
            border-radius: 10px;
            padding: 8px 20px;
            margin: 8px 20px;
        """)
        result_layout.addWidget(self.result_icon)

        self.result_name = QLabel("Waiting for scan...")
        self.result_name.setAlignment(Qt.AlignCenter)
        self.result_name.setStyleSheet("font-size: 16px; font-weight: 700; color: #0F172A;")
        result_layout.addWidget(self.result_name)

        self.result_id = QLabel("")
        self.result_id.setAlignment(Qt.AlignCenter)
        self.result_id.setStyleSheet("font-size: 13px; color: #2563EB; font-weight: 500;")
        result_layout.addWidget(self.result_id)

        self.result_dept = QLabel("")
        self.result_dept.setAlignment(Qt.AlignCenter)
        self.result_dept.setStyleSheet("font-size: 13px; color: #64748B;")
        result_layout.addWidget(self.result_dept)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("color: #E8ECF4;")
        result_layout.addWidget(sep)

        self.result_action = QLabel("")
        self.result_action.setAlignment(Qt.AlignCenter)
        self.result_action.setStyleSheet("font-size: 14px; font-weight: 700; margin-top: 4px;")
        result_layout.addWidget(self.result_action)

        self.result_time = QLabel("")
        self.result_time.setAlignment(Qt.AlignCenter)
        self.result_time.setStyleSheet("font-size: 12px; color: #64748B;")
        result_layout.addWidget(self.result_time)

        result_layout.addStretch()
        scanner_row.addWidget(result_card, 1)

        layout.addLayout(scanner_row)

        # ── Today's Log Table ──
        log_card = QFrame()
        log_card.setObjectName("Card")
        log_layout = QVBoxLayout(log_card)
        log_layout.setSpacing(12)

        log_title = QLabel("Today's Attendance Log")
        log_title.setStyleSheet("font-size: 15px; font-weight: 700; color: #0F172A;")
        log_layout.addWidget(log_title)

        self.log_table = QTableWidget()
        self.log_table.setColumnCount(7)
        self.log_table.setHorizontalHeaderLabels([
            "EMPLOYEE ID", "NAME", "DEPARTMENT",
            "SHIFT IN", "SHIFT OUT", "WORKING HOURS", "STATUS"
        ])
        self.log_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.log_table.verticalHeader().setVisible(False)
        self.log_table.setShowGrid(False)
        self.log_table.setMinimumHeight(200)
        log_layout.addWidget(self.log_table)

        layout.addWidget(log_card)

        scroll_area.setWidget(scroll_content)
        outer_layout.addWidget(scroll_area)

    def _toggle_scanner(self):
        if self.scanner_active:
            self._stop_scanner()
        else:
            self._start_scanner()

    def _start_scanner(self):
        try:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                QMessageBox.warning(
                    self, "Camera Error",
                    "Could not open webcam. Please check your camera connection."
                )
                return

            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

            self.scanner_active = True
            self.start_btn.setText("  Stop Scanner  ")
            self.start_btn.setObjectName("DangerBtn")
            self.start_btn.style().unpolish(self.start_btn)
            self.start_btn.style().polish(self.start_btn)
            self.status_indicator.setStyleSheet("background: #10B981; border-radius: 5px;")
            self.status_label.setText("Scanner Active")
            self.status_label.setStyleSheet("color: #10B981; font-size: 13px; font-weight: 500;")
            self.timer.start(33)

        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to start scanner: {e}")

    def _stop_scanner(self):
        self.timer.stop()
        self.scanner_active = False
        if self.cap:
            self.cap.release()
            self.cap = None

        self.start_btn.setText("  Start Scanner  ")
        self.start_btn.setObjectName("PrimaryBtn")
        self.start_btn.style().unpolish(self.start_btn)
        self.start_btn.style().polish(self.start_btn)
        self.status_indicator.setStyleSheet("background: #94A3B8; border-radius: 5px;")
        self.status_label.setText("Scanner Inactive")
        self.status_label.setStyleSheet("color: #94A3B8; font-size: 13px;")
        self.camera_view.setText("Camera not active\nClick 'Start Scanner' to begin")
        self.camera_view.setPixmap(QPixmap())

    def _process_frame(self):
        if not self.cap or not self.cap.isOpened():
            return

        ret, frame = self.cap.read()
        if not ret:
            return

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_frame.shape
        img = QImage(rgb_frame.data, w, h, ch * w, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(img)

        view_w = self.camera_view.width()
        view_h = self.camera_view.height()
        self.camera_view.setPixmap(pixmap.scaled(
            view_w, view_h, Qt.KeepAspectRatio, Qt.SmoothTransformation
        ))

        if self._cooldown > 0:
            self._cooldown -= 1
            return

        # Decode QR codes using OpenCV directly
        data, bbox, _ = self.qr_detector.detectAndDecode(frame)
        if data:
            if data != self._last_scanned or self._cooldown <= 0:
                self._last_scanned = data
                self._cooldown = 90
                self._process_scan(data)

    def keyPressEvent(self, event):
        current_time = time.time()
        
        # Keystrokes from a scanner arrive very quickly (typically < 0.05s)
        if current_time - self._last_key_time > 0.1:
            self._key_buffer = ""
            
        self._last_key_time = current_time

        if event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
            if len(self._key_buffer) > 3:
                self._handle_external_scan(self._key_buffer)
            self._key_buffer = ""
        elif event.text():
            self._key_buffer += event.text()
            
        super().keyPressEvent(event)

    def _handle_external_scan(self, scanned_text):
        emp_id = scanned_text.strip().upper()
        if not emp_id:
            return
            
        if not self.kiosk_mode_active:
            reply = QMessageBox.question(
                self, "External Scanner Detected",
                "A rapid scan was detected, likely from an external scanner.\n\n"
                "Would you like to switch to Kiosk Mode?\n"
                "This will hide the camera view and optimize the layout for a dedicated scanner.",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.Yes
            )
            
            if reply == QMessageBox.Yes:
                self._enable_kiosk_mode()
                
        # Register scan
        if emp_id != self._last_scanned or self._cooldown <= 0:
            self._last_scanned = emp_id
            self._cooldown = 90
            self._process_scan(emp_id)
            
    def _enable_kiosk_mode(self):
        self.kiosk_mode_active = True
        if self.scanner_active:
             self._stop_scanner()
        self.camera_card.hide()
        
        # Update result label to reflect Kiosk mode
        self.result_name.setText("Ready for scan")
        
        # Enforce focus to continue capturing keys
        self.setFocusPolicy(Qt.StrongFocus)
        self.setFocus()

    def _manual_scan(self):
        """Process a manually entered Employee ID as a scan."""
        emp_id = self.manual_input.text().strip().upper()
        if not emp_id:
            QMessageBox.warning(self, "Input Required", "Please enter an Employee ID.")
            return
        self._process_scan(emp_id)
        self.manual_input.clear()

    def _process_scan(self, emp_id: str):
        action, details = self.attendance_service.process_scan(emp_id)

        if action == "error":
            self.result_icon.setText("ERROR")
            self.result_icon.setStyleSheet("""
                font-size: 20px; font-weight: 700; color: #DC2626;
                background: #FEF2F2; border-radius: 10px;
                padding: 8px 20px; margin: 8px 20px;
            """)
            self.result_name.setText("Scan Error")
            self.result_id.setText(emp_id)
            self.result_dept.setText("")
            self.result_action.setText(details.get("message", "Unknown error"))
            self.result_action.setStyleSheet(
                "font-size: 14px; font-weight: 700; color: #DC2626; margin-top: 4px;"
            )
            self.result_time.setText("")
            return

        employee = details["employee"]
        self.result_name.setText(employee.name)
        self.result_id.setText(employee.emp_id)
        self.result_dept.setText(employee.department)
        self.result_time.setText(f"Time: {details['time']}")
        
        QApplication.beep()

        if action == "shift_in":
            self.result_icon.setText("SHIFT IN")
            self.result_icon.setStyleSheet("""
                font-size: 20px; font-weight: 700; color: #059669;
                background: #ECFDF5; border-radius: 10px;
                padding: 8px 20px; margin: 8px 20px;
            """)
            msg = "SHIFT IN"
            if details.get("late_minutes", 0) > 0:
                msg += f"  (Late by {details['late_minutes']} min)"
            self.result_action.setText(msg)
            self.result_action.setStyleSheet(
                "font-size: 14px; font-weight: 700; color: #059669; margin-top: 4px;"
            )
        elif action == "shift_out":
            self.result_icon.setText("SHIFT OUT")
            self.result_icon.setStyleSheet("""
                font-size: 20px; font-weight: 700; color: #2563EB;
                background: #EFF6FF; border-radius: 10px;
                padding: 8px 20px; margin: 8px 20px;
            """)
            msg = f"SHIFT OUT ({details['working_hours']:.1f}h)"
            self.result_action.setText(msg)
            self.result_action.setStyleSheet(
                "font-size: 14px; font-weight: 700; color: #2563EB; margin-top: 4px;"
            )

        self._refresh_log()

    def _refresh_log(self):
        records = self.attendance_service.get_today_records()
        self.log_table.setRowCount(len(records))

        for row, record in enumerate(records):
            items = [
                record.get("emp_id", ""),
                record.get("name", ""),
                record.get("department", ""),
                record.get("shift_in", "—"),
                record.get("shift_out", "—"),
                f"{record.get('working_hours', 0):.1f}h",
                record.get("status", "Present")
            ]
            for col, value in enumerate(items):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.log_table.setItem(row, col, item)
            self.log_table.setRowHeight(row, 48)

    def _reset_application(self):
        """Reset the application — clear all attendance data and start fresh."""
        reply = QMessageBox.question(
            self, "Reset Application",
            "Are you sure you want to reset?\n\n"
            "This will clear ALL attendance records and reset the scanner.\n"
            "Employee records will NOT be deleted.\n\n"
            "This action cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            # Stop scanner if running
            if self.scanner_active:
                self._stop_scanner()

            # Clear attendance table
            try:
                cursor = self.db.connection.cursor()
                cursor.execute("DELETE FROM attendance")
                self.db.connection.commit()
            except Exception:
                pass

            # Reset scan state
            self._last_scanned = ""
            self._cooldown = 0

            # Reset result display
            self.result_icon.setText("READY")
            self.result_icon.setStyleSheet("""
                font-size: 20px; font-weight: 700; color: #94A3B8;
                background: #F1F5F9; border-radius: 10px;
                padding: 8px 20px; margin: 8px 20px;
            """)
            self.result_name.setText("Waiting for scan...")
            self.result_id.setText("")
            self.result_dept.setText("")
            self.result_action.setText("")
            self.result_time.setText("")

            # Exit kiosk mode
            self.kiosk_mode_active = False
            self.camera_card.show()
            self.setFocus()

            # Refresh log table
            self._refresh_log()

            QMessageBox.information(
                self, "Reset Complete",
                "All attendance records have been cleared.\n"
                "The application is ready for a fresh start."
            )

    def showEvent(self, event):
        super().showEvent(event)
        self._refresh_log()

    def hideEvent(self, event):
        super().hideEvent(event)
        if self.scanner_active:
            self._stop_scanner()
