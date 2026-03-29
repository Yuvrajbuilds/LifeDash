"""
Shared Flask extensions — initialized here to avoid circular imports.
Import these into app.py and models, not the other way around.
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()
