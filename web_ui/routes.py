"""
Flask routes and handlers for Claude Agent Web UI
"""
from flask import render_template_string, request, jsonify, Response, stream_with_context
from datetime import datetime
import subprocess
import asyncio
import os
import json
import uuid

from .config import app, is_authenticated
from .session_manager import (
    create_session, list_sessions, load_session, save_session,
    get_session_file, get_session_lock
)
from .templates import SETUP_TEMPLATE, CHAT_TEMPLATE

# ============================================================================
# ROUTES
# ============================================================================

@app.route('/')
def home():
    """Main page - show setup or chat"""
    if not is_authenticated():
        return render_template_string(SETUP_TEMPLATE)
    return render_template_string(CHAT_TEMPLATE)

@app.route('/sessions/create', methods=['POST'])
def create_session_endpoint():
    """Create a new chat session"""
    if not is_authenticated():
        return jsonify({'error': 'Not authenticated'}), 401

    session_data = create_session()
    return jsonify(session_data)

@app.route('/sessions/list', methods=['GET'])
def list_sessions_endpoint():
    """List all chat sessions"""
    if not is_authenticated():
        return jsonify({'error': 'Not authenticated'}), 401

    sessions = list_sessions()
    return jsonify({'sessions': sessions})

@app.route('/sessions/<session_id>', methods=['GET'])
def get_session_endpoint(session_id):
    """Get a specific session"""
    if not is_authenticated():
        return jsonify({'error': 'Not authenticated'}), 401

    session_data = load_session(session_id)
    if not session_data:
        return jsonify({'error': 'Session not found'}), 404

    return jsonify(session_data)

@app.route('/sessions/<session_id>', methods=['DELETE'])
def delete_session_endpoint(session_id):
    """Delete a session"""
    if not is_authenticated():
        return jsonify({'error': 'Not authenticated'}), 401

    session_file = get_session_file(session_id)
    if session_file.exists():
        session_file.unlink()
        return jsonify({'success': True})
    return jsonify({'error': 'Session not found'}), 404

@app.route('/sessions/<session_id>/rename', methods=['POST'])
def rename_session_endpoint(session_id):
    """Rename a session"""
    if not is_authenticated():
        return jsonify({'error': 'Not authenticated'}), 401

    data = request.json
    new_title = data.get('title', '').strip()

    if not new_title:
        return jsonify({'error': 'Title required'}), 400

    session_data = load_session(session_id)
    if not session_data:
        return jsonify({'error': 'Session not found'}), 404

    session_data['title'] = new_title
    save_session(session_data)

    return jsonify({'success': True, 'title': new_title})

@app.route('/query', methods=['POST'])
def query():
    """Handle chat query"""
    auth_status = is_authenticated()
    credentials_file = os.path.expanduser('~/.claude/.credentials.json')
    print(f"[DEBUG] Authentication check: {auth_status}")
    print(f"[DEBUG] CLAUDE_CODE_OAUTH_TOKEN exists: {bool(os.environ.get('CLAUDE_CODE_OAUTH_TOKEN'))}")
    print(f"[DEBUG] Credentials file path: {credentials_file}")
    print(f"[DEBUG] Credentials file exists: {os.path.exists(credentials_file)}")

    if not auth_status:
        return jsonify({'error': 'Not authenticated'}), 401

    data = request.json
    message = data.get('message', '')
    session_id = data.get('session_id')

    if not session_id:
        return jsonify({'error': 'Session ID required'}), 400

    # Get lock for this session to prevent concurrent queries
    lock = get_session_lock(session_id)

    # Acquire lock - will wait if another query is running for this session
    with lock:
        # Load session
        session_data = load_session(session_id)
        if not session_data:
            return jsonify({'error': 'Session not found'}), 404

        # Get or create Claude CLI session ID from session data (persisted to disk)
        if 'claude_session_id' not in session_data:
            # Old session without Claude session ID - create one
            session_data['claude_session_id'] = str(uuid.uuid4())
            save_session(session_data)

        claude_session_id = session_data['claude_session_id']

        # Calculate if this is first message BEFORE adding user message
        # Messages count: [] = 0 (first), [user, assistant] = 2 (second), etc.
        message_count_before = len(session_data['messages'])
        is_first_message = message_count_before == 0

        # Add user message to session
        session_data['messages'].append({
            'role': 'user',
            'content': message,
            'timestamp': datetime.now().isoformat()
        })

        # Run async agent query with Claude session ID
        # Pass is_first_message so we don't reload session from disk
        response = asyncio.run(query_agent(message, claude_session_id, session_id, is_first_message))

        # Reload claude_session_id in case it was regenerated due to "already in use" error
        # This prevents us from overwriting the new session ID when we save
        session_data_fresh = load_session(session_id)
        if session_data_fresh and 'claude_session_id' in session_data_fresh:
            session_data['claude_session_id'] = session_data_fresh['claude_session_id']

        # Add Claude's response to session
        session_data['messages'].append({
            'role': 'assistant',
            'content': response,
            'timestamp': datetime.now().isoformat()
        })

        # Update title if this is the first message
        if len(session_data['messages']) == 2:
            session_data['title'] = message[:50] + ('...' if len(message) > 50 else '')

        # Save session
        save_session(session_data)

        return jsonify({'response': response})

async def query_agent(message, claude_session_id, web_session_id, is_first_message):
    """Query the Claude agent with persistent session

    Args:
        message: User's message
        claude_session_id: UUID for Claude CLI session
        web_session_id: UUID for our web session
        is_first_message: True if this is the first message in the conversation
    """
    try:
        import subprocess
        import sys

        print(f"[DEBUG] Web session: {web_session_id[:8]}..., Claude session: {claude_session_id[:8]}...", file=sys.stderr)
        print(f"[DEBUG] Is first message: {is_first_message}", file=sys.stderr)

        # Add container context on first message
        if is_first_message:
            context = """SYSTEM CONTEXT: You are running inside a Docker container with the following setup:

ENVIRONMENT:
- Container working directory: /workspace (this is where you should create all projects)
- Your responses appear in a web UI at http://localhost:5002
- You have full permissions (no sudo needed)
- All files in /workspace persist across sessions

FOLDER STRUCTURE & ACCESS:
- /workspace - YOUR MAIN WORKING DIRECTORY (always work here)
- /app - Flask web UI files (DO NOT MODIFY)
- /home/claude/.claude - Claude config (DO NOT MODIFY)
- You can freely create/modify/delete folders in /workspace ONLY

PORT MAPPINGS (Container Port → Host URL):
- Port 3000 (container) → http://localhost:3002 (accessible from host browser)
- Port 8000 (container) → http://localhost:8002 (accessible from host browser)
- Port 8080 (container) → http://localhost:8082 (accessible from host browser)
- Port 4200 (container) → http://localhost:4202 (accessible from host browser)
- Port 5173 (container) → http://localhost:5175 (accessible from host browser)

PROCESS MANAGEMENT - CRITICAL RULES:
1. BEFORE starting ANY dev server, ALWAYS check for existing processes:
   - Run: ps aux | grep -E 'node|npm|next|react|vite|dev'
   - Run: lsof -ti:3000 (or whatever port you're using)

2. ALWAYS kill old processes BEFORE starting new ones:
   - Use: pkill -9 -f 'next dev' (or 'npm run dev', etc.)
   - Use: kill -9 $(lsof -ti:3000) (to kill by port)
   - VERIFY they're dead: ps aux | grep <process-name>

3. NEVER delete project folders unless explicitly asked:
   - If a folder exists (like googoo/), work with it - don't recreate
   - Check if folder exists: ls -la /workspace
   - Only create new projects if folder doesn't exist

4. When starting dev servers:
   - ALWAYS bind to 0.0.0.0 (not localhost): next dev -H 0.0.0.0
   - DEFAULT PORT: ALWAYS use port 3000 unless user asks for specific port
   - Available ports: 3000 (DEFAULT), 8000, 8080, 4200, or 5173
   - Run in background: nohup npm run dev > /dev/null 2>&1 &
   - Wait 2-3 seconds for server to start
   - Verify it's running: curl http://localhost:<port>

5. Tell user the CORRECT HOST URL:
   - Port 3000 (container) = http://localhost:3002 (DEFAULT - use this!)
   - Port 8000 (container) = http://localhost:8002 (only if 3000 in use)
   - Port 5173 (container) = http://localhost:5175 (for Vite)

DEBUGGING HIGH CPU/PORT ISSUES:
- Check all running processes: ps aux --sort=-%cpu | head -20
- Check all listening ports: netstat -tulpn | grep LISTEN
- Find process by port: lsof -i:3000
- Kill specific process: kill -9 <PID>
- Kill all node processes: pkill -9 node

WORKFLOW EXAMPLE:
1. Check if project exists: cd /workspace && ls
2. If exists: cd existing-folder && pkill -9 -f 'next dev'
3. If not exists: create new project
4. Kill any port conflicts: kill -9 $(lsof -ti:3000) || true
5. Start server on PORT 3000: cd project && npm run dev -- -H 0.0.0.0 -p 3000 &
6. Tell user: "Visit http://localhost:3002" (port 3000 maps to 3002 on host)

USER REQUEST: """ + message
            message = context

        # Use Claude CLI with session ID for persistent context
        # First message: Use --session-id to create the session
        # Subsequent messages: Use --resume to continue the session
        # --dangerously-skip-permissions: Skip all permission prompts
        # cwd=/workspace: Claude works in workspace where projects are created

        if is_first_message:
            # Create new session
            cmd = [
                'claude', '-p',
                '--session-id', claude_session_id,
                '--dangerously-skip-permissions',
                '--output-format', 'text',
                '--', message
            ]
            print(f"[DEBUG] CREATING session: {claude_session_id[:8]}...", file=sys.stderr)
        else:
            # Resume existing session
            cmd = [
                'claude', '-p',
                '--resume', claude_session_id,
                '--dangerously-skip-permissions',
                '--output-format', 'text',
                '--', message
            ]
            print(f"[DEBUG] RESUMING session: {claude_session_id[:8]}...", file=sys.stderr)

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300,  # 5 minutes for long operations like npm install, project creation
            cwd='/workspace'
        )

        print(f"[DEBUG] Command exit code: {result.returncode}", file=sys.stderr)

        if result.returncode == 0:
            return result.stdout.strip() or "Agent completed the task successfully."
        else:
            error_msg = result.stderr.strip()

            # If session is locked from previous container, generate a new Claude session
            if "already in use" in error_msg.lower():
                print(f"[WARN] Claude session {claude_session_id[:8]}... locked, generating new session", file=sys.stderr)
                new_claude_session_id = str(uuid.uuid4())

                # Save new Claude session ID to session file
                # We need to reload, update, and save because parent has session in memory
                session_data = load_session(web_session_id)
                if session_data:
                    session_data['claude_session_id'] = new_claude_session_id
                    save_session(session_data)
                    print(f"[WARN] New Claude session: {new_claude_session_id[:8]}... (saved to disk)", file=sys.stderr)
                else:
                    print(f"[ERROR] Could not load session {web_session_id[:8]}... to save new Claude session", file=sys.stderr)

                # Retry with new Claude session ID (always use --session-id for fresh session)
                result = subprocess.run(
                    [
                        'claude', '-p',
                        '--session-id', new_claude_session_id,
                        '--dangerously-skip-permissions',
                        '--output-format', 'text',
                        '--', message
                    ],
                    capture_output=True,
                    text=True,
                    timeout=300,  # 5 minutes for long operations
                    cwd='/workspace'
                )
                if result.returncode == 0:
                    return result.stdout.strip() or "Agent completed the task successfully."
                else:
                    return f"Error: {result.stderr.strip()}"

            return f"Error: {error_msg}"

    except subprocess.TimeoutExpired:
        return "Error: Query timed out after 5 minutes (300 seconds). Task may be too complex."
    except Exception as e:
        return f"Error: {str(e)}"

@app.route('/query/stream', methods=['POST'])
def query_stream():
    """Handle streaming chat query with real-time events"""
    if not is_authenticated():
        return jsonify({'error': 'Not authenticated'}), 401

    data = request.json
    message = data.get('message', '')
    session_id = data.get('session_id')

    if not session_id:
        return jsonify({'error': 'Session ID required'}), 400

    def generate():
        """Generator function for SSE streaming"""
        import sys

        lock = get_session_lock(session_id)

        with lock:
            # Load session
            session_data = load_session(session_id)
            if not session_data:
                yield f"data: {json.dumps({'type': 'error', 'message': 'Session not found'})}\n\n"
                return

            # Get or create Claude CLI session ID
            if 'claude_session_id' not in session_data:
                session_data['claude_session_id'] = str(uuid.uuid4())
                save_session(session_data)

            claude_session_id = session_data['claude_session_id']

            # Calculate if this is first message
            message_count_before = len(session_data['messages'])
            is_first_message = message_count_before == 0

            # Add user message
            session_data['messages'].append({
                'role': 'user',
                'content': message,
                'timestamp': datetime.now().isoformat()
            })

            # Get mode from request
            mode = data.get('mode', 'regular')

            # Prepare context for first message
            user_message = message

            # Modify message based on mode
            if mode == 'thinking':
                user_message = "ultrathink: " + message
            elif mode == 'plan':
                user_message = "PLAN MODE: You are in interactive planning mode. Your goal is to understand the user's project requirements by asking clarifying questions. Ask questions about:\n- Project goals and purpose\n- Technical requirements and constraints\n- Desired features and functionality\n- Architecture preferences\n- Any specific tools or frameworks they want\n\nAsk thoughtful questions to gather all necessary details before creating a comprehensive project plan. You can use Read/Grep/Glob to explore existing code if needed.\n\nUser's initial request: " + message

            if is_first_message:
                # Modify system context based on mode
                if mode == 'plan':
                    context = """SYSTEM CONTEXT: You are in PLAN MODE - Interactive project planning.

PLAN MODE BEHAVIOR:
- Your role is to understand the user's project by asking clarifying questions
- Ask about goals, requirements, features, architecture, tech stack preferences
- Use Read/Grep/Glob tools to explore existing code if relevant
- Once you have enough information, create a detailed step-by-step plan
- You can use all tools for exploration and planning
- Be conversational and helpful in gathering requirements

ENVIRONMENT:
- Container working directory: /workspace (this is where projects are located)
- Your responses appear in a web UI at http://localhost:5002
- All files in /workspace persist across sessions"""
                else:
                    context = """SYSTEM CONTEXT: You are running inside a Docker container with the following setup:

ENVIRONMENT:
- Container working directory: /workspace (this is where you should create all projects)
- Your responses appear in a web UI at http://localhost:5002
- You have full permissions (no sudo needed)
- All files in /workspace persist across sessions

FOLDER STRUCTURE & ACCESS:
- /workspace - YOUR MAIN WORKING DIRECTORY (always work here)
- /app - Flask web UI files (DO NOT MODIFY)
- /home/claude/.claude - Claude config (DO NOT MODIFY)
- You can freely create/modify/delete folders in /workspace ONLY

PORT MAPPINGS (Container Port → Host URL):
- Port 3000 (container) → http://localhost:3002 (accessible from host browser)
- Port 8000 (container) → http://localhost:8002 (accessible from host browser)
- Port 8080 (container) → http://localhost:8082 (accessible from host browser)
- Port 4200 (container) → http://localhost:4202 (accessible from host browser)
- Port 5173 (container) → http://localhost:5175 (accessible from host browser)

PROCESS MANAGEMENT - CRITICAL RULES:
1. BEFORE starting ANY dev server, ALWAYS check for existing processes:
   - Run: ps aux | grep -E 'node|npm|next|react|vite|dev'
   - Run: lsof -ti:3000 (or whatever port you're using)

2. ALWAYS kill old processes BEFORE starting new ones:
   - Use: pkill -9 -f 'next dev' (or 'npm run dev', etc.)
   - Use: kill -9 $(lsof -ti:3000) (to kill by port)
   - VERIFY they're dead: ps aux | grep <process-name>

3. NEVER delete project folders unless explicitly asked:
   - If a folder exists (like googoo/), work with it - don't recreate
   - Check if folder exists: ls -la /workspace
   - Only create new projects if folder doesn't exist

4. When starting dev servers:
   - ALWAYS bind to 0.0.0.0 (not localhost): next dev -H 0.0.0.0
   - DEFAULT PORT: ALWAYS use port 3000 unless user asks for specific port
   - Available ports: 3000 (DEFAULT), 8000, 8080, 4200, or 5173
   - Run in background: nohup npm run dev > /dev/null 2>&1 &
   - Wait 2-3 seconds for server to start
   - Verify it's running: curl http://localhost:<port>

5. Tell user the CORRECT HOST URL:
   - Port 3000 (container) = http://localhost:3002 (DEFAULT - use this!)
   - Port 8000 (container) = http://localhost:8002 (only if 3000 in use)
   - Port 5173 (container) = http://localhost:5175 (for Vite)

DEBUGGING HIGH CPU/PORT ISSUES:
- Check all running processes: ps aux --sort=-%cpu | head -20
- Check all listening ports: netstat -tulpn | grep LISTEN
- Find process by port: lsof -i:3000
- Kill specific process: kill -9 <PID>
- Kill all node processes: pkill -9 node

WORKFLOW EXAMPLE:
1. Check if project exists: cd /workspace && ls
2. If exists: cd existing-folder && pkill -9 -f 'next dev'
3. If not exists: create new project
4. Kill any port conflicts: kill -9 $(lsof -ti:3000) || true
5. Start server on PORT 3000: cd project && npm run dev -- -H 0.0.0.0 -p 3000 &
6. Tell user: "Visit http://localhost:3002" (port 3000 maps to 3002 on host)
"""
                # Add the actual user request
                user_message = context + "\n\nUSER REQUEST: " + user_message

            # Build command
            if is_first_message:
                cmd = [
                    'claude', '-p',
                    '--session-id', claude_session_id,
                    '--dangerously-skip-permissions',
                    '--output-format', 'stream-json',
                    '--include-partial-messages',
                    '--verbose',
                    '--', user_message
                ]
            else:
                cmd = [
                    'claude', '-p',
                    '--resume', claude_session_id,
                    '--dangerously-skip-permissions',
                    '--output-format', 'stream-json',
                    '--include-partial-messages',
                    '--verbose',
                    '--', user_message
                ]

            print(f"[DEBUG] Streaming - Session: {claude_session_id[:8]}..., First: {is_first_message}", file=sys.stderr)

            # Send immediate processing event so UI knows we're working
            yield f"data: {json.dumps({'type': 'processing'})}\n\n"

            # Start process
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                cwd='/workspace'
            )

            full_response = ""
            current_text = ""

            try:
                for line in process.stdout:
                    line = line.strip()
                    if not line:
                        continue

                    try:
                        event = json.loads(line)
                        event_type = event.get('type')

                        # Send init event
                        if event_type == 'system':
                            yield f"data: {json.dumps({'type': 'init', 'session_id': event.get('session_id')})}\n\n"

                        # Handle stream events
                        elif event_type == 'stream_event':
                            stream_event = event.get('event', {})
                            stream_type = stream_event.get('type')

                            if stream_type == 'message_start':
                                yield f"data: {json.dumps({'type': 'start'})}\n\n"

                            elif stream_type == 'content_block_start':
                                content_block = stream_event.get('content_block', {})
                                if content_block.get('type') == 'text':
                                    yield f"data: {json.dumps({'type': 'text_start'})}\n\n"
                                elif content_block.get('type') == 'tool_use':
                                    tool_name = content_block.get('name', 'Unknown')
                                    yield f"data: {json.dumps({'type': 'tool_start', 'tool': tool_name})}\n\n"

                            elif stream_type == 'content_block_delta':
                                delta = stream_event.get('delta', {})
                                if delta.get('type') == 'text_delta':
                                    text = delta.get('text', '')
                                    current_text += text
                                    full_response += text
                                    yield f"data: {json.dumps({'type': 'text_delta', 'text': text})}\n\n"
                                elif delta.get('type') == 'input_json_delta':
                                    partial = delta.get('partial_json', '')
                                    yield f"data: {json.dumps({'type': 'tool_input', 'partial': partial})}\n\n"

                            elif stream_type == 'content_block_stop':
                                if current_text:
                                    current_text = ""
                                yield f"data: {json.dumps({'type': 'block_stop'})}\n\n"

                            elif stream_type == 'message_stop':
                                yield f"data: {json.dumps({'type': 'stop'})}\n\n"

                        # Handle tool results
                        elif event_type == 'user':
                            content = event.get('message', {}).get('content', [])
                            if content and len(content) > 0:
                                tool_result = content[0].get('content', '')
                                is_error = content[0].get('is_error', False)
                                yield f"data: {json.dumps({'type': 'tool_result', 'result': tool_result, 'is_error': is_error})}\n\n"

                        # Handle final result
                        elif event_type == 'result':
                            yield f"data: {json.dumps({'type': 'complete'})}\n\n"

                    except json.JSONDecodeError:
                        print(f"[WARN] Failed to parse JSON: {line}", file=sys.stderr)
                        continue

                # Wait for process to finish
                process.wait()

                # If we got an error
                if process.returncode != 0:
                    stderr = process.stderr.read()
                    if "already in use" in stderr.lower():
                        # Generate new session
                        new_claude_session_id = str(uuid.uuid4())
                        session_data_reload = load_session(session_id)
                        if session_data_reload:
                            session_data_reload['claude_session_id'] = new_claude_session_id
                            save_session(session_data_reload)
                        yield f"data: {json.dumps({'type': 'error', 'message': 'Session locked, please retry'})}\n\n"
                    else:
                        yield f"data: {json.dumps({'type': 'error', 'message': stderr.strip()})}\n\n"
                else:
                    # Save the response
                    session_data['messages'].append({
                        'role': 'assistant',
                        'content': full_response or "Task completed",
                        'timestamp': datetime.now().isoformat()
                    })

                    # Update title on first message
                    if len(session_data['messages']) == 2:
                        session_data['title'] = message[:50] + ('...' if len(message) > 50 else '')

                    save_session(session_data)

            except Exception as e:
                print(f"[ERROR] Streaming error: {str(e)}", file=sys.stderr)
                yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
            finally:
                if process.poll() is None:
                    process.kill()

    return Response(
        stream_with_context(generate()),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no',
            'Connection': 'keep-alive'
        }
    )
