"""
context_processors.py
Injects `now` (current datetime) into every Jinja template automatically.
"""
from datetime import datetime

def inject_now():
    return {'now': datetime.utcnow()}
