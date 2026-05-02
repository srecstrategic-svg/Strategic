from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

# بنعرف الكائن هنا من غير ما نربطه بالتطبيق لسه
db = SQLAlchemy()

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(20), default='broker')  # admin أو broker
    is_approved = db.Column(db.Boolean, default=False)

class Property(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    location = db.Column(db.String(100))
    status = db.Column(db.String(20), default='Available')
    broker_id = db.Column(db.Integer, db.ForeignKey('user.id'))