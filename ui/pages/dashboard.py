"""
Dashboard Page — real-time attendance metrics and recent activity.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget,
    QTableWidgetItem, QHeaderView, QFrame
)
from PySide6.QtCore import Qt, QTimer

from database.db_manager import DatabaseManager
from services.attendance_service import AttendanceService


class DashboardPage(QWidget):
    """Dashboard showing attendance metrics and recent activity."""

    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db
        self.attendance_service = AttendanceService(db)
        self._setup_ui()
        self._refresh_data()

        # Auto-refresh every 30 seconds
        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self._refresh_data)
        self.refresh_timer.start(30000)

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(24)

        # ── Header ──
        header = QHBoxLayout()
        title_container = QVBoxLayout()
        title = QLabel("Dashboard")
        title.setObjectName("PageTitle")
        title_container.addWidget(title)

        subtitle = QLabel("Overview of today's attendance and workforce metrics.")
        subtitle.setObjectName("PageSubtitle")
        title_container.addWidget(subtitle)
        header.addLayout(title_container)
        header.addStretch()

        # Refresh button
        from PySide6.QtWidgets import QPushButton
        refresh_btn = QPushButton("Refresh")
        refresh_btn.setObjectName("SecondaryBtn")
        refresh_btn.clicked.connect(self._refresh_data)
        header.addWidget(refresh_btn)

        layout.addLayout(header)

        # ── Holiday Banner (hidden by default) ──
        self.holiday_banner = QLabel()
        self.holiday_banner.setAlignment(Qt.AlignCenter)
        self.holiday_banner.setFixedHeight(52)
        self.holiday_banner.setStyleSheet("""
            background-color: #FEF2F2;
            color: #991B1B;
            border: 1px solid #FECACA;
            border-radius: 12px;
            font-size: 14px;
            font-weight: 600;
            padding: 0 20px;
        """)
        self.holiday_banner.hide()
        layout.addWidget(self.holiday_banner)

        # ── Metric Cards ──
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(16)

        self.total_card = self._create_metric_card("", "Total Employees", "0", "#3B82F6")
        self.present_card = self._create_metric_card("", "Present Today", "0", "#10B981")
        self.late_card = self._create_metric_card("", "Late Arrivals", "0", "#F59E0B")
        self.absent_card = self._create_metric_card("", "Absent", "0", "#EF4444")

        metrics_layout.addWidget(self.total_card)
        metrics_layout.addWidget(self.present_card)
        metrics_layout.addWidget(self.late_card)
        metrics_layout.addWidget(self.absent_card)

        layout.addLayout(metrics_layout)

        # ── Recent Activity Table ──
        activity_card = QFrame()
        activity_card.setObjectName("Card")
        activity_layout = QVBoxLayout(activity_card)
        activity_layout.setSpacing(16)

        activity_header = QHBoxLayout()
        activity_title = QLabel("Today's Attendance Log")
        activity_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #0F172A;")
        activity_header.addWidget(activity_title)
        activity_header.addStretch()
        activity_layout.addLayout(activity_header)

        self.activity_table = QTableWidget()
        self.activity_table.setColumnCount(7)
        self.activity_table.setHorizontalHeaderLabels([
            "Employee ID", "Name", "Department",
            "Shift In", "Shift Out", "Hours", "Status"
        ])
        self.activity_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.activity_table.verticalHeader().setVisible(False)
        self.activity_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.activity_table.setAlternatingRowColors(True)
        self.activity_table.setShowGrid(False)
        self.activity_table.setMinimumHeight(300)
        activity_layout.addWidget(self.activity_table)

        layout.addWidget(activity_card)
        layout.addStretch()

    def _create_metric_card(self, icon: str, label: str, value: str,
                             color: str) -> QFrame:
        """Create a metric card widget."""
        card = QFrame()
        card.setObjectName("MetricCard")

        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(8)

        # Top row: icon + label
        top_row = QHBoxLayout()
        if icon:
            icon_label = QLabel(icon)
            icon_label.setObjectName("MetricIcon")
            icon_label.setStyleSheet(f"font-size: 28px; background: {color}20; padding: 8px; border-radius: 8px;")
            top_row.addWidget(icon_label)
        top_row.addStretch()
        card_layout.addLayout(top_row)

        # Value
        value_label = QLabel(value)
        value_label.setObjectName("MetricValue")
        value_label.setStyleSheet(f"color: {color};")
        card_layout.addWidget(value_label)

        # Label
        text_label = QLabel(label)
        text_label.setObjectName("MetricLabel")
        card_layout.addWidget(text_label)

        # Store reference for updates
        card.value_label = value_label
        return card

    def _refresh_data(self):
        """Refresh dashboard data."""
        summary = self.attendance_service.get_today_summary()

        # Holiday banner
        if summary.get("is_holiday"):
            h_type = summary.get("holiday_type", "Holiday")
            self.holiday_banner.setText(
                f"🚫  Today is a {h_type} — Attendance Disabled"
            )
            self.holiday_banner.show()
        else:
            self.holiday_banner.hide()

        self.total_card.value_label.setText(str(summary["total_employees"]))
        self.present_card.value_label.setText(str(summary["present_today"]))
        self.late_card.value_label.setText(str(summary["late_arrivals"]))
        self.absent_card.value_label.setText(str(summary["absent"]))

        # Refresh activity table
        records = self.attendance_service.get_today_records()
        self.activity_table.setRowCount(len(records))

        for row, record in enumerate(records):
            self.activity_table.setItem(row, 0, QTableWidgetItem(record.get("emp_id", "")))
            self.activity_table.setItem(row, 1, QTableWidgetItem(record.get("name", "")))
            self.activity_table.setItem(row, 2, QTableWidgetItem(record.get("department", "")))
            self.activity_table.setItem(row, 3, QTableWidgetItem(record.get("shift_in", "—")))
            self.activity_table.setItem(row, 4, QTableWidgetItem(record.get("shift_out", "—")))
            self.activity_table.setItem(row, 5, QTableWidgetItem(
                f"{record.get('working_hours', 0):.1f}h"
            ))

            # Status with color
            status = record.get("status", "Present")
            status_item = QTableWidgetItem(status)
            if status == "Late":
                status_item.setForeground(Qt.GlobalColor.darkYellow)
            elif status == "Present":
                status_item.setForeground(Qt.GlobalColor.darkGreen)
            self.activity_table.setItem(row, 6, status_item)

            # Center align all cells
            for col in range(7):
                item = self.activity_table.item(row, col)
                if item:
                    item.setTextAlignment(Qt.AlignCenter)
                    item.setFlags(item.flags() & ~Qt.ItemIsEditable)

    def showEvent(self, event):
        """Refresh data when page becomes visible."""
        super().showEvent(event)
        self._refresh_data()
