# MediCare - Medical Appointment Scheduler

A comprehensive medical appointment scheduling platform built with Flask and PostgreSQL, similar to Oladoc and Marham. This application connects patients with verified healthcare professionals and enables seamless online appointment booking.

## Features

### For Patients
- **User Registration & Login**: Create an account and manage your health journey
- **Find Doctors**: Search and filter doctors by specialization, experience, ratings, and consultation fees
- **Book Appointments**: Select preferred time slots and book appointments instantly
- **Patient Dashboard**: View upcoming appointments, medical history, and manage profile
- **Doctor Reviews**: Rate and review doctors after completed appointments
- **Profile Management**: Update personal information, medical history, and blood group

### For Doctors
- **Doctor Registration**: Sign up and create a professional profile
- **Doctor Dashboard**: View today's appointments, patient queue, and earnings
- **Time Slot Management**: Set availability by day and time blocks
- **Appointment Management**: Confirm, complete, or cancel appointments
- **Profile Setup**: Add qualifications, specialization, clinic details, and consultation fees
- **Patient Management**: Track total patients and reviews

### General Features
- **Professional Medical UI**: Clean, modern design with medical theme
- **Responsive Design**: Works seamlessly on desktop, tablet, and mobile
- **12 Medical Specializations**: Cardiology, Dermatology, Pediatrics, Orthopedics, Gynecology, ENT, Neurology, Psychiatry, General Physician, Dentistry, Ophthalmology, Urology
- **Role-Based Access Control**: Separate dashboards for patients and doctors
- **Secure Authentication**: Password hashing and session management
- **Real-time Status Updates**: Track appointment status (pending, confirmed, completed, cancelled)

## Technology Stack

- **Backend**: Flask (Python web framework)
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: Flask-Login with Werkzeug password hashing
- **Forms**: Flask-WTF with validation
- **Frontend**: HTML5, CSS3, Bootstrap 5, Font Awesome
- **JavaScript**: Vanilla JS for interactive components

## Installation

1. **Clone the repository** (or access on Replit)

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Database Setup**:
The PostgreSQL database is already configured via environment variables. Run the seed script to populate sample data:
```bash
python seed_data.py
```

4. **Run the application**:
```bash
python app.py
```

The application will be available at http://localhost:5000

## Test Accounts

After running the seed script, you can use these test accounts:

**Patient Account:**
- Email: patient@test.com
- Password: patient123

**Doctor Account:**
- Email: ahmed.khan@medicare.com
- Password: doctor123

## Project Structure

```
/
├── app.py                      # Main Flask application
├── models.py                   # Database models
├── forms.py                    # WTForms for validation
├── seed_data.py               # Database seeding script
├── requirements.txt           # Python dependencies
├── templates/                 # HTML templates
│   ├── base.html             # Base template with navbar
│   ├── index.html            # Home page
│   ├── login.html            # Login page
│   ├── register.html         # Registration page
│   ├── patient_dashboard.html
│   ├── doctor_dashboard.html
│   ├── doctors.html          # Doctor directory
│   ├── doctor_profile.html
│   ├── book_appointment.html
│   ├── manage_timeslots.html
│   ├── patient_profile.html
│   ├── doctor_profile_setup.html
│   └── add_review.html
└── static/
    └── css/
        └── style.css          # Custom styling
```

## Database Schema

### Main Tables:
- **users**: User accounts with role (patient/doctor)
- **patients**: Patient profiles and medical information
- **doctors**: Doctor profiles with specialization and qualifications
- **specializations**: Medical specialization catalog
- **appointments**: Appointment bookings with status tracking
- **time_slots**: Doctor availability management
- **reviews**: Patient reviews for doctors

## Key Features Implementation

### Authentication & Authorization
- Secure password hashing using Werkzeug
- Session-based authentication with Flask-Login
- Role-based access control for patient and doctor routes
- Protected routes with @login_required decorator

### Appointment Booking System
- Real-time availability checking
- Time slot management by doctors
- Multiple appointment statuses (pending, confirmed, completed, cancelled)
- Booking with symptom description

### Search & Filter
- Search doctors by name
- Filter by specialization
- Filter by consultation fee range
- Sort by ratings and reviews

### Rating & Review System
- Patients can review completed appointments
- 5-star rating system
- Dynamic doctor rating calculation
- Review comments display on doctor profiles

## Environment Variables

The following environment variables are configured:
- `DATABASE_URL`: PostgreSQL database connection string
- `SESSION_SECRET`: Flask session secret key
- `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`, `PGDATABASE`: PostgreSQL credentials

## Sample Data

The seed script includes:
- 12 medical specializations
- 6 sample doctors across different specialties
- Pre-configured time slots for each doctor
- 1 test patient account
- Realistic data including qualifications, fees, and ratings

## Future Enhancements

- Online consultation via video call integration
- Payment gateway integration (Stripe/PayPal)
- SMS and email notifications for appointments
- Prescription management system
- Medical record upload functionality
- Advanced analytics for doctors
- Multi-language support
- Mobile app development

## Security Features

- Password hashing with Werkzeug
- CSRF protection via Flask-WTF
- SQL injection prevention via SQLAlchemy ORM
- Secure session management
- Environment-based configuration

## Contributing

This is a demo project. For production use, consider:
1. Using a production WSGI server (Gunicorn, uWSGI)
2. Implementing comprehensive testing
3. Adding rate limiting for API endpoints
4. Implementing email verification
5. Adding two-factor authentication
6. Using environment-specific configurations

## License

This project is created for educational and demonstration purposes.

## Contact

For any queries or support, please contact the development team.

---

Built with ❤️ using Flask and PostgreSQL
