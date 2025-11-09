#!/usr/bin/env python3
"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                          Claude Agent Web UI                              ║
║                   Interactive chat interface for Claude Code              ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

# ============================================================================
# IMPORTS
# ============================================================================
from flask import Flask
from threading import Lock
from pathlib import Path
import os

# ============================================================================
# FLASK APP INITIALIZATION
# ============================================================================
app = Flask(__name__)
app.secret_key = os.urandom(24)

# ============================================================================
# CONFIGURATION & GLOBAL VARIABLES
# ============================================================================

# Session storage directory
SESSIONS_DIR = Path.home() / '.claude' / 'chat-sessions'
SESSIONS_DIR.mkdir(parents=True, exist_ok=True)

# Lock to prevent concurrent queries to the same session
session_locks = {}
locks_lock = Lock()

# Map web session IDs to Claude CLI session IDs
# This allows us to generate fresh Claude sessions when needed
claude_session_map = {}
map_lock = Lock()

# ============================================================================
# AUTHENTICATION
# ============================================================================

def is_authenticated():
    """Check if Claude Code is authenticated"""
    # Check if OAuth token is set as environment variable
    if os.environ.get('CLAUDE_CODE_OAUTH_TOKEN'):
        return True

    # Check if credentials file exists (created by claude setup-token)
    # expanduser will use the home directory of the user running the process
    credentials_file = os.path.expanduser('~/.claude/.credentials.json')
    return os.path.exists(credentials_file)
