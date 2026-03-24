from app.models.models import Appointment

def get_available_slots(provider_id, target_date):
    all_slots = [
        "08:00 AM", "08:30 AM", "09:00 AM", "09:30 AM", 
        "10:00 AM", "10:30 AM", "11:00 AM", "11:30 AM",
        "12:00 PM", "12:30 PM", "01:00 PM", "01:30 PM", 
        "02:00 PM", "02:30 PM", "03:00 PM", "03:30 PM",
        "04:00 PM", "04:30 PM", "05:00 PM", "05:30 PM"
    ]
    booked = Appointment.query.filter_by(provider_id=provider_id, date=target_date).filter(Appointment.status.in_(['Booked', 'Completed'])).all()
    booked_slots = [b.time_slot for b in booked]
    return [s for s in all_slots if s not in booked_slots]

def recommend_best_slot(provider_id, target_date):
    available = get_available_slots(provider_id, target_date)
    if not available:
        return None
    
    # Count total clinic bookings for each available slot on that date to find the "least busy" slot
    slot_counts = {}
    for slot in available:
        count = Appointment.query.filter_by(date=target_date, time_slot=slot).count()
        slot_counts[slot] = count
    
    # Sort slots by count (least bookings first), then by time automatically
    sorted_slots = sorted(available, key=lambda s: slot_counts[s])
    return sorted_slots[0]
