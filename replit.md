# Medical Appointment Scheduler

## Overview
A comprehensive medical appointment scheduling platform similar to Oladoc and Marham. Built with Python Flask and PostgreSQL, featuring patient and doctor portals with professional medical-themed UI.

## Recent Changes
- **2025-11-22**: Initial project setup with Flask, SQLAlchemy, and PostgreSQL integration

## Project Architecture

### Technology Stack
- **Backend**: Flask (Python)
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: Flask-Login with role-based access (Patient/Doctor)
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla), Bootstrap 5
- **Forms**: Flask-WTF with validation

### Project Structure
```
/
├── app.py                 # Main Flask application
├── models.py              # Database models
├── forms.py               # WTForms for validation
├── seed_data.py           # Database seeding script
├── requirements.txt       # Python dependencies
├── templates/             # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── patient_dashboard.html
│   ├── doctor_dashboard.html
│   ├── doctors.html
│   ├── doctor_profile.html
│   └── book_appointment.html
└── static/
    ├── css/              # Stylesheets
    ├── js/               # JavaScript files
    └── images/           # Images and assets

```

### Database Schema
- **Users**: User accounts with role (patient/doctor)
- **Patients**: Patient profiles and medical info
- **Doctors**: Doctor profiles with specialization, qualifications
- **Specializations**: Medical specializations catalog
- **Appointments**: Appointment bookings with status
- **TimeSlots**: Doctor availability management
- **Reviews**: Patient reviews for doctors

## Features
1. User authentication with patient/doctor roles
2. Professional home page with specializations and top doctors
3. Patient dashboard with appointments and medical history
4. Doctor dashboard with schedule and availability management
5. Doctor directory with advanced search and filters
6. Appointment booking with time slot selection
7. Doctor profiles with reviews and ratings
8. Time slot management by day and time blocks
9. Responsive medical-themed UI

## User Preferences
- Professional medical design similar to Oladoc/Marham
- Time slots: morning, afternoon, evening blocks
- Specializations must be comprehensive
- Real appointment data (no mocks)
