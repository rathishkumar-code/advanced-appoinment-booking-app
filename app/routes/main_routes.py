from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from app.models.models import Appointment, Provider, User
from app import db
from sqlalchemy import func
from datetime import date

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'Admin':
        total_bookings = Appointment.query.count()
        today = date.today()
        daily_bookings = Appointment.query.filter_by(date=today).count()
        cancellations = Appointment.query.filter_by(status='Cancelled').count()
        
        provider_stats = db.session.query(Provider.name, func.count(Appointment.id))\
            .outerjoin(Appointment).group_by(Provider.id).all()
        provider_labels = [p[0] for p in provider_stats]
        provider_data = [p[1] for p in provider_stats]
        
        return render_template('dashboards/admin_dashboard.html', 
                               total=total_bookings, 
                               daily=daily_bookings, 
                               cancelled=cancellations,
                               provider_labels=provider_labels,
                               provider_data=provider_data)
    elif current_user.role == 'Provider':
        return render_template('dashboards/provider_dashboard.html')
    else:
        return render_template('dashboards/user_dashboard.html')
