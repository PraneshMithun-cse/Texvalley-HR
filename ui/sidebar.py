"""
Sidebar Navigation Widget for Texvalley-HR.
Features custom QPainter icons and active-state indicator matching screen.png.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QFrame, QSizePolicy
)
from PySide6.QtCore import Signal, Qt, QSize, QRect, QPoint
from PySide6.QtGui import QFont, QPainter, QPen, QColor, QBrush, QPainterPath


# ────────────────────────────────────────────────
#  Custom Icon Painter — professional line-art icons
# ────────────────────────────────────────────────

class IconWidget(QWidget):
    """Draws crisp, scalable line-art icons using QPainter."""

    ICONS = {
        "dashboard": "_draw_dashboard",
        "employees": "_draw_employees",
        "attendance": "_draw_attendance",
        "reports": "_draw_reports",
        "settings": "_draw_settings",
        "calendar": "_draw_calendar",
    }

    def __init__(self, icon_name: str, color: str = "#64748B", size: int = 20, parent=None):
        super().__init__(parent)
        self.icon_name = icon_name
        self.icon_color = QColor(color)
        self.setFixedSize(size, size)

    def set_color(self, color: str):
        self.icon_color = QColor(color)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        pen = QPen(self.icon_color, 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
        painter.setPen(pen)

        draw_fn = getattr(self, self.ICONS.get(self.icon_name, ""), None)
        if draw_fn:
            draw_fn(painter)
        painter.end()

    def _draw_dashboard(self, p: QPainter):
        s = self.width()
        m = 3  # margin
        # Four quadrant grid
        p.drawRect(m, m, s//2 - m - 1, s//2 - m - 1)
        p.drawRect(s//2 + 1, m, s//2 - m - 1, s//2 - m - 1)
        p.drawRect(m, s//2 + 1, s//2 - m - 1, s//2 - m - 1)
        p.drawRect(s//2 + 1, s//2 + 1, s//2 - m - 1, s//2 - m - 1)
        # Small bar chart in bottom-right
        p.drawLine(s//2 + 4, s - m - 1, s//2 + 4, s//2 + 4)
        p.drawLine(s//2 + 7, s - m - 1, s//2 + 7, s//2 + 6)

    def _draw_employees(self, p: QPainter):
        s = self.width()
        c = s / 2
        # Person head (circle)
        p.drawEllipse(QRect(int(c - 3), 3, 6, 6))
        # Person body (arc)
        path = QPainterPath()
        path.moveTo(c - 6, s - 4)
        path.quadTo(c - 6, 11, c, 11)
        path.quadTo(c + 6, 11, c + 6, s - 4)
        p.drawPath(path)
        # Second person (smaller, offset right)
        p.drawEllipse(QRect(int(c + 3), 5, 5, 5))
        path2 = QPainterPath()
        path2.moveTo(c + 2, s - 3)
        path2.quadTo(c + 3, 12, c + 5.5, 12)
        path2.quadTo(c + 9, 12, c + 9, s - 3)
        p.drawPath(path2)

    def _draw_attendance(self, p: QPainter):
        s = self.width()
        m = 3
        # Calendar body
        p.drawRoundedRect(m, m + 3, s - 2*m, s - 2*m - 3, 2, 2)
        # Calendar top tabs
        p.drawLine(m + 4, m, m + 4, m + 5)
        p.drawLine(s - m - 4, m, s - m - 4, m + 5)
        # Calendar header line
        p.drawLine(m, m + 7, s - m, m + 7)
        # Grid dots (days)
        pen = p.pen()
        brush = QBrush(self.icon_color)
        p.setBrush(brush)
        for row in range(2):
            for col in range(3):
                x = m + 3 + col * 4
                y = m + 10 + row * 3
                p.drawEllipse(x, y, 2, 2)
        p.setBrush(Qt.NoBrush)

    def _draw_reports(self, p: QPainter):
        s = self.width()
        m = 3
        # Bar chart
        bar_w = 3
        base_y = s - m
        # Bar 1
        p.drawRect(m + 1, base_y - 6, bar_w, 6)
        # Bar 2 (taller)
        p.drawRect(m + 6, base_y - 10, bar_w, 10)
        # Bar 3
        p.drawRect(m + 11, base_y - 7, bar_w, 7)
        # Trend line
        p.drawLine(m, base_y - 4, m + 5, base_y - 8)
        p.drawLine(m + 5, base_y - 8, m + 10, base_y - 5)
        p.drawLine(m + 10, base_y - 5, s - m, base_y - 10)
        # Arrow up
        p.drawLine(s - m - 1, base_y - 10, s - m - 1, base_y - 13)
        p.drawLine(s - m - 3, base_y - 11, s - m - 1, base_y - 13)
        p.drawLine(s - m + 1, base_y - 11, s - m - 1, base_y - 13)

    def _draw_settings(self, p: QPainter):
        s = self.width()
        c = s / 2
        r_outer = s / 2 - 3
        r_inner = r_outer * 0.55
        # Center circle
        p.drawEllipse(QRect(int(c - r_inner), int(c - r_inner),
                            int(r_inner * 2), int(r_inner * 2)))
        # Gear teeth (8 teeth)
        import math
        for i in range(8):
            angle = i * math.pi / 4
            x1 = c + r_inner * 1.2 * math.cos(angle)
            y1 = c + r_inner * 1.2 * math.sin(angle)
            x2 = c + r_outer * math.cos(angle)
            y2 = c + r_outer * math.sin(angle)
            p.drawLine(int(x1), int(y1), int(x2), int(y2))
        # Outer circle (gear body)
        p.drawEllipse(QRect(int(c - r_outer), int(c - r_outer),
                            int(r_outer * 2), int(r_outer * 2)))

    def _draw_calendar(self, p: QPainter):
        s = self.width()
        m = 3
        # Calendar body
        p.drawRoundedRect(m, m + 2, s - 2*m, s - 2*m - 2, 2, 2)
        # Top binding tabs
        p.drawLine(m + 4, m, m + 4, m + 4)
        p.drawLine(s - m - 4, m, s - m - 4, m + 4)
        # Header line
        p.drawLine(m, m + 6, s - m, m + 6)
        # Check mark (leaf/tick) in center
        cx, cy = s // 2, s // 2 + 2
        p.drawLine(cx - 3, cy, cx - 1, cy + 3)
        p.drawLine(cx - 1, cy + 3, cx + 4, cy - 2)


# ────────────────────────────────────────────────
#  Custom Nav Button with Icon + Text + Indicator
# ────────────────────────────────────────────────

class NavButton(QWidget):
    """Custom navigation button with painted icon, text label, and active indicator."""

    clicked = Signal()

    def __init__(self, icon_name: str, label: str, parent=None):
        super().__init__(parent)
        self.label_text = label
        self.icon_name = icon_name
        self._active = False
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(42)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 0, 14, 0)
        layout.setSpacing(0)

        # Blue indicator bar (left edge)
        self.indicator = QWidget()
        self.indicator.setFixedSize(4, 24)
        self.indicator.setStyleSheet("background: transparent; border-radius: 2px;")
        layout.addWidget(self.indicator)

        layout.addSpacing(12)

        # Icon
        self.icon_widget = IconWidget(icon_name, "#64748B", 20)
        layout.addWidget(self.icon_widget)

        layout.addSpacing(12)

        # Text
        self.text_label = QLabel(label)
        self.text_label.setStyleSheet("font-size: 13px; font-weight: 500; color: #64748B; background: transparent;")
        layout.addWidget(self.text_label)

        layout.addStretch()

    def set_active(self, active: bool):
        self._active = active
        if active:
            self.setStyleSheet("""
                NavButton {
                    background-color: #EFF6FF;
                    border-radius: 10px;
                    margin: 2px 14px;
                }
            """)
            self.indicator.setStyleSheet("background: #2563EB; border-radius: 2px;")
            self.icon_widget.set_color("#2563EB")
            self.text_label.setStyleSheet("font-size: 13px; font-weight: 600; color: #2563EB; background: transparent;")
        else:
            self.setStyleSheet("""
                NavButton {
                    background: transparent;
                    border-radius: 10px;
                    margin: 2px 14px;
                }
            """)
            self.indicator.setStyleSheet("background: transparent; border-radius: 2px;")
            self.icon_widget.set_color("#64748B")
            self.text_label.setStyleSheet("font-size: 13px; font-weight: 500; color: #64748B; background: transparent;")

    def enterEvent(self, event):
        if not self._active:
            self.setStyleSheet("""
                NavButton {
                    background-color: #F1F5F9;
                    border-radius: 10px;
                    margin: 2px 14px;
                }
            """)
            self.icon_widget.set_color("#2563EB")
            self.text_label.setStyleSheet("font-size: 13px; font-weight: 500; color: #2563EB; background: transparent;")

    def leaveEvent(self, event):
        if not self._active:
            self.setStyleSheet("""
                NavButton {
                    background: transparent;
                    border-radius: 10px;
                    margin: 2px 14px;
                }
            """)
            self.icon_widget.set_color("#64748B")
            self.text_label.setStyleSheet("font-size: 13px; font-weight: 500; color: #64748B; background: transparent;")

    def mousePressEvent(self, event):
        self.clicked.emit()


# ────────────────────────────────────────────────
#  Sidebar Widget
# ────────────────────────────────────────────────

class SidebarWidget(QWidget):
    """Fixed sidebar navigation — premium admin dashboard."""

    page_changed = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setFixedWidth(230)
        self.buttons: list[NavButton] = []
        self.current_index = 0
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ── Logo Section ──
        logo_container = QWidget()
        logo_layout = QHBoxLayout(logo_container)
        logo_layout.setContentsMargins(24, 24, 24, 24)
        logo_layout.setSpacing(12)

        # Branded app icon
        logo_icon = QLabel("T")
        logo_icon.setFixedSize(40, 40)
        logo_icon.setAlignment(Qt.AlignCenter)
        logo_icon.setStyleSheet("""
            background-color: #2563EB;
            color: white;
            border-radius: 12px;
            font-size: 18px;
            font-weight: 800;
        """)
        logo_layout.addWidget(logo_icon)

        text_container = QWidget()
        text_layout = QVBoxLayout(text_container)
        text_layout.setContentsMargins(0, 2, 0, 2)
        text_layout.setSpacing(2)

        title = QLabel("Texvalley-HR")
        title.setObjectName("SidebarLogo")
        text_layout.addWidget(title)

        subtitle = QLabel("Windows Admin")
        subtitle.setObjectName("SidebarSubtitle")
        text_layout.addWidget(subtitle)

        logo_layout.addWidget(text_container)
        logo_layout.addStretch()
        layout.addWidget(logo_container)

        layout.addSpacing(4)

        # ── Main Navigation ──
        nav_items = [
            ("dashboard", "Dashboard"),
            ("employees", "Employees"),
            ("attendance", "Attendance"),
            ("reports", "Reports"),
            ("calendar", "Leave Calendar"),
        ]

        for idx, (icon, label) in enumerate(nav_items):
            btn = NavButton(icon, label)
            btn.clicked.connect(lambda i=idx: self._on_click(i))
            layout.addWidget(btn)
            self.buttons.append(btn)

        # ── System Section ──
        layout.addSpacing(20)
        section_label = QLabel("SYSTEM")
        section_label.setObjectName("SidebarSectionLabel")
        layout.addWidget(section_label)

        settings_btn = NavButton("settings", "Settings")
        settings_btn.clicked.connect(lambda: self._on_click(5))
        layout.addWidget(settings_btn)
        self.buttons.append(settings_btn)

        layout.addStretch()

        # ── User Panel ──
        user_panel = QWidget()
        user_panel.setObjectName("UserPanel")
        user_layout = QHBoxLayout(user_panel)
        user_layout.setContentsMargins(20, 14, 20, 14)
        user_layout.setSpacing(10)

        avatar = QLabel("PM")
        avatar.setFixedSize(38, 38)
        avatar.setAlignment(Qt.AlignCenter)
        avatar.setStyleSheet("""
            background-color: #2563EB;
            color: white;
            border-radius: 19px;
            font-size: 13px;
            font-weight: 700;
        """)
        user_layout.addWidget(avatar)

        user_info = QWidget()
        info_layout = QVBoxLayout(user_info)
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setSpacing(1)

        user_name = QLabel("Pranesh Mithun")
        user_name.setObjectName("UserName")
        info_layout.addWidget(user_name)

        user_role = QLabel("System Administrator")
        user_role.setObjectName("UserRole")
        info_layout.addWidget(user_role)

        user_layout.addWidget(user_info)
        user_layout.addStretch()

        # Exit icon (arrow)
        exit_btn = QLabel("↗")
        exit_btn.setFixedSize(24, 24)
        exit_btn.setAlignment(Qt.AlignCenter)
        exit_btn.setStyleSheet("""
            color: #94A3B8;
            font-size: 14px;
            border: 1px solid #E8ECF4;
            border-radius: 6px;
            background: #F8F9FC;
        """)
        user_layout.addWidget(exit_btn)

        layout.addWidget(user_panel)

        # Set first button active
        self._update_active(0)

    def _on_click(self, index: int):
        self.current_index = index
        self._update_active(index)
        self.page_changed.emit(index)

    def _update_active(self, active_index: int):
        for i, btn in enumerate(self.buttons):
            btn.set_active(i == active_index)
