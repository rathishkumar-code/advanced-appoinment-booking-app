from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models.models import Appointment, Provider, Review
from app.services.smart_scheduler import get_available_slots, recommend_best_slot
from app.services.queue_manager import generate_queue_token
from app.services.notification_service import send_notification
from app import db
from datetime import datetime

bp = Blueprint('appointment', __name__, url_prefix='/appointments')

@bp.route('/providers')
@login_required
def list_providers():
    providers = Provider.query.all()
    return render_template('appointments/providers.html', providers=providers)

@bp.route('/book/<int:provider_id>', methods=['GET', 'POST'])
@login_required
def book(provider_id):
    provider = Provider.query.get_or_404(provider_id)
    if request.method == 'POST':
        date_str = request.form.get('date')
        time_slot = request.form.get('time_slot')
        
        target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        
        # Double booking prevention
        existing = Appointment.query.filter_by(provider_id=provider_id, date=target_date, time_slot=time_slot, status='Booked').first()
        if existing:
            flash('This slot is already booked. Please choose another.', 'danger')
            return redirect(url_for('appointment.book', provider_id=provider_id, date=date_str))
            
        apt = Appointment(user_id=current_user.id, provider_id=provider_id, date=target_date, time_slot=time_slot)
        db.session.add(apt)
        db.session.commit()
        
        generate_queue_token(apt.id)
        send_notification(current_user.id, f"Appointment booked with {provider.name} for {target_date} at {time_slot}.")
        
        from app import socketio
        socketio.emit('slots_updated', {'provider_id': provider_id, 'date': str(target_date)})
        socketio.emit('queue_updated', {})
        
        flash('Appointment booked successfully! Your queue token has been generated.', 'success')
        return redirect(url_for('main.dashboard'))
        
    date_str = request.args.get('date')
    if date_str:
        target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    else:
        target_date = datetime.now().date()
        
    available_slots = get_available_slots(provider_id, target_date)
    recommended = recommend_best_slot(provider_id, target_date)
    
    return render_template('appointments/book.html', provider=provider, slots=available_slots, recommended=recommended, target_date=target_date)

@bp.route('/cancel/<int:appointment_id>', methods=['POST'])
@login_required
def cancel(appointment_id):
    apt = Appointment.query.get_or_404(appointment_id)
    if apt.user_id != current_user.id and current_user.role != 'Admin':
        flash('Unauthorized.', 'danger')
        return redirect(url_for('main.dashboard'))
        
    apt.status = 'Cancelled'
    db.session.commit()
    
    send_notification(apt.user_id, f"Your appointment on {apt.date} at {apt.time_slot} has been cancelled.")
    
    from app import socketio
    socketio.emit('slots_updated', {'provider_id': apt.provider_id, 'date': str(apt.date)})
    socketio.emit('queue_updated', {})
    
    flash('Appointment cancelled successfully.', 'info')
    return redirect(url_for('main.dashboard'))

@bp.route('/review/<int:appointment_id>', methods=['POST'])
@login_required
def review(appointment_id):
    apt = Appointment.query.get_or_404(appointment_id)
    if apt.user_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('main.dashboard'))
        
    rating = request.form.get('rating', type=int)
    feedback = request.form.get('feedback')
    
    if not rating or rating < 1 or rating > 5:
        flash('Invalid star rating.', 'danger')
        return redirect(url_for('main.dashboard'))
        
    if not apt.review:
        apt.status = 'Completed'
        rev = Review(appointment_id=apt.id, rating=rating, feedback=feedback)
        db.session.add(rev)
        db.session.commit()
        flash('Thank you for your feedback! The appointment is now marked as Completed.', 'success')
    else:
        flash('You already reviewed this appointment.', 'info')

    return redirect(url_for('main.dashboard'))
