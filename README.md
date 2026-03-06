# Texvalley-HR: QR-Based Employee Attendance Management System

Texvalley-HR is a premium desktop application designed for efficient employee management, featuring QR-code based attendance tracking, leave management, and comprehensive reporting. Built with Python and PySide6, it offers a modern, high-DPI interface with a robust SQLite backend.

## 🚀 Features

- **Employee Management**: Comprehensive database for tracking employee details.
- **QR-Based Attendance**: Fast and secure attendance logging using QR code scanning.
- **Leave Management**: Interactive calendar for scheduling and tracking various leave types.
- **Dashboard & Analytics**: Real-time visual insights into attendance and HR metrics.
- **Exportable Reports**: Generate attendance and employee reports in Excel format.
- **Modern UI**: Sleek, responsive design with dynamic themes and high-DPI support.

## 🛠️ Tech Stack

- **Core**: Python 3.x
- **UI Framework**: PySide6 (Qt for Python)
- **Database**: SQLAlchemy with SQLite
- **Utilities**: OpenCV for QR scanning, OpenPyXL for Excel exports, ReportLab for PDF generation.

## 📋 Prerequisites

Before you begin, ensure you have the following installed:
- **Python 3.9+**
- **Pip** (Python package installer)
- A webcam (for QR code scanning functionality)

## 🔧 Setup & Installation

Follow these steps to set up the project locally:

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd "texvalley employee HR management"
   ```

2. **Create a virtual environment**:
   ```bash
   # macOS/Linux
   python3 -m venv .venv
   source .venv/bin/activate

   # Windows
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the Database**:
   The application will automatically create the `attendance_pro.db` SQLite database on its first run if it doesn't already exist.

## 🏃 Running the Application

To launch the Texvalley-HR management system, run:

```bash
python main.py
```

## 📁 Project Structure

- `main.py`: Application entry point.
- `ui/`: Contains all UI components and pages (Dashboard, Employees, Attendance, etc.).
- `services/`: Business logic and data processing services.
- `database/`: Database models and connection management.
- `resources/`: Application assets like icons and stylesheets.

---
*Developed for Texvalley HR Management.*
