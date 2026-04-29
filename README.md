# Hospital Management System

A fully functional, professional, modern, high-quality Desktop Application built with Python, CustomTkinter, and MySQL.

## Features
- **Premium UI/UX**: Designed with CustomTkinter for a modern dark/light mode experience.
- **Authentication**: Role-based login system (Admin, Receptionist, Doctor).
- **Dashboard**: Real-time stats and quick action shortcuts.
- **Patient Management**: Full CRUD capabilities for patient records.
- **Doctor Management**: Full CRUD capabilities for doctor details and fees.
- **Appointment System**: Book, reschedule, and manage appointment statuses.
- **Medical Records**: Track patient diagnoses, treatments, and notes.
- **Billing System**: Generate invoices, mark payments, and print receipts.
- **Reports**: Generate daily, monthly, and revenue reports dynamically.
- **Settings**: Change UI themes, update passwords, and backup the database.

## Prerequisites
- Python 3.8+
- MySQL Server (e.g., XAMPP, WAMP, or standalone MySQL)
- `mysqldump` available in system PATH (for database backups)

## How to Run

1. **Clone the repository or extract the project files:**
   ```bash
   cd hospital_app
   ```

2. **Install Required Packages:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set Up the Database:**
   - Open your MySQL command line or a tool like phpMyAdmin/MySQL Workbench.
   - Run the SQL script to create the schema and insert the default admin user:
     ```bash
     mysql -u root -p < database.sql
     ```
   - Make sure your database credentials match the defaults in `app/services/db.py` (Default: user=`root`, password=``).

4. **Run the Application:**
   ```bash
   python app/main.py
   ```

5. **Login Credentials:**
   - **Username**: admin
   - **Password**: admin123

## Screenshots Guide

If you need to capture screenshots for your university project presentation, follow these steps:
1. **Login Screen**: Launch the app, capture the centered login modal with the title and inputs.
2. **Dashboard**: Login as admin. Capture the main window showing the sidebar, top statistics cards (Patients, Doctors, Revenue), and Quick Actions.
3. **Data Management**: Go to "Patients" or "Doctors". Add a sample record, then capture the table view showing the populated data.
4. **Appointments**: Book an appointment, then capture the "Appointments" table to show the 'Scheduled' status.
5. **Billing & Receipt**: Go to "Billing", generate a bill, click "Print Receipt" and capture the receipt popup window.
6. **Reports**: Go to "Reports", generate a "Daily Report" and capture the formatted text area.
7. **Settings**: Show the theme switcher by changing to 'Light' mode, capture, and switch back.

## Testing
Run the unit tests using `pytest` or `unittest`:
```bash
pytest tests/
# OR
python -m unittest discover -s tests
```

## Architecture
This application strictly follows an **MVC (Model-View-Controller)** pattern:
- `views/`: CustomTkinter UI components.
- `services/`: Business logic, authentication, and database interaction.
- `models/`: Data structures representing system entities.

Designed for scalability, ease of use, and professional deployment.
