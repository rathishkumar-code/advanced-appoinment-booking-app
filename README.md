# Advanced Appointment Booking System

This project is a modular, CS final-year project acting as an advanced appointment booking interface with smart scheduling.

## Features Developed
- **Module 1**: Base Python Flask Setup
- **Module 2**: MySQL Database Schema via SQLAlchemy
- **Module 3**: Role-based Authentication System (Patient, Provider, Admin) via `Flask-Login`
- **Module 4**: Appointment Booking & Cancellation System
- **Module 5**: Smart Slot Recommendation Algorithm (Least busy logic)
- **Module 6**: Queue Management System (Virtual queue tokens with wait time calc)
- **Module 7**: Notifications System
- **Module 8**: Real-time Updates (Flask-SocketIO)
- **Module 9**: Simple Payment System Gateway
- **Module 10**: Admin Analytics Dashboard (`Chart.js`)
- **Module 11**: Modern HTML/CSS Bootstrap 5 UI Integrations

## Running The System
1. Install requirements using Python `venv`:
`pip install -r requirements.txt`
2. Ensure `MySQL` service is active and the DB `appointment_db` exists:
`CREATE DATABASE appointment_db;`
3. Modify `config.py` for DB Credentials (Optional, defaults to `root:password`).
4. Execute `seed.py` via Python to initialize tables and fetch mock test data.
5. Run your Server using `python app.py`. Access on HTTP `:5000`.
