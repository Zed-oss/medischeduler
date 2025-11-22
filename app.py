import os
from flask import Flask, render_template, redirect, url_for, flash, request, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Patient, Doctor, Specialization, Appointment, TimeSlot, Review
from forms import RegistrationForm, LoginForm, PatientProfileForm, DoctorProfileForm, AppointmentForm, TimeSlotForm, ReviewForm
from datetime import datetime, date, time, timedelta
from sqlalchemy import or_, and_, func

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///medical_app.db')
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
            session['pending_doctor_setup'] = user.id
        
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
    
    return render_template('patient_dashboard.html', 
                         patient=patient, 
                         upcoming_appointments=upcoming_appointments,
                         past_appointments=past_appointments)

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
    
    return render_template('doctor_dashboard.html', 
                         doctor=doctor,
                         today_appointments=today_appointments,
                         upcoming_appointments=upcoming_appointments,
                         stats=stats)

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
        
        db.session.commit()
        flash('Doctor profile updated successfully!', 'success')
        return redirect(url_for('doctor_dashboard'))
    
    return render_template('doctor_profile_setup.html', form=form, doctor=doctor)

@app.route('/doctors')
def doctors():
    specialization_filter = request.args.get('specialization', type=int)
    search_query = request.args.get('search', '')
    min_fee = request.args.get('min_fee', type=float)
    max_fee = request.args.get('max_fee', type=float)
    
    query = Doctor.query.join(User).filter(Doctor.is_verified == True)
    
    if specialization_filter:
        query = query.filter(Doctor.specialization_id == specialization_filter)
    
    if search_query:
        query = query.filter(User.full_name.ilike(f'%{search_query}%'))
    
    if min_fee:
        query = query.filter(Doctor.consultation_fee >= min_fee)
    
    if max_fee:
        query = query.filter(Doctor.consultation_fee <= max_fee)
    
    doctors_list = query.order_by(Doctor.rating.desc()).all()
    specializations = Specialization.query.all()
    
    return render_template('doctors.html', 
                         doctors=doctors_list, 
                         specializations=specializations,
                         selected_spec=specialization_filter)

@app.route('/doctor/<int:doctor_id>')
def doctor_profile(doctor_id):
    doctor = Doctor.query.get_or_404(doctor_id)
    reviews = Review.query.filter_by(doctor_id=doctor_id).order_by(Review.created_at.desc()).limit(10).all()
    time_slots = TimeSlot.query.filter_by(doctor_id=doctor_id, is_available=True).all()
    
    return render_template('doctor_profile.html', 
                         doctor=doctor, 
                         reviews=reviews,
                         time_slots=time_slots)

@app.route('/book-appointment/<int:doctor_id>', methods=['GET', 'POST'])
@login_required
def book_appointment(doctor_id):
    if current_user.role != 'patient':
        flash('Only patients can book appointments', 'danger')
        return redirect(url_for('doctors'))
    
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
        
        flash('Appointment booked successfully! The doctor will confirm shortly.', 'success')
        return redirect(url_for('patient_dashboard'))
    
    available_slots = TimeSlot.query.filter_by(doctor_id=doctor_id, is_available=True).all()
    
    return render_template('book_appointment.html', 
                         doctor=doctor, 
                         form=form,
                         available_slots=available_slots)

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
    flash('Appointment cancelled successfully', 'info')
    
    if current_user.role == 'patient':
        return redirect(url_for('patient_dashboard'))
    else:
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

@app.route('/doctor/timeslots', methods=['GET', 'POST'])
@login_required
def manage_timeslots():
    if current_user.role != 'doctor':
        flash('Access denied', 'danger')
        return redirect(url_for('index'))
    
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    if not doctor:
        flash('Please complete your profile first', 'warning')
        return redirect(url_for('doctor_profile_setup'))
    
    form = TimeSlotForm()
    
    if form.validate_on_submit():
        time_slot = TimeSlot(
            doctor_id=doctor.id,
            day_of_week=form.day_of_week.data,
            start_time=form.start_time.data,
            end_time=form.end_time.data,
            is_available=form.is_available.data
        )
        db.session.add(time_slot)
        db.session.commit()
        flash('Time slot added successfully!', 'success')
        return redirect(url_for('manage_timeslots'))
    
    time_slots = TimeSlot.query.filter_by(doctor_id=doctor.id).order_by(TimeSlot.day_of_week).all()
    
    return render_template('manage_timeslots.html', form=form, time_slots=time_slots, doctor=doctor)

@app.route('/timeslot/<int:slot_id>/delete', methods=['POST'])
@login_required
def delete_timeslot(slot_id):
    if current_user.role != 'doctor':
        flash('Access denied', 'danger')
        return redirect(url_for('index'))
    
    slot = TimeSlot.query.get_or_404(slot_id)
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if slot.doctor_id != doctor.id:
        flash('Access denied', 'danger')
        return redirect(url_for('manage_timeslots'))
    
    db.session.delete(slot)
    db.session.commit()
    flash('Time slot deleted successfully', 'success')
    return redirect(url_for('manage_timeslots'))

@app.route('/appointment/<int:appointment_id>/review', methods=['GET', 'POST'])
@login_required
def add_review(appointment_id):
    if current_user.role != 'patient':
        flash('Only patients can leave reviews', 'danger')
        return redirect(url_for('index'))
    
    appointment = Appointment.query.get_or_404(appointment_id)
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    
    if appointment.patient_id != patient.id:
        flash('Access denied', 'danger')
        return redirect(url_for('patient_dashboard'))
    
    if appointment.status != 'completed':
        flash('You can only review completed appointments', 'warning')
        return redirect(url_for('patient_dashboard'))
    
    existing_review = Review.query.filter_by(appointment_id=appointment_id).first()
    if existing_review:
        flash('You have already reviewed this appointment', 'info')
        return redirect(url_for('patient_dashboard'))
    
    form = ReviewForm()
    
    if form.validate_on_submit():
        review = Review(
            patient_id=patient.id,
            doctor_id=appointment.doctor_id,
            appointment_id=appointment_id,
            rating=form.rating.data,
            comment=form.comment.data
        )
        db.session.add(review)
        
        doctor = Doctor.query.get(appointment.doctor_id)
        all_reviews = Review.query.filter_by(doctor_id=doctor.id).all()
        total_rating = sum(r.rating for r in all_reviews) + form.rating.data
        doctor.rating = total_rating / (len(all_reviews) + 1)
        doctor.total_reviews = len(all_reviews) + 1
        
        db.session.commit()
        flash('Review submitted successfully!', 'success')
        return redirect(url_for('patient_dashboard'))
    
    return render_template('add_review.html', form=form, appointment=appointment)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
