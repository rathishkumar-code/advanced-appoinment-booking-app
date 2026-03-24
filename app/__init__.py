from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask_socketio import SocketIO
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
bcrypt = Bcrypt()
socketio = SocketIO()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'
    bcrypt.init_app(app)
    socketio.init_app(app, cors_allowed_origins="*")
    
    with app.app_context():
        from app.models.models import User
        @login_manager.user_loader
        def load_user(user_id):
            return User.query.get(int(user_id))

        # Import routes here to avoid circular imports
        from app.routes import main_routes, auth_routes, appointment_routes, payment_routes
        app.register_blueprint(main_routes.bp)
        app.register_blueprint(auth_routes.bp)
        app.register_blueprint(appointment_routes.bp)
        app.register_blueprint(payment_routes.bp)
        
    return app
