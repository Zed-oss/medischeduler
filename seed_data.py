from app import app, db
from models import User, Specialization, Doctor, Patient, TimeSlot
from datetime import time

def seed_database():
    with app.app_context():
        print("Seeding database...")
        
        specializations_data = [
            {'name': 'Cardiology', 'description': 'Heart and cardiovascular system', 'icon': 'fa-heartbeat'},
            {'name': 'Dermatology', 'description': 'Skin, hair, and nails', 'icon': 'fa-allergies'},
            {'name': 'Pediatrics', 'description': 'Children healthcare', 'icon': 'fa-baby'},
            {'name': 'Orthopedics', 'description': 'Bones and joints', 'icon': 'fa-bone'},
            {'name': 'Gynecology', 'description': 'Women health', 'icon': 'fa-female'},
            {'name': 'ENT', 'description': 'Ear, Nose, and Throat', 'icon': 'fa-deaf'},
            {'name': 'Neurology', 'description': 'Brain and nervous system', 'icon': 'fa-brain'},
            {'name': 'Psychiatry', 'description': 'Mental health', 'icon': 'fa-head-side-virus'},
            {'name': 'General Physician', 'description': 'General medical care', 'icon': 'fa-user-md'},
            {'name': 'Dentistry', 'description': 'Dental care', 'icon': 'fa-tooth'},
            {'name': 'Ophthalmology', 'description': 'Eye care', 'icon': 'fa-eye'},
            {'name': 'Urology', 'description': 'Urinary system', 'icon': 'fa-prescription-bottle'},
        ]
        
        for spec_data in specializations_data:
            if not Specialization.query.filter_by(name=spec_data['name']).first():
                spec = Specialization(**spec_data)
                db.session.add(spec)
        
        db.session.commit()
        print(f"Added {len(specializations_data)} specializations")
        
        sample_doctors = [
            {
                'full_name': 'Dr. Ahmed Khan',
                'email': 'ahmed.khan@medicare.com',
                'phone': '+92-300-1111111',
                'specialization': 'Cardiology',
                'qualification': 'MBBS, FCPS (Cardiology)',
                'experience_years': 15,
                'consultation_fee': 2500.0,
                'clinic_name': 'Heart Care Clinic',
                'clinic_address': 'Block A, Main Boulevard, Lahore',
                'about': 'Specialized in treating heart diseases with over 15 years of experience.',
                'rating': 4.8,
                'total_reviews': 120,
                'total_patients': 500,
                'is_verified': True
            },
            {
                'full_name': 'Dr. Fatima Ali',
                'email': 'fatima.ali@medicare.com',
                'phone': '+92-300-2222222',
                'specialization': 'Dermatology',
                'qualification': 'MBBS, MD (Dermatology)',
                'experience_years': 10,
                'consultation_fee': 2000.0,
                'clinic_name': 'Skin Care Center',
                'clinic_address': 'Gulberg III, Lahore',
                'about': 'Expert in treating skin conditions and cosmetic procedures.',
                'rating': 4.9,
                'total_reviews': 95,
                'total_patients': 350,
                'is_verified': True
            },
            {
                'full_name': 'Dr. Hassan Raza',
                'email': 'hassan.raza@medicare.com',
                'phone': '+92-300-3333333',
                'specialization': 'Pediatrics',
                'qualification': 'MBBS, FCPS (Pediatrics)',
                'experience_years': 12,
                'consultation_fee': 1800.0,
                'clinic_name': 'Children Hospital',
                'clinic_address': 'Model Town, Lahore',
                'about': 'Caring for children with expertise in child development and diseases.',
                'rating': 4.7,
                'total_reviews': 150,
                'total_patients': 600,
                'is_verified': True
            },
            {
                'full_name': 'Dr. Sana Malik',
                'email': 'sana.malik@medicare.com',
                'phone': '+92-300-4444444',
                'specialization': 'Gynecology',
                'qualification': 'MBBS, FCPS (Gynecology)',
                'experience_years': 14,
                'consultation_fee': 2200.0,
                'clinic_name': 'Women Care Clinic',
                'clinic_address': 'DHA Phase 5, Lahore',
                'about': 'Dedicated to women health with comprehensive gynecological care.',
                'rating': 4.9,
                'total_reviews': 180,
                'total_patients': 450,
                'is_verified': True
            },
            {
                'full_name': 'Dr. Bilal Ahmed',
                'email': 'bilal.ahmed@medicare.com',
                'phone': '+92-300-5555555',
                'specialization': 'Orthopedics',
                'qualification': 'MBBS, MS (Orthopedic Surgery)',
                'experience_years': 18,
                'consultation_fee': 2800.0,
                'clinic_name': 'Bone & Joint Clinic',
                'clinic_address': 'Johar Town, Lahore',
                'about': 'Expert in orthopedic surgeries and joint replacement.',
                'rating': 4.6,
                'total_reviews': 75,
                'total_patients': 300,
                'is_verified': True
            },
            {
                'full_name': 'Dr. Ayesha Iqbal',
                'email': 'ayesha.iqbal@medicare.com',
                'phone': '+92-300-6666666',
                'specialization': 'General Physician',
                'qualification': 'MBBS, FCPS (Medicine)',
                'experience_years': 8,
                'consultation_fee': 1500.0,
                'clinic_name': 'Family Health Clinic',
                'clinic_address': 'Cantt, Lahore',
                'about': 'General medical care for all age groups.',
                'rating': 4.5,
                'total_reviews': 200,
                'total_patients': 800,
                'is_verified': True
            },
        ]
        
        for doc_data in sample_doctors:
            if not User.query.filter_by(email=doc_data['email']).first():
                user = User(
                    email=doc_data['email'],
                    full_name=doc_data['full_name'],
                    phone=doc_data['phone'],
                    role='doctor'
                )
                user.set_password('doctor123')
                db.session.add(user)
                db.session.flush()
                
                specialization = Specialization.query.filter_by(name=doc_data['specialization']).first()
                
                doctor = Doctor(
                    user_id=user.id,
                    specialization_id=specialization.id,
                    qualification=doc_data['qualification'],
                    experience_years=doc_data['experience_years'],
                    consultation_fee=doc_data['consultation_fee'],
                    clinic_name=doc_data['clinic_name'],
                    clinic_address=doc_data['clinic_address'],
                    about=doc_data['about'],
                    rating=doc_data['rating'],
                    total_reviews=doc_data['total_reviews'],
                    total_patients=doc_data['total_patients'],
                    is_verified=doc_data['is_verified']
                )
                db.session.add(doctor)
                db.session.flush()
                
                time_slots = [
                    {'day': 'monday', 'start': time(9, 0), 'end': time(12, 0)},
                    {'day': 'monday', 'start': time(14, 0), 'end': time(18, 0)},
                    {'day': 'tuesday', 'start': time(9, 0), 'end': time(12, 0)},
                    {'day': 'tuesday', 'start': time(14, 0), 'end': time(18, 0)},
                    {'day': 'wednesday', 'start': time(9, 0), 'end': time(12, 0)},
                    {'day': 'thursday', 'start': time(9, 0), 'end': time(12, 0)},
                    {'day': 'thursday', 'start': time(14, 0), 'end': time(18, 0)},
                    {'day': 'friday', 'start': time(9, 0), 'end': time(12, 0)},
                ]
                
                for slot_data in time_slots:
                    slot = TimeSlot(
                        doctor_id=doctor.id,
                        day_of_week=slot_data['day'],
                        start_time=slot_data['start'],
                        end_time=slot_data['end'],
                        is_available=True
                    )
                    db.session.add(slot)
        
        db.session.commit()
        print(f"Added {len(sample_doctors)} sample doctors with time slots")
        
        if not User.query.filter_by(email='patient@test.com').first():
            patient_user = User(
                email='patient@test.com',
                full_name='John Doe',
                phone='+92-300-7777777',
                role='patient'
            )
            patient_user.set_password('patient123')
            db.session.add(patient_user)
            db.session.flush()
            
            patient = Patient(
                user_id=patient_user.id,
                gender='male',
                blood_group='O+'
            )
            db.session.add(patient)
            db.session.commit()
            print("Added test patient account")
        
        print("Database seeding completed!")
        print("\nTest Accounts:")
        print("Patient - Email: patient@test.com, Password: patient123")
        print("Doctor - Email: ahmed.khan@medicare.com, Password: doctor123")

if __name__ == '__main__':
    seed_database()
