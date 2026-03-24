from app import db
from flask_login import UserMixin
from datetime import datetime

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='User') # 'User', 'Provider', 'Admin'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    provider_profile = db.relationship('Provider', backref='user', uselist=False)
    appointments = db.relationship('Appointment', backref='patient', lazy='dynamic')
    notifications = db.relationship('Notification', backref='user', lazy='dynamic')

class Provider(db.Model):
    __tablename__ = 'providers'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    specialization = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    appointments = db.relationship('Appointment', backref='provider', lazy='dynamic')

class Appointment(db.Model):
    __tablename__ = 'appointments'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    provider_id = db.Column(db.Integer, db.ForeignKey('providers.id'), nullable=False, index=True)
    date = db.Column(db.Date, nullable=False, index=True)
    time_slot = db.Column(db.String(20), nullable=False) # e.g. '10:00 AM'
    status = db.Column(db.String(20), default='Booked') # 'Booked', 'Cancelled', 'Completed', 'Rescheduled'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    queue_token = db.relationship('QueueToken', backref='appointment', uselist=False)
    payment = db.relationship('Payment', backref='appointment', uselist=False)
    review = db.relationship('Review', backref='appointment', uselist=False)

class Review(db.Model):
    __tablename__ = 'reviews'
    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=False, unique=True)
    rating = db.Column(db.Integer, nullable=False)
    feedback = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class QueueToken(db.Model):
    __tablename__ = 'queue_tokens'
    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=False, unique=True)
    queue_number = db.Column(db.Integer, nullable=False)
    estimated_wait_time = db.Column(db.Integer) # in minutes
    status = db.Column(db.String(20), default='Waiting') # 'Waiting', 'In Progress', 'Done'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Notification(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    message = db.Column(db.String(255), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Payment(db.Model):
    __tablename__ = 'payments'
    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=False, unique=True)
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='Pending') # 'Pending', 'Paid', 'Failed'
    transaction_date = db.Column(db.DateTime, default=datetime.utcnow)
