import os
import json
from flask import Flask, render_template, redirect, url_for, flash, request, session, Response, stream_with_context, jsonify

from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Patient, Doctor, Specialization, Appointment, TimeSlot, Review
from forms import RegistrationForm, LoginForm, PatientProfileForm, DoctorProfileForm, AppointmentForm, TimeSlotForm, ReviewForm
from datetime import datetime, date, time, timedelta
from sqlalchemy import or_, and_, func

# ✅ AI TRIAGE IMPORT
from triage_ai import ai_triage, ai_triage_streaming

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Database configuration - supports both local SQLite and Render PostgreSQL
database_url = os.environ.get('DATABASE_URL')
if database_url:
    # Production: Use PostgreSQL from Render
    # Render uses postgres:// but SQLAlchemy needs postgresql://
    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
else:
    # Local development: Use SQLite
    base_dir = os.path.abspath(os.path.dirname(__file__))
    default_db_path = os.path.join(base_dir, 'instance', 'medical_app.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{default_db_path}?timeout=30'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

with app.app_context():
    db.create_all()

# ==================== ROUTES ====================

@app.route('/')
def index():
    specializations = Specialization.query.limit(8).all()
    top_doctors = Doctor.query.filter_by(is_verified=True).order_by(Doctor.rating.desc()).limit(6).all()
    return render_template('index.html', specializations=specializations, top_doctors=top_doctors)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            email=form.email.data,
            full_name=form.full_name.data,
            phone=form.phone.data,
            role=form.role.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.flush()
        
        if form.role.data == 'patient':
            patient = Patient(user_id=user.id)
            db.session.add(patient)
        else:
            # ✨ AUTO-CREATE DOCTOR PROFILE WITH VERIFICATION ✨
            session['pending_doctor_setup'] = user.id
            # Create a basic doctor profile immediately with auto-verification
            doctor = Doctor(
                user_id=user.id,
                specialization_id=1,  # ✅ FIXED: must provide a specialization
                is_verified=True,
                rating=0.0,
                total_reviews=0,
                total_patients=0
            )
            db.session.add(doctor)
        
        db.session.commit()
        flash('Registration successful! Please log in.', 'success')
        
        if form.role.data == 'doctor':
            flash('Please complete your doctor profile to activate your account.', 'info')
        
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            next_page = request.args.get('next')
            
            if user.role == 'patient':
                return redirect(next_page) if next_page else redirect(url_for('patient_dashboard'))
            else:
                return redirect(next_page) if next_page else redirect(url_for('doctor_dashboard'))
        else:
            flash('Invalid email or password', 'danger')
    
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

# ================= PATIENT ROUTES =================

@app.route('/patient/dashboard')
@login_required
def patient_dashboard():
    if current_user.role != 'patient':
        flash('Access denied', 'danger')
        return redirect(url_for('index'))
    
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    upcoming_appointments = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        Appointment.appointment_date >= date.today(),
        Appointment.status != 'cancelled'
    ).order_by(Appointment.appointment_date, Appointment.appointment_time).all()
    
    past_appointments = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        or_(
            Appointment.appointment_date < date.today(),
            Appointment.status == 'completed'
        )
    ).order_by(Appointment.appointment_date.desc()).limit(10).all()
    
    return render_template(
        'patient_dashboard.html',
        patient=patient,
        upcoming_appointments=upcoming_appointments,
        past_appointments=past_appointments
    )

@app.route('/patient/profile', methods=['GET', 'POST'])
@login_required
def patient_profile():
    if current_user.role != 'patient':
        flash('Access denied', 'danger')
        return redirect(url_for('index'))
    
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    form = PatientProfileForm(obj=patient)
    
    if form.validate_on_submit():
        patient.date_of_birth = form.date_of_birth.data
        patient.gender = form.gender.data
        patient.blood_group = form.blood_group.data
        patient.address = form.address.data
        patient.medical_history = form.medical_history.data
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('patient_dashboard'))
    
    return render_template('patient_profile.html', form=form, patient=patient)

# ================= AI TRIAGE ASSISTANT =================

# ================= AI TRIAGE ASSISTANT =================

# ================= AI TRIAGE ASSISTANT =================

@app.route('/ai-triage', methods=['GET'])
@login_required
def ai_triage_assistant():
    """Show the AI triage page"""
    return render_template('ai_triage.html')

@app.route('/ai-triage/stream', methods=['POST'])
@login_required
def ai_triage_stream():
    """Streaming endpoint for real-time AI responses"""
    symptoms = request.json.get('symptoms', '')
    
    def generate():
        for chunk in ai_triage_streaming(symptoms):
            yield f"data: {chunk}\n\n"
    
    return Response(
        stream_with_context(generate()),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no'
        }
    )

@app.route('/ai-triage/get-doctors', methods=['POST'])
@login_required
def get_recommended_doctors():
    """Get recommended doctors based on symptoms"""
    from triage_ai import get_specialization_from_symptoms
    
    symptoms = request.json.get('symptoms', '')
    
    # Determine which specialization is needed
    specialization_name = get_specialization_from_symptoms(symptoms)
    
    # Find doctors with that specialization
    specialization = Specialization.query.filter(
        Specialization.name.ilike(f"%{specialization_name}%")
    ).first()
    
    recommended_doctors = []
    if specialization:
        doctors = Doctor.query.filter_by(
            specialization_id=specialization.id,
            is_verified=True
        ).order_by(Doctor.rating.desc()).limit(5).all()
        
        # Format doctor data
        for doctor in doctors:
            recommended_doctors.append({
                'id': doctor.id,
                'name': doctor.user.full_name,
                'specialization': doctor.specialization.name,
                'experience': doctor.experience_years,
                'rating': round(doctor.rating, 1),
                'reviews': doctor.total_reviews,
                'fee': doctor.consultation_fee,
                'clinic': doctor.clinic_name,
                'phone': doctor.user.phone
            })
    
    return jsonify({
        'success': True,
        'specialization': specialization_name,
        'doctors': recommended_doctors
    })

# ================= DOCTOR ROUTES =================

@app.route('/doctors')
def doctors():
    specializations = Specialization.query.all()
    doctors_list = Doctor.query.filter_by(is_verified=True).all()
    return render_template('doctors.html', doctors=doctors_list, specializations=specializations)

@app.route('/doctor/<int:doctor_id>')
def doctor_profile(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    reviews = Review.query.filter_by(doctor_id=doctor_id).order_by(Review.created_at.desc()).limit(10).all()
    
    timeslots = [
        {'day': 'Monday', 'time': '9:00 AM - 1:00 PM', 'available': True},
        {'day': 'Monday', 'time': '3:00 PM - 7:00 PM', 'available': True},
        {'day': 'Tuesday', 'time': '9:00 AM - 1:00 PM', 'available': True},
        {'day': 'Tuesday', 'time': '3:00 PM - 7:00 PM', 'available': True},
        {'day': 'Wednesday', 'time': '9:00 AM - 1:00 PM', 'available': True},
        {'day': 'Thursday', 'time': '9:00 AM - 1:00 PM', 'available': True},
        {'day': 'Thursday', 'time': '3:00 PM - 7:00 PM', 'available': True},
        {'day': 'Friday', 'time': '9:00 AM - 1:00 PM', 'available': True},
        {'day': 'Saturday', 'time': '10:00 AM - 2:00 PM', 'available': True},
    ]
    
    return render_template('doctor_profile.html', doctor=doctor, reviews=reviews, timeslots=timeslots)

@app.route('/doctor/dashboard')
@login_required
def doctor_dashboard():
    if current_user.role != 'doctor':
        flash('Access denied', 'danger')
        return redirect(url_for('index'))
    
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if not doctor:
        flash('Please complete your doctor profile first.', 'warning')
        return redirect(url_for('doctor_profile_setup'))
    
    today_appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.appointment_date == date.today()
    ).order_by(Appointment.appointment_time).all()
    
    upcoming_appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.appointment_date > date.today(),
        Appointment.status != 'cancelled'
    ).order_by(Appointment.appointment_date, Appointment.appointment_time).limit(10).all()
    
    stats = {
        'total_appointments': Appointment.query.filter_by(doctor_id=doctor.id).count(),
        'pending_appointments': Appointment.query.filter_by(doctor_id=doctor.id, status='pending').count(),
        'completed_today': Appointment.query.filter(
            Appointment.doctor_id == doctor.id,
            Appointment.appointment_date == date.today(),
            Appointment.status == 'completed'
        ).count(),
        'earnings_today': db.session.query(func.sum(Appointment.fee_paid)).filter(
            Appointment.doctor_id == doctor.id,
            Appointment.appointment_date == date.today(),
            Appointment.status == 'completed'
        ).scalar() or 0
    }
    
    return render_template(
        'doctor_dashboard.html',
        doctor=doctor,
        today_appointments=today_appointments,
        upcoming_appointments=upcoming_appointments,
        stats=stats
    )

@app.route('/doctor/profile/setup', methods=['GET', 'POST'])
@login_required
def doctor_profile_setup():
    if current_user.role != 'doctor':
        flash('Access denied', 'danger')
        return redirect(url_for('index'))
    
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    form = DoctorProfileForm(obj=doctor)
    form.specialization_id.choices = [(s.id, s.name) for s in Specialization.query.all()]
    
    if form.validate_on_submit():
        if not doctor:
            doctor = Doctor(user_id=current_user.id)
            db.session.add(doctor)
        
        doctor.specialization_id = form.specialization_id.data
        doctor.qualification = form.qualification.data
        doctor.experience_years = form.experience_years.data
        doctor.consultation_fee = form.consultation_fee.data
        doctor.clinic_name = form.clinic_name.data
        doctor.clinic_address = form.clinic_address.data
        doctor.pmdc_number = form.pmdc_number.data
        doctor.about = form.about.data
        doctor.is_verified = True
        
        db.session.commit()
        flash('Doctor profile updated successfully! Your profile is now visible to patients.', 'success')
        return redirect(url_for('doctor_dashboard'))
    
    return render_template('doctor_profile_setup.html', form=form, doctor=doctor)

# ================= APPOINTMENT ROUTES =================

@app.route('/book-appointment/<int:doctor_id>', methods=['GET', 'POST'])
@login_required
def book_appointment(doctor_id):
    if current_user.role != 'patient':
        flash('Only patients can book appointments', 'danger')
        return redirect(url_for('index'))
    
    doctor = Doctor.query.get_or_404(doctor_id)
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    form = AppointmentForm()
    
    if form.validate_on_submit():
        appointment = Appointment(
            patient_id=patient.id,
            doctor_id=doctor.id,
            appointment_date=form.appointment_date.data,
            appointment_time=form.appointment_time.data,
            symptoms=form.symptoms.data,
            status='pending',
            fee_paid=doctor.consultation_fee
        )
        db.session.add(appointment)
        db.session.commit()
        flash('Appointment booked successfully! Waiting for doctor confirmation.', 'success')
        return redirect(url_for('patient_dashboard'))
    
    return render_template('book_appointment.html', doctor=doctor, form=form)

@app.route('/appointment/<int:appointment_id>')
@login_required
def appointment_details(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    
    if current_user.role == 'patient':
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if appointment.patient_id != patient.id:
            flash('Access denied', 'danger')
            return redirect(url_for('patient_dashboard'))
    elif current_user.role == 'doctor':
        doctor = Doctor.query.filter_by(user_id=current_user.id).first()
        if appointment.doctor_id != doctor.id:
            flash('Access denied', 'danger')
            return redirect(url_for('doctor_dashboard'))
    
    return render_template('appointment_details.html', appointment=appointment)

@app.route('/appointment/<int:appointment_id>/cancel', methods=['POST'])
@login_required
def cancel_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    
    if current_user.role == 'patient':
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if appointment.patient_id != patient.id:
            flash('Access denied', 'danger')
            return redirect(url_for('patient_dashboard'))
    elif current_user.role == 'doctor':
        doctor = Doctor.query.filter_by(user_id=current_user.id).first()
        if appointment.doctor_id != doctor.id:
            flash('Access denied', 'danger')
            return redirect(url_for('doctor_dashboard'))
    
    appointment.status = 'cancelled'
    db.session.commit()
    flash('Appointment cancelled successfully', 'success')
    
    if current_user.role == 'patient':
        return redirect(url_for('patient_dashboard'))
    else:
        return redirect(url_for('doctor_dashboard'))

@app.route('/appointment/<int:appointment_id>/confirm', methods=['POST'])
@login_required
def confirm_appointment(appointment_id):
    if current_user.role != 'doctor':
        flash('Access denied', 'danger')
        return redirect(url_for('index'))
    
    appointment = Appointment.query.get_or_404(appointment_id)
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if appointment.doctor_id != doctor.id:
        flash('Access denied', 'danger')
        return redirect(url_for('doctor_dashboard'))
    
    appointment.status = 'confirmed'
    db.session.commit()
    flash('Appointment confirmed successfully', 'success')
    return redirect(url_for('doctor_dashboard'))

@app.route('/appointment/<int:appointment_id>/complete', methods=['POST'])
@login_required
def complete_appointment(appointment_id):
    if current_user.role != 'doctor':
        flash('Access denied', 'danger')
        return redirect(url_for('index'))
    
    appointment = Appointment.query.get_or_404(appointment_id)
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if appointment.doctor_id != doctor.id:
        flash('Access denied', 'danger')
        return redirect(url_for('doctor_dashboard'))
    
    appointment.status = 'completed'
    db.session.commit()
    flash('Appointment marked as completed', 'success')
    return redirect(url_for('doctor_dashboard'))

# ================= REVIEW ROUTES =================

@app.route('/doctor/<int:doctor_id>/review', methods=['GET', 'POST'])
@login_required
def add_review(doctor_id):
    if current_user.role != 'patient':
        flash('Only patients can leave reviews', 'danger')
        return redirect(url_for('index'))
    
    doctor = Doctor.query.get_or_404(doctor_id)
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    form = ReviewForm()
    
    if form.validate_on_submit():
        review = Review(
            patient_id=patient.id,
            doctor_id=doctor_id,
            rating=form.rating.data,
            comment=form.comment.data
        )
        db.session.add(review)
        
        all_reviews = Review.query.filter_by(doctor_id=doctor_id).all()
        total_rating = sum([r.rating for r in all_reviews]) + form.rating.data
        doctor.rating = total_rating / (len(all_reviews) + 1)
        doctor.total_reviews = len(all_reviews) + 1
        
        db.session.commit()
        flash('Review submitted successfully!', 'success')
        return redirect(url_for('doctor_profile', doctor_id=doctor_id))
    
    return render_template('add_review.html', doctor=doctor, form=form)

# ================= TIME SLOT MANAGEMENT =================

@app.route('/doctor/timeslots', methods=['GET', 'POST'])
@login_required
def manage_timeslots():
    if current_user.role != 'doctor':
        flash('Access denied', 'danger')
        return redirect(url_for('index'))
    
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if not doctor:
        flash('Please complete your doctor profile first.', 'warning')
        return redirect(url_for('doctor_profile_setup'))
    
    form = TimeSlotForm()
    
    if form.validate_on_submit():
        timeslot = TimeSlot(
            doctor_id=doctor.id,
            day_of_week=form.day_of_week.data,
            start_time=form.start_time.data,
            end_time=form.end_time.data,
            is_available=form.is_available.data
        )
        db.session.add(timeslot)
        db.session.commit()
        flash('Time slot added successfully!', 'success')
        return redirect(url_for('manage_timeslots'))
    
    timeslots = TimeSlot.query.filter_by(doctor_id=doctor.id).all()
    return render_template('manage_timeslots.html', form=form, timeslots=timeslots, doctor=doctor)

@app.route('/timeslot/<int:timeslot_id>/delete', methods=['POST'])
@login_required
def delete_timeslot(timeslot_id):
    if current_user.role != 'doctor':
        flash('Access denied', 'danger')
        return redirect(url_for('index'))
    
    timeslot = TimeSlot.query.get_or_404(timeslot_id)
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if timeslot.doctor_id != doctor.id:
        flash('Access denied', 'danger')
        return redirect(url_for('manage_timeslots'))
    
    db.session.delete(timeslot)
    db.session.commit()
    flash('Time slot deleted successfully', 'success')
    return redirect(url_for('manage_timeslots'))

# ================= RUN =================

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=os.environ.get('FLASK_ENV') != 'production')

