"""
Session management functions for Claude Agent Web UI
"""
from datetime import datetime
import json
import uuid

from .config import SESSIONS_DIR, session_locks, locks_lock, claude_session_map, map_lock

# ============================================================================
# HELPER FUNCTIONS - SESSION MANAGEMENT
# ============================================================================

def get_session_lock(session_id):
    """Get or create a lock for a specific session"""
    with locks_lock:
        if session_id not in session_locks:
            from threading import Lock
            session_locks[session_id] = Lock()
        return session_locks[session_id]

def get_claude_session_id(web_session_id):
    """Get or create a Claude CLI session ID for this web session"""
    with map_lock:
        if web_session_id not in claude_session_map:
            # Generate a new valid UUID for Claude CLI session
            claude_session_map[web_session_id] = str(uuid.uuid4())
        return claude_session_map[web_session_id]

def reset_claude_session(web_session_id):
    """Generate a new Claude session ID for this web session"""
    with map_lock:
        # Generate a fresh UUID
        claude_session_map[web_session_id] = str(uuid.uuid4())
        return claude_session_map[web_session_id]

def get_session_file(session_id):
    """Get the file path for a session"""
    return SESSIONS_DIR / f"{session_id}.json"

def create_session():
    """Create a new chat session"""
    session_id = str(uuid.uuid4())
    claude_session_id = str(uuid.uuid4())  # Create Claude CLI session ID upfront
    session_data = {
        'id': session_id,
        'claude_session_id': claude_session_id,  # Store Claude session ID
        'created_at': datetime.now().isoformat(),
        'updated_at': datetime.now().isoformat(),
        'title': 'New Chat',
        'messages': []
    }
    session_file = get_session_file(session_id)
    with open(session_file, 'w') as f:
        json.dump(session_data, f, indent=2)
    return session_data

def load_session(session_id):
    """Load a chat session"""
    session_file = get_session_file(session_id)
    if not session_file.exists():
        return None
    with open(session_file, 'r') as f:
        return json.load(f)

def save_session(session_data):
    """Save a chat session"""
    session_data['updated_at'] = datetime.now().isoformat()
    session_file = get_session_file(session_data['id'])
    with open(session_file, 'w') as f:
        json.dump(session_data, f, indent=2)

def list_sessions():
    """List all chat sessions"""
    sessions = []
    for session_file in SESSIONS_DIR.glob('*.json'):
        try:
            with open(session_file, 'r') as f:
                data = json.load(f)
                sessions.append({
                    'id': data['id'],
                    'title': data['title'],
                    'created_at': data['created_at'],
                    'updated_at': data['updated_at'],
                    'message_count': len(data['messages'])
                })
        except Exception as e:
            print(f"Error loading session {session_file}: {e}")
    return sorted(sessions, key=lambda x: x['updated_at'], reverse=True)
