"""
models/__init__.py
Database models for Life Dashboard.

Tables:
  - users      → authentication & profile
  - tasks      → to-do items with status
  - expenses   → spending tracker with categories
"""

from extensions import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date


# ── User loader (required by Flask-Login) ──────────────────────────────────────
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ──────────────────────────────────────────────────────────────────────────────
# User Model
# ──────────────────────────────────────────────────────────────────────────────
class User(UserMixin, db.Model):
    """Stores user accounts. Passwords are hashed — never stored in plain text."""
    __tablename__ = 'users'

    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80),  unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    dark_mode     = db.Column(db.Boolean, default=False)

    # Relationships — cascade delete cleans up child rows automatically
    tasks    = db.relationship('Task',    backref='owner', lazy=True, cascade='all, delete-orphan')
    expenses = db.relationship('Expense', backref='owner', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        """Hash and store the password using Werkzeug's PBKDF2-HMAC-SHA256."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Return True if the supplied password matches the stored hash."""
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


# ──────────────────────────────────────────────────────────────────────────────
# Task Model
# ──────────────────────────────────────────────────────────────────────────────
class Task(db.Model):
    """Represents a single to-do item belonging to a user."""
    __tablename__ = 'tasks'

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name       = db.Column(db.String(200), nullable=False)
    # status: 'pending' | 'in_progress' | 'completed'
    status     = db.Column(db.String(20), default='pending')
    priority   = db.Column(db.String(10), default='medium')   # low | medium | high
    due_date   = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        """Serialize task to a plain dict (used for JSON API responses)."""
        return {
            'id':         self.id,
            'name':       self.name,
            'status':     self.status,
            'priority':   self.priority,
            'due_date':   self.due_date.isoformat() if self.due_date else None,
            'created_at': self.created_at.strftime('%Y-%m-%d'),
        }

    def __repr__(self):
        return f'<Task {self.name[:30]}>'


# ──────────────────────────────────────────────────────────────────────────────
# Expense Model
# ──────────────────────────────────────────────────────────────────────────────
class Expense(db.Model):
    """Represents a single expense entry."""
    __tablename__ = 'expenses'

    CATEGORIES = [
        'Food & Dining', 'Transport', 'Shopping', 'Entertainment',
        'Health', 'Utilities', 'Education', 'Travel', 'Other'
    ]

    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title       = db.Column(db.String(200), nullable=False)
    amount      = db.Column(db.Float,       nullable=False)
    category    = db.Column(db.String(50),  nullable=False, default='Other')
    date        = db.Column(db.Date,        default=date.today)
    note        = db.Column(db.String(300), nullable=True)
    created_at  = db.Column(db.DateTime,   default=datetime.utcnow)

    def to_dict(self):
        """Serialize expense to a plain dict."""
        return {
            'id':       self.id,
            'title':    self.title,
            'amount':   self.amount,
            'category': self.category,
            'date':     self.date.isoformat() if self.date else None,
            'note':     self.note or '',
        }

    def __repr__(self):
        return f'<Expense ₹{self.amount} {self.category}>'
