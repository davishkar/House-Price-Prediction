from datetime import datetime
from flask_login import UserMixin
from app import db


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80),  unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role          = db.Column(db.String(20),  default='user')   # 'user' | 'admin'
    created_at    = db.Column(db.DateTime,    default=datetime.utcnow)

    predictions   = db.relationship('Prediction', backref='user',
                                    lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.username}>'


class Prediction(db.Model):
    __tablename__ = 'predictions'

    id               = db.Column(db.Integer, primary_key=True)
    user_id          = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # House features (match the Kaggle dataset columns exactly)
    area             = db.Column(db.Float,   nullable=False)
    bedrooms         = db.Column(db.Integer, nullable=False)
    bathrooms        = db.Column(db.Integer, nullable=False)
    stories          = db.Column(db.Integer, nullable=False)
    mainroad         = db.Column(db.String(5),  nullable=False)
    guestroom        = db.Column(db.String(5),  nullable=False)
    basement         = db.Column(db.String(5),  nullable=False)
    hotwaterheating  = db.Column(db.String(5),  nullable=False)
    airconditioning  = db.Column(db.String(5),  nullable=False)
    parking          = db.Column(db.Integer, nullable=False)
    prefarea         = db.Column(db.String(5),  nullable=False)
    furnishingstatus = db.Column(db.String(20), nullable=False)

    predicted_price  = db.Column(db.Float,   nullable=False)
    is_saved         = db.Column(db.Boolean, default=False)
    created_at       = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Prediction {self.id} ₹{self.predicted_price:,.0f}>'
