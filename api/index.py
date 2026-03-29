"""
api/index.py  —  Vercel serverless entrypoint.

Vercel looks for a module-level `app` variable in this file.
We import it from the main package so all logic stays in app.py.
"""
import sys
import os

# Make sure the project root is on the path so `from extensions import ...` works
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app  # noqa: F401  — Vercel needs `app` at module level
