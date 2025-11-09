"""
Claude Agent Web UI Package

Organized structure:
- config.py: Flask app, global variables, authentication
- session_manager.py: Session management functions
- templates.py: HTML templates (setup + chat)
- routes.py: Flask routes and handlers
"""

# Import the Flask app so it can be accessed as web_ui.app
from .config import app

# Import routes to register them with the app
from . import routes

__all__ = ['app']
