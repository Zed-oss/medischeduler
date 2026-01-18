from app import app, db
from models import Doctor, User

with app.app_context():
    # Get your doctor account
    user = User.query.filter_by(email='haseebjatt456@gmail.com').first()  # Replace with your email
    
    if user:
        doctor = Doctor.query.filter_by(user_id=user.id).first()
        
        if doctor:
            doctor.is_verified = True
            db.session.commit()
            print(f"✅ Doctor {user.full_name} is now VERIFIED!")
        else:
            print("❌ No doctor profile found. Please complete your profile first.")
    else:
        print("❌ User not found.")