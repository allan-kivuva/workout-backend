"""
Flask extensions initialization.

This module centralizes the creation of Flask extensions to avoid circular imports
and provide a clean, modular architecture.
"""

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()
