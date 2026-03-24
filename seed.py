from app import create_app, db
from app.models.models import User, Provider, Appointment, QueueToken, Notification, Payment
from flask_bcrypt import Bcrypt
from datetime import date, datetime, timedelta

app = create_app()
bcrypt = Bcrypt(app)

with app.app_context():
    # Attempt to create all tables
    print("Creating database tables...")
    try:
        db.create_all()
    except Exception as e:
        print(f"Error connecting to the database: {e}")
        print("\nPlease ensure MySQL is running, the credentials in config.py match, and the 'appointment_db' database is created.")
        exit(1)

    # Add sample data
    print("Adding sample accounts and data...")
    admin_pw = bcrypt.generate_password_hash('admin123').decode('utf-8')
    provider_pw = bcrypt.generate_password_hash('provider123').decode('utf-8')
    user_pw = bcrypt.generate_password_hash('user123').decode('utf-8')

    if not User.query.filter_by(email='admin@example.com').first():
        admin = User(username='admin', email='admin@example.com', password_hash=admin_pw, role='Admin')
        db.session.add(admin)
        db.session.commit()

    extra_docs = [
        ("Dr. Smith", "dr_smith", "provider@example.com", "Cardiology"),
        ("Dr. Emily Chen", "dr_chen", "chen@example.com", "Dermatology"),
        ("Dr. Marcus Johnson", "dr_johnson", "marcus@example.com", "Neurology"),
        ("Dr. Sarah Williams", "dr_williams", "sarah@example.com", "Pediatrics"),
        ("Dr. Robert Taylor", "dr_taylor", "robert@example.com", "Orthopedics"),
        ("Dr. Lisa Garcia", "dr_garcia", "lisa@example.com", "General Practice")
    ]
    
    for name, username, email, spec in extra_docs:
        if not User.query.filter_by(email=email).first():
            provider_user = User(username=username, email=email, password_hash=provider_pw, role='Provider')
            db.session.add(provider_user)
            db.session.commit()
            
            provider = Provider(user_id=provider_user.id, name=name, specialization=spec)
            db.session.add(provider)
            db.session.commit()

    if not User.query.filter_by(email='patient@example.com').first():
        patient = User(username='john_doe', email='patient@example.com', password_hash=user_pw, role='User')
        db.session.add(patient)
        db.session.commit()
        
        # Add sample appointment for patient
        prov = Provider.query.first()
        if prov:
            # Check if appointment already exists to avoid duplication errors on multiple runs
            existing_apt = Appointment.query.filter_by(user_id=patient.id).first()
            if not existing_apt:
                apt = Appointment(user_id=patient.id, provider_id=prov.id, date=date.today() + timedelta(days=1), time_slot='10:00 AM')
                db.session.add(apt)
                db.session.commit()
                
                # Add sample queue token
                qt = QueueToken(appointment_id=apt.id, queue_number=1, estimated_wait_time=15)
                db.session.add(qt)
                
                # Add sample payment
                pay = Payment(appointment_id=apt.id, amount=150.00, status='Paid')
                db.session.add(pay)
                
                # Add sample notification
                notif = Notification(user_id=patient.id, message='Your appointment is confirmed for tomorrow at 10:00 AM.')
                db.session.add(notif)
                
                db.session.commit()

    print("Database seeding completed.")
