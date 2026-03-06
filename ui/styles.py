"""
Global QSS Stylesheet for Texvalley-HR.
Premium SaaS dashboard theme — clean, modern, responsive.
Design tokens: #F8F9FC background, #2563EB electric blue accent, Inter/Roboto typography.
"""


def get_stylesheet() -> str:
    """Return the global QSS stylesheet."""
    return """
    /* ════════════════════════════════════════
       GLOBAL FOUNDATION
       ════════════════════════════════════════ */
    * {
        outline: none;
    }

    QMainWindow {
        background-color: #F8F9FC;
    }

    QWidget {
        font-family: "Inter", "SF Pro Display", "Helvetica Neue", "Roboto", Arial, sans-serif;
        font-size: 13px;
        color: #1E293B;
    }

    QWidget#PageContainer {
        background-color: #F8F9FC;
    }

    /* ════════════════════════════════════════
       SIDEBAR
       ════════════════════════════════════════ */
    #Sidebar {
        background-color: #FFFFFF;
        border-right: 1px solid #E8ECF4;
        min-width: 230px;
        max-width: 230px;
    }

    #SidebarLogo {
        font-size: 16px;
        font-weight: 700;
        color: #0F172A;
        letter-spacing: -0.3px;
    }

    #SidebarSubtitle {
        font-size: 11px;
        color: #94A3B8;
        letter-spacing: 0.2px;
    }

    #SidebarSectionLabel {
        font-size: 10px;
        font-weight: 700;
        color: #94A3B8;
        letter-spacing: 1.2px;
        padding: 20px 24px 8px 24px;
    }

    QPushButton#SidebarBtn {
        text-align: left;
        padding: 11px 24px;
        border: none;
        border-radius: 10px;
        margin: 2px 14px;
        font-size: 13px;
        font-weight: 500;
        color: #64748B;
        background: transparent;
    }

    QPushButton#SidebarBtn:hover {
        background-color: #F1F5F9;
        color: #2563EB;
    }

    QPushButton#SidebarBtnActive {
        text-align: left;
        padding: 11px 24px;
        border: none;
        border-radius: 10px;
        margin: 2px 14px;
        font-size: 13px;
        font-weight: 600;
        color: #2563EB;
        background-color: #EFF6FF;
    }

    #UserPanel {
        border-top: 1px solid #E8ECF4;
        padding: 14px 20px;
        margin-top: 8px;
    }

    #UserName {
        font-size: 13px;
        font-weight: 600;
        color: #0F172A;
    }

    #UserRole {
        font-size: 11px;
        color: #94A3B8;
    }

    /* ════════════════════════════════════════
       PAGE HEADER
       ════════════════════════════════════════ */
    #PageTitle {
        font-size: 22px;
        font-weight: 700;
        color: #0F172A;
        letter-spacing: -0.4px;
    }

    #PageSubtitle {
        font-size: 13px;
        color: #64748B;
        letter-spacing: 0.1px;
    }

    /* ════════════════════════════════════════
       CARDS
       ════════════════════════════════════════ */
    #Card {
        background-color: #FFFFFF;
        border: 1px solid #E8ECF4;
        border-radius: 12px;
        padding: 24px;
    }

    #MetricCard {
        background-color: #FFFFFF;
        border: 1px solid #E8ECF4;
        border-radius: 12px;
        padding: 24px;
        min-height: 110px;
    }

    #MetricValue {
        font-size: 30px;
        font-weight: 700;
        color: #0F172A;
        letter-spacing: -0.5px;
    }

    #MetricLabel {
        font-size: 12px;
        color: #64748B;
        font-weight: 500;
        letter-spacing: 0.3px;
    }

    #SectionTitle {
        font-size: 13px;
        font-weight: 700;
        color: #2563EB;
        letter-spacing: 0.8px;
    }

    /* ════════════════════════════════════════
       FORM CONTROLS
       ════════════════════════════════════════ */
    QLineEdit, QComboBox, QDateEdit, QSpinBox, QTimeEdit {
        padding: 9px 14px;
        border: 1.5px solid #D5DAE5;
        border-radius: 8px;
        background-color: #FFFFFF;
        font-size: 13px;
        color: #374151;
        min-height: 22px;
        selection-background-color: #DBEAFE;
    }

    QLineEdit:focus, QComboBox:focus, QDateEdit:focus,
    QSpinBox:focus, QTimeEdit:focus {
        border: 2px solid #2563EB;
        padding: 8px 13px;
    }

    QLineEdit:disabled {
        background-color: #F8F9FC;
        color: #9CA3AF;
        border-color: #E8ECF4;
    }

    QLineEdit::placeholder {
        color: #94A3B8;
    }

    QComboBox {
        padding-right: 28px;
    }

    QComboBox::drop-down {
        border: none;
        width: 28px;
    }

    QComboBox::down-arrow {
        width: 10px;
        height: 10px;
    }

    QComboBox QAbstractItemView {
        background-color: #FFFFFF;
        border: 1.5px solid #D5DAE5;
        border-radius: 8px;
        selection-background-color: #EFF6FF;
        selection-color: #2563EB;
        padding: 4px;
        outline: none;
    }

    QComboBox QAbstractItemView::item {
        padding: 8px 14px;
        min-height: 28px;
    }

    QDateEdit::drop-down {
        border: none;
        width: 28px;
    }

    QLabel#FieldLabel {
        font-size: 12px;
        font-weight: 600;
        color: #374151;
        margin-bottom: 2px;
        letter-spacing: 0.2px;
    }

    /* ════════════════════════════════════════
       BUTTONS
       ════════════════════════════════════════ */
    QPushButton#PrimaryBtn {
        background-color: #2563EB;
        color: #FFFFFF;
        border: none;
        border-radius: 8px;
        padding: 10px 22px;
        font-weight: 600;
        font-size: 13px;
        letter-spacing: 0.2px;
    }

    QPushButton#PrimaryBtn:hover {
        background-color: #1D4ED8;
    }

    QPushButton#PrimaryBtn:pressed {
        background-color: #1E40AF;
    }

    QPushButton#PrimaryBtn:disabled {
        background-color: #93C5FD;
    }

    QPushButton#SecondaryBtn {
        background-color: #FFFFFF;
        color: #374151;
        border: 1.5px solid #D5DAE5;
        border-radius: 8px;
        padding: 10px 22px;
        font-weight: 500;
        font-size: 13px;
    }

    QPushButton#SecondaryBtn:hover {
        background-color: #F1F5F9;
        border-color: #94A3B8;
    }

    QPushButton#SecondaryBtn:disabled {
        color: #CBD5E1;
        border-color: #E8ECF4;
    }

    QPushButton#DangerBtn {
        background-color: #FFFFFF;
        color: #DC2626;
        border: 1.5px solid #FECACA;
        border-radius: 8px;
        padding: 10px 22px;
        font-weight: 500;
        font-size: 13px;
    }

    QPushButton#DangerBtn:hover {
        background-color: #FEF2F2;
        border-color: #DC2626;
    }

    QPushButton#DangerBtn:disabled {
        color: #CBD5E1;
        border-color: #E8ECF4;
    }

    QPushButton#SuccessBtn {
        background-color: #059669;
        color: #FFFFFF;
        border: none;
        border-radius: 8px;
        padding: 10px 22px;
        font-weight: 600;
        font-size: 13px;
    }

    QPushButton#SuccessBtn:hover {
        background-color: #047857;
    }

    QPushButton#IconBtn {
        background: transparent;
        border: none;
        padding: 6px;
        border-radius: 6px;
        font-size: 14px;
    }

    QPushButton#IconBtn:hover {
        background-color: #F1F5F9;
    }

    /* ════════════════════════════════════════
       TABLES
       ════════════════════════════════════════ */
    QTableWidget {
        background-color: #FFFFFF;
        border: none;
        gridline-color: transparent;
        selection-background-color: #EFF6FF;
        selection-color: #1E293B;
        font-size: 13px;
        alternate-background-color: #FAFBFE;
    }

    QTableWidget::item {
        padding: 12px 14px;
        border-bottom: 1px solid #F1F5F9;
    }

    QTableWidget::item:selected {
        background-color: #EFF6FF;
    }

    QHeaderView::section {
        background-color: #FAFBFE;
        color: #64748B;
        font-weight: 600;
        font-size: 11px;
        letter-spacing: 0.8px;
        padding: 14px 14px;
        border: none;
        border-bottom: 1.5px solid #E8ECF4;
    }

    QTableWidget QTableCornerButton::section {
        background-color: #FAFBFE;
        border: none;
    }

    /* ════════════════════════════════════════
       SCROLLBARS
       ════════════════════════════════════════ */
    QScrollBar:vertical {
        border: none;
        background: transparent;
        width: 6px;
        margin: 4px 2px;
    }

    QScrollBar::handle:vertical {
        background: #CBD5E1;
        border-radius: 3px;
        min-height: 40px;
    }

    QScrollBar::handle:vertical:hover {
        background: #94A3B8;
    }

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0;
    }

    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
        background: transparent;
    }

    QScrollBar:horizontal {
        border: none;
        background: transparent;
        height: 6px;
        margin: 2px 4px;
    }

    QScrollBar::handle:horizontal {
        background: #CBD5E1;
        border-radius: 3px;
        min-width: 40px;
    }

    QScrollBar::handle:horizontal:hover {
        background: #94A3B8;
    }

    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
        width: 0;
    }

    QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
        background: transparent;
    }

    /* ════════════════════════════════════════
       STATUS BADGES
       ════════════════════════════════════════ */
    QLabel#StatusActive {
        background-color: #DCFCE7;
        color: #16A34A;
        border-radius: 10px;
        padding: 4px 14px;
        font-size: 11px;
        font-weight: 600;
    }

    QLabel#StatusTerminated {
        background-color: #F1F5F9;
        color: #64748B;
        border-radius: 10px;
        padding: 4px 14px;
        font-size: 11px;
        font-weight: 600;
    }

    QLabel#StatusLate {
        background-color: #FEF3C7;
        color: #D97706;
        border-radius: 10px;
        padding: 4px 14px;
        font-size: 11px;
        font-weight: 600;
    }

    /* ════════════════════════════════════════
       SEARCH
       ════════════════════════════════════════ */
    QLineEdit#SearchInput {
        padding: 9px 14px;
        border: 1.5px solid #D5DAE5;
        border-radius: 8px;
        background-color: #FFFFFF;
        font-size: 13px;
        min-width: 200px;
    }

    QLineEdit#SearchInput:focus {
        border: 2px solid #2563EB;
        padding: 8px 13px;
    }

    /* ════════════════════════════════════════
       PAGINATION
       ════════════════════════════════════════ */
    QPushButton#PageBtn {
        min-width: 34px;
        min-height: 34px;
        max-width: 34px;
        max-height: 34px;
        border: 1.5px solid #D5DAE5;
        border-radius: 8px;
        background: #FFFFFF;
        color: #374151;
        font-size: 12px;
        font-weight: 500;
    }

    QPushButton#PageBtn:hover {
        background-color: #F1F5F9;
        border-color: #2563EB;
        color: #2563EB;
    }

    QPushButton#PageBtn:disabled {
        color: #CBD5E1;
        border-color: #E8ECF4;
    }

    QPushButton#PageBtnActive {
        min-width: 34px;
        min-height: 34px;
        max-width: 34px;
        max-height: 34px;
        border: none;
        border-radius: 8px;
        background: #2563EB;
        color: #FFFFFF;
        font-size: 12px;
        font-weight: 600;
    }

    /* ════════════════════════════════════════
       SCROLL AREAS (transparent)
       ════════════════════════════════════════ */
    QScrollArea {
        border: none;
        background: transparent;
    }

    QScrollArea > QWidget > QWidget {
        background: transparent;
    }

    /* ════════════════════════════════════════
       TAB WIDGET
       ════════════════════════════════════════ */
    QTabWidget::pane {
        border: none;
    }

    QTabBar::tab {
        padding: 10px 22px;
        border: none;
        margin-right: 4px;
        color: #64748B;
        font-weight: 500;
        border-bottom: 2px solid transparent;
        background: transparent;
    }

    QTabBar::tab:selected {
        color: #2563EB;
        border-bottom: 2px solid #2563EB;
    }

    QTabBar::tab:hover {
        color: #2563EB;
    }

    /* ════════════════════════════════════════
       TOOLTIPS
       ════════════════════════════════════════ */
    QToolTip {
        background-color: #0F172A;
        color: #FFFFFF;
        border: none;
        border-radius: 6px;
        padding: 8px 12px;
        font-size: 12px;
    }

    /* ════════════════════════════════════════
       MESSAGE BOX
       ════════════════════════════════════════ */
    QMessageBox {
        background-color: #FFFFFF;
    }

    QMessageBox QPushButton {
        padding: 8px 24px;
        border-radius: 8px;
        min-width: 80px;
    }

    /* ════════════════════════════════════════
       GROUP BOX
       ════════════════════════════════════════ */
    QGroupBox {
        border: 1.5px solid #E8ECF4;
        border-radius: 10px;
        margin-top: 14px;
        padding-top: 22px;
        font-weight: 600;
        color: #374151;
    }

    QGroupBox::title {
        subcontrol-origin: margin;
        left: 18px;
        padding: 0 10px;
    }

    /* ════════════════════════════════════════
       LIST WIDGET
       ════════════════════════════════════════ */
    QListWidget {
        border: 1.5px solid #D5DAE5;
        border-radius: 8px;
        padding: 4px;
        background-color: #FFFFFF;
    }

    QListWidget::item {
        padding: 10px 14px;
        border-bottom: 1px solid #F1F5F9;
        font-size: 13px;
    }

    QListWidget::item:selected {
        background-color: #EFF6FF;
        color: #2563EB;
    }

    /* ════════════════════════════════════════
       CHECKBOX
       ════════════════════════════════════════ */
    QCheckBox {
        font-size: 13px;
        color: #374151;
        spacing: 8px;
    }

    QCheckBox::indicator {
        width: 18px;
        height: 18px;
        border: 1.5px solid #D5DAE5;
        border-radius: 4px;
        background: #FFFFFF;
    }

    QCheckBox::indicator:checked {
        background: #2563EB;
        border-color: #2563EB;
    }

    /* ════════════════════════════════════════
       FRAME SEPARATOR
       ════════════════════════════════════════ */
    QFrame[frameShape="5"] {
        color: #E8ECF4;
    }

    QFrame[frameShape="4"] {
        color: #E8ECF4;
    }
    """
