from app.models.models import QueueToken, Appointment
from app import db

def generate_queue_token(appointment_id):
    apt = Appointment.query.get(appointment_id)
    if not apt: return None
    
    # Wait time: approximately 15 mins per earlier waiting appointment for the same provider/date
    waiters = QueueToken.query.join(Appointment).filter(
        Appointment.provider_id == apt.provider_id,
        Appointment.date == apt.date,
        QueueToken.status == 'Waiting'
    ).count()
    
    queue_number = waiters + 1
    est_wait = queue_number * 15 # minutes
    
    qt = QueueToken(appointment_id=appointment_id, queue_number=queue_number, estimated_wait_time=est_wait)
    db.session.add(qt)
    db.session.commit()
    return qt
