from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    firstname = db.Column(db.String(50), unique=False, nullable=False)
    lastname = db.Column(db.String(50), unique=False, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    consent = db.Column(db.Boolean, default=False)
    is_premium = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    membership = db.relationship("Memberships", backref="user")
    plan = db.relationship("WorkoutPlan", backref="user", uselist=False)

class Memberships(db.Model):
    __tablename__ = "memberships"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(50))
    is_paid = db.Column(db.Boolean, default=False)
    body = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

class WorkoutPlan(db.Model):
    __tablename__ = "workout_plans"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    days = db.relationship(
        "WorkoutDay",
        back_populates="plan",
        cascade="all, delete-orphan",
        order_by="WorkoutDay.id",
    )

class WorkoutDay(db.Model):
    __tablename__ = "workout_days"
    __table_args__ = (
        db.UniqueConstraint("plan_id", "day", name="uq_workout_day_per_plan"),
    )

    id = db.Column(db.Integer, primary_key=True)
    plan_id = db.Column(db.Integer, db.ForeignKey("workout_plans.id"), nullable=False)
    day = db.Column(db.String(9), nullable=False)
    workout = db.Column(db.String(50), nullable=False)
    plan = db.relationship("WorkoutPlan", back_populates="days")