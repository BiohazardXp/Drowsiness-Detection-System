# models.py

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)

class Driver(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    employee_id = db.Column(db.String(50), unique=True, nullable=False)

class Truck(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    license_plate = db.Column(db.String(50), unique=True, nullable=False)

class DrowsinessEvent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    driver_id = db.Column(db.Integer, db.ForeignKey('driver.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())
    screenshot_path = db.Column(db.String(200), nullable=False)

    driver = db.relationship('Driver', back_populates='events')

Driver.events = db.relationship('DrowsinessEvent', order_by=DrowsinessEvent.timestamp, back_populates='driver')

class DriverTruckMapping(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    driver_id = db.Column(db.Integer, db.ForeignKey('driver.id'), nullable=False)
    truck_id = db.Column(db.Integer, db.ForeignKey('truck.id'), nullable=False)

    driver = db.relationship('Driver', backref=db.backref('mappings', lazy=True))
    truck = db.relationship('Truck', backref=db.backref('mappings', lazy=True))


def init_db(app):
    with app.app_context():
        db.init_app(app)
        db.create_all()
