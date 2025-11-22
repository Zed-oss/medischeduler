from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, TextAreaField, DateField, TimeField, FloatField, IntegerField, BooleanField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional, ValidationError
from models import User

class RegistrationForm(FlaskForm):
    full_name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone', validators=[DataRequired(), Length(min=10, max=20)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    role = SelectField('Register as', choices=[('patient', 'Patient'), ('doctor', 'Doctor')], validators=[DataRequired()])
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please use a different email.')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])

class PatientProfileForm(FlaskForm):
    date_of_birth = DateField('Date of Birth', validators=[Optional()])
    gender = SelectField('Gender', choices=[('', 'Select Gender'), ('male', 'Male'), ('female', 'Female'), ('other', 'Other')], validators=[Optional()])
    blood_group = SelectField('Blood Group', choices=[('', 'Select'), ('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'), ('O+', 'O+'), ('O-', 'O-'), ('AB+', 'AB+'), ('AB-', 'AB-')], validators=[Optional()])
    address = TextAreaField('Address', validators=[Optional()])
    medical_history = TextAreaField('Medical History', validators=[Optional()])

class DoctorProfileForm(FlaskForm):
    specialization_id = SelectField('Specialization', coerce=int, validators=[DataRequired()])
    qualification = StringField('Qualification', validators=[DataRequired(), Length(max=200)])
    experience_years = IntegerField('Years of Experience', validators=[DataRequired()])
    consultation_fee = FloatField('Consultation Fee (PKR)', validators=[DataRequired()])
    clinic_name = StringField('Clinic Name', validators=[DataRequired(), Length(max=200)])
    clinic_address = TextAreaField('Clinic Address', validators=[DataRequired()])
    pmdc_number = StringField('PMDC Number', validators=[Optional(), Length(max=50)])
    about = TextAreaField('About', validators=[Optional()])

class AppointmentForm(FlaskForm):
    appointment_date = DateField('Appointment Date', validators=[DataRequired()])
    appointment_time = TimeField('Appointment Time', validators=[DataRequired()])
    symptoms = TextAreaField('Symptoms/Reason for Visit', validators=[DataRequired()])

class TimeSlotForm(FlaskForm):
    day_of_week = SelectField('Day', choices=[
        ('monday', 'Monday'), ('tuesday', 'Tuesday'), ('wednesday', 'Wednesday'),
        ('thursday', 'Thursday'), ('friday', 'Friday'), ('saturday', 'Saturday'), ('sunday', 'Sunday')
    ], validators=[DataRequired()])
    start_time = TimeField('Start Time', validators=[DataRequired()])
    end_time = TimeField('End Time', validators=[DataRequired()])
    is_available = BooleanField('Available')

class ReviewForm(FlaskForm):
    rating = SelectField('Rating', choices=[(5, '5 - Excellent'), (4, '4 - Very Good'), (3, '3 - Good'), (2, '2 - Fair'), (1, '1 - Poor')], coerce=int, validators=[DataRequired()])
    comment = TextAreaField('Your Review', validators=[Optional(), Length(max=500)])
