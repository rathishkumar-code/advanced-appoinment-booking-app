from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models.models import Appointment, Payment
from app import db
from datetime import datetime

bp = Blueprint('payment', __name__, url_prefix='/payment')

@bp.route('/pay/<int:appointment_id>', methods=['GET', 'POST'])
@login_required
def pay(appointment_id):
    apt = Appointment.query.get_or_404(appointment_id)
    if apt.user_id != current_user.id:
        flash('Unauthorized', 'danger')
        return redirect(url_for('main.dashboard'))
        
    payment = Payment.query.filter_by(appointment_id=apt.id).first()
    if payment and payment.status == 'Paid':
        flash('This appointment is already paid.', 'info')
        return redirect(url_for('main.dashboard'))
        
    if request.method == 'POST':
        if not payment:
            payment = Payment(appointment_id=apt.id, amount=150.0)
            db.session.add(payment)
            
        payment.status = 'Paid'
        payment.transaction_date = datetime.utcnow()
        db.session.commit()
        
        flash('Payment successful! Your appointment is confirmed.', 'success')
        return redirect(url_for('main.dashboard'))
        
    return render_template('payment/pay.html', appointment=apt, amount=150.0)
