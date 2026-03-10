from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt

db = SQLAlchemy()
bcrypt = Bcrypt()


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100))
    email = db.Column(db.String(120), unique=True)
    age = db.Column(db.Integer)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)


class AuditLedger(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    claimant_name = db.Column(db.String(100))
    region = db.Column(db.String(50))
    amount = db.Column(db.Float)
    coverage_limit = db.Column(db.Float)
    score = db.Column(db.Float)
    reasoning = db.Column(db.Text)
    integrity_hash = db.Column(db.String(128))
    lat = db.Column(db.Float, default=10.85)
    lng = db.Column(db.Float, default=76.27)
    auditor_id = db.Column(db.Integer, db.ForeignKey('user.id'))
