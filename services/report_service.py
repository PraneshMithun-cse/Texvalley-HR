"""
Report Service — generate Excel and PDF attendance reports.
"""

import os
from datetime import datetime
from typing import List

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from database.db_manager import DatabaseManager


class ReportService:
    """Handles report generation in Excel and PDF formats."""

    def __init__(self, db: DatabaseManager):
        self.db = db

    def export_to_excel(self, data: List[dict], filepath: str,
                        title: str = "Attendance Report") -> bool:
        """Export attendance data to Excel file."""
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "Attendance Report"

            # Styles
            header_font = Font(name="Calibri", bold=True, size=12, color="FFFFFF")
            header_fill = PatternFill(start_color="3B82F6", end_color="3B82F6",
                                       fill_type="solid")
            header_alignment = Alignment(horizontal="center", vertical="center")
            thin_border = Border(
                left=Side(style="thin"), right=Side(style="thin"),
                top=Side(style="thin"), bottom=Side(style="thin")
            )

            # Title row
            ws.merge_cells("A1:H1")
            ws["A1"] = title
            ws["A1"].font = Font(name="Calibri", bold=True, size=16, color="3B82F6")
            ws["A1"].alignment = Alignment(horizontal="center")

            # Generated date
            ws.merge_cells("A2:H2")
            ws["A2"] = f"Generated: {datetime.now().strftime('%B %d, %Y %I:%M %p')}"
            ws["A2"].font = Font(name="Calibri", size=10, color="666666")
            ws["A2"].alignment = Alignment(horizontal="center")

            # Headers
            headers = ["Employee ID", "Name", "Department", "Date",
                       "Shift In", "Shift Out", "Working Hours", "Status"]
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=4, column=col)
                cell.value = header
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment
                cell.border = thin_border

            # Data rows
            for row_idx, record in enumerate(data, 5):
                values = [
                    record.get("emp_id", ""),
                    record.get("name", ""),
                    record.get("department", ""),
                    record.get("date", ""),
                    record.get("shift_in", "—"),
                    record.get("shift_out", "—"),
                    f"{record.get('working_hours', 0):.1f}h",
                    record.get("status", "")
                ]
                for col, value in enumerate(values, 1):
                    cell = ws.cell(row=row_idx, column=col)
                    cell.value = value
                    cell.border = thin_border
                    cell.alignment = Alignment(horizontal="center")

                    # Color late/absent status
                    if col == 8:
                        if value == "Late":
                            cell.font = Font(color="F59E0B")
                        elif value == "Absent":
                            cell.font = Font(color="EF4444")
                        else:
                            cell.font = Font(color="10B981")

            # Auto-width columns
            for col in range(1, 9):
                ws.column_dimensions[chr(64 + col)].width = 18

            wb.save(filepath)
            return True
        except Exception as e:
            print(f"Excel export error: {e}")
            return False

    def export_to_pdf(self, data: List[dict], filepath: str,
                      title: str = "Attendance Report") -> bool:
        """Export attendance data to PDF file."""
        try:
            doc = SimpleDocTemplate(
                filepath,
                pagesize=landscape(A4),
                rightMargin=30,
                leftMargin=30,
                topMargin=30,
                bottomMargin=30
            )

            styles = getSampleStyleSheet()
            elements = []

            # Title
            title_style = ParagraphStyle(
                "ReportTitle",
                parent=styles["Heading1"],
                fontSize=20,
                textColor=colors.HexColor("#3B82F6"),
                alignment=1,  # center
                spaceAfter=6
            )
            elements.append(Paragraph(title, title_style))

            # Generated date
            date_style = ParagraphStyle(
                "DateStyle",
                parent=styles["Normal"],
                fontSize=10,
                textColor=colors.HexColor("#666666"),
                alignment=1,
                spaceAfter=20
            )
            elements.append(Paragraph(
                f"Generated: {datetime.now().strftime('%B %d, %Y %I:%M %p')}",
                date_style
            ))

            # Build table data
            table_data = [
                ["Employee ID", "Name", "Department", "Date",
                 "Shift In", "Shift Out", "Hours", "Status"]
            ]

            for record in data:
                table_data.append([
                    record.get("emp_id", ""),
                    record.get("name", ""),
                    record.get("department", ""),
                    record.get("date", ""),
                    record.get("shift_in", "—"),
                    record.get("shift_out", "—"),
                    f"{record.get('working_hours', 0):.1f}h",
                    record.get("status", "")
                ])

            if len(table_data) == 1:
                table_data.append(["—"] * 8)

            # Create table
            col_widths = [80, 100, 90, 80, 70, 70, 60, 70]
            table = Table(table_data, colWidths=col_widths)

            table_style = TableStyle([
                # Header
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3B82F6")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 10),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                # Body
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 1), (-1, -1), 9),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.white, colors.HexColor("#F8FAFC")]),
                # Grid
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E5E7EB")),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ])
            table.setStyle(table_style)

            elements.append(table)
            elements.append(Spacer(1, 20))

            # Summary
            summary_style = ParagraphStyle(
                "Summary",
                parent=styles["Normal"],
                fontSize=10,
                textColor=colors.HexColor("#374151")
            )
            elements.append(Paragraph(
                f"Total Records: {len(data)} | Report by Texvalley-HR",
                summary_style
            ))

            doc.build(elements)
            return True
        except Exception as e:
            print(f"PDF export error: {e}")
            return False
