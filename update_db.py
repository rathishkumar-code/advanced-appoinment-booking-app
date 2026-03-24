from app import create_app, db
from app.models.models import Review

app = create_app()
with app.app_context():
    db.create_all()
    print("Database updated with new structures.")
