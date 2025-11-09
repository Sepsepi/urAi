"""
HTML Templates for Claude Agent Web UI
"""

# ============================================================================
# HTML TEMPLATES
# ============================================================================

# ----------------------------------------------------------------------------
# Setup Template - Authentication Required
# ----------------------------------------------------------------------------
SETUP_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>urAi setup</title>
    <style>
        body {
            font-family: Monaco, Menlo, Consolas, monospace;
            max-width: 700px;
            margin: 100px auto;
            padding: 40px;
            background: #0d1117;
            color: #c9d1d9;
        }
        .card {
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 6px;
            padding: 30px;
        }
        h1 {
            color: #58a6ff;
            margin-bottom: 8px;
            font-size: 18px;
            font-weight: 600;
        }
        .subtitle {
            color: #8b949e;
            margin-bottom: 25px;
            font-size: 13px;
        }
        .step {
            background: #0d1117;
            padding: 16px;
            margin: 12px 0;
            border-radius: 4px;
            border-left: 3px solid #58a6ff;
            border: 1px solid #30363d;
        }
        .step-number {
            display: inline-block;
            background: #238636;
            color: white;
            width: 24px;
            height: 24px;
            border-radius: 3px;
            text-align: center;
            line-height: 24px;
            margin-right: 8px;
            font-weight: bold;
            font-size: 12px;
        }
        strong {
            color: #c9d1d9;
            font-size: 12px;
        }
        code {
            background: #0d1117;
            color: #79c0ff;
            padding: 10px 14px;
            border-radius: 4px;
            display: block;
            margin: 10px 0;
            font-family: Monaco, monospace;
            font-size: 11px;
            border: 1px solid #30363d;
        }
        button {
            background: #238636;
            color: white;
            border: 1px solid #2ea043;
            padding: 10px 20px;
            border-radius: 4px;
            font-size: 12px;
            cursor: pointer;
            margin-top: 20px;
            font-family: Monaco, monospace;
            font-weight: 600;
        }
        button:hover {
            background: #2ea043;
            border-color: #3fb950;
        }
        .note {
            background: #1c2128;
            border: 1px solid #f0883e;
            border-left: 3px solid #f0883e;
            padding: 12px;
            border-radius: 4px;
            margin: 16px 0;
            font-size: 11px;
        }
        .note strong {
            color: #f0883e;
        }
        p {
            font-size: 12px;
            color: #8b949e;
            margin: 8px 0;
        }
    </style>
</head>
<body>
    <div class="card">
        <h1>[ urAi ] setup</h1>
        <p class="subtitle">authenticate with your claude account to get started</p>

        <div class="step">
            <span class="step-number">1</span>
            <strong>open a terminal in this container</strong>
            <code>docker exec -it $(docker ps | grep claude-agent | awk '{print $1}') bash</code>
        </div>

        <div class="step">
            <span class="step-number">2</span>
            <strong>run the setup command</strong>
            <code>claude setup-token</code>
        </div>

        <div class="step">
            <span class="step-number">3</span>
            <strong>follow the prompts to sign in</strong>
            <p>requires a claude subscription (pro or teams)</p>
        </div>

        <div class="note">
            <strong>tip:</strong> your authentication will persist if you mount the claude config directory:
            <code>docker run -v claude-auth:/home/claude/.claude -p 5000:5000 claude-agent-ui</code>
        </div>

        <button onclick="location.reload()">refresh after authentication</button>
    </div>
</body>
</html>
"""

# ----------------------------------------------------------------------------
# Chat Template - Main Application Interface
# ----------------------------------------------------------------------------

# ----------------------------------------------------------------------------
# Chat Template - Main Application Interface
# ----------------------------------------------------------------------------
CHAT_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>urAi terminal</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: Monaco, Menlo, Consolas, monospace;
            background: #0d1117;
            color: #c9d1d9;
            height: 100vh;
            display: flex;
            flex-direction: column;
        }
        .header {
            background: #161b22;
            padding: 12px 20px;
            border-bottom: 1px solid #30363d;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 20px;
        }
        .header h1 {
            color: #58a6ff;
            font-size: 16px;
            font-weight: 600;
            letter-spacing: 0.5px;
        }
        .header-controls {
            display: flex;
            gap: 10px;
            align-items: center;
        }
        .session-container {
            position: relative;
            display: inline-block;
        }
        .session-selector {
            padding: 6px 60px 6px 10px;
            border: 1px solid #30363d;
            border-radius: 4px;
            background: #0d1117;
            color: #c9d1d9;
            font-size: 12px;
            font-family: Monaco, monospace;
            outline: none;
            min-width: 200px;
            cursor: pointer;
            appearance: none;
            -webkit-appearance: none;
            -moz-appearance: none;
        }
        .session-selector:focus {
            border-color: #58a6ff;
            background: #161b22;
        }
        .session-actions-inline {
            position: absolute;
            right: 8px;
            top: 50%;
            transform: translateY(-50%);
            display: flex;
            gap: 4px;
            z-index: 10;
        }
        .session-icon-btn {
            background: transparent;
            border: none;
            cursor: pointer;
            padding: 2px 4px;
            transition: all 0.2s;
            line-height: 1;
            font-size: 12px;
            font-weight: bold;
            pointer-events: auto;
        }
        .rename-session-btn {
            color: #58a6ff;
        }
        .rename-session-btn:hover {
            color: #79c0ff;
            transform: scale(1.1);
        }
        .delete-session-btn {
            color: #8b949e;
        }
        .delete-session-btn:hover {
            color: #f85149;
            transform: scale(1.15);
        }
        .new-chat-btn {
            background: #238636;
            color: #ffffff;
            border: 1px solid #2ea043;
            padding: 6px 12px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
            transition: background 0.2s;
            font-family: Monaco, monospace;
        }
        .new-chat-btn:hover {
            background: #2ea043;
            border-color: #3fb950;
        }
        .status {
            color: #3fb950;
            font-size: 12px;
        }
        .container {
            flex: 1;
            display: flex;
            gap: 1px;
            max-width: 100%;
            width: 100%;
            padding: 0;
            overflow: hidden;
            background: #30363d;
        }
        .chat-panel {
            flex: 1;
            display: flex;
            flex-direction: column;
            min-width: 500px;
            background: #0d1117;
        }
        .preview-panel {
            flex: 1;
            display: flex;
            flex-direction: column;
            background: #161b22;
            overflow: hidden;
        }
        .preview-header {
            padding: 8px 12px;
            border-bottom: 1px solid #30363d;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
            background: #161b22;
        }
        .preview-url {
            flex: 1;
            padding: 4px 8px;
            border: 1px solid #30363d;
            border-radius: 3px;
            font-size: 11px;
            font-family: Monaco, monospace;
            background: #0d1117;
            color: #8b949e;
        }
        .preview-url:focus {
            outline: none;
            border-color: #58a6ff;
            background: #161b22;
        }
        .preview-btn {
            background: #21262d;
            color: #c9d1d9;
            border: 1px solid #30363d;
            padding: 4px 10px;
            border-radius: 3px;
            font-size: 11px;
            font-weight: 500;
            cursor: pointer;
            white-space: nowrap;
            font-family: Monaco, monospace;
        }
        .preview-btn:hover {
            background: #30363d;
            border-color: #484f58;
        }
        .preview-btn.secondary {
            background: #0d1117;
            color: #8b949e;
            border: 1px solid #30363d;
        }
        .preview-btn.secondary:hover {
            background: #161b22;
            color: #c9d1d9;
        }
        #preview {
            flex: 1;
            border: none;
            background: #0d1117;
        }
        #chat {
            flex: 1;
            background: #0d1117;
            padding: 16px;
            overflow-y: auto;
            margin-bottom: 0;
        }
        .message {
            margin: 8px 0;
            padding: 8px 12px;
            border-radius: 3px;
            max-width: 85%;
            animation: fadeIn 0.2s;
            font-family: Monaco, Menlo, Consolas, monospace;
            line-height: 1.5;
            font-size: 12px;
        }
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(5px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .user {
            background: #1f6feb;
            color: #ffffff;
            margin-left: auto;
            border: 1px solid #388bfd;
        }
        .agent {
            background: #161b22;
            color: #c9d1d9;
            white-space: pre-wrap;
            word-wrap: break-word;
            border: 1px solid #30363d;
        }
        .status {
            background: linear-gradient(135deg, #161b22 0%, #1c2128 100%);
            color: #58a6ff;
            font-family: Monaco, Menlo, monospace;
            font-size: 11px;
            padding: 10px 14px;
            border-left: 3px solid #58a6ff;
            margin: 8px 0;
            font-style: italic;
            position: relative;
            overflow: hidden;
            border-radius: 6px;
            box-shadow: 0 2px 8px rgba(88, 166, 255, 0.1);
        }
        .status::before {
            content: '';
            position: absolute;
            left: 0;
            top: 0;
            height: 100%;
            width: 3px;
            background: linear-gradient(to bottom, transparent, #58a6ff, transparent);
            animation: scan 1.5s ease-in-out infinite;
        }
        .status::after {
            content: '';
            position: absolute;
            right: 10px;
            top: 50%;
            width: 8px;
            height: 8px;
            background: #58a6ff;
            border-radius: 50%;
            transform: translateY(-50%);
            animation: pulse 2s ease-in-out infinite;
        }
        @keyframes scan {
            0%, 100% { transform: translateY(-100%); opacity: 0; }
            50% { opacity: 1; }
        }
        @keyframes pulse {
            0%, 100% { opacity: 0.3; transform: translateY(-50%) scale(0.8); }
            50% { opacity: 1; transform: translateY(-50%) scale(1.2); }
        }
        .tool-indicator {
            background: rgba(28, 33, 40, 0.4);
            color: #b87a4e;
            border-left: 2px solid #8b5a3c;
            padding: 6px 10px;
            margin: 4px 0 4px 16px;
            font-family: Monaco, Menlo, monospace;
            font-size: 9px;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
            border: 1px solid rgba(33, 38, 45, 0.5);
            border-radius: 4px;
            box-shadow: none;
            opacity: 0.8;
        }
        .tool-indicator:hover {
            background: rgba(33, 38, 45, 0.6);
            border-left-color: #b87a4e;
            transform: translateX(2px);
            opacity: 1;
        }
        .tool-indicator-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .tool-indicator-header::after {
            content: '▼';
            font-size: 10px;
            color: #58a6ff;
            margin-left: auto;
            transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
        }
        .tool-indicator.collapsed .tool-indicator-header::after {
            transform: rotate(-90deg);
        }
        .tool-details {
            margin-top: 10px;
            padding: 10px;
            background: rgba(13, 17, 23, 0.6);
            border-radius: 4px;
            border: 1px solid #30363d;
            font-size: 10px;
            color: #8b949e;
            max-height: 300px;
            overflow-y: auto;
            animation: slideDown 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
        }
        .tool-details.hidden {
            display: none;
        }
        @keyframes slideDown {
            from {
                opacity: 0;
                max-height: 0;
                transform: translateY(-10px);
            }
            to {
                opacity: 1;
                max-height: 300px;
                transform: translateY(0);
            }
        }
        .tool-result {
            background: #0d1117;
            color: #8b949e;
            border-left: 2px solid #30363d;
            padding: 8px 12px;
            margin: 6px 0;
            font-family: Monaco, Menlo, monospace;
            font-size: 11px;
            white-space: pre-wrap;
            max-height: 200px;
            overflow-y: auto;
            border: 1px solid #21262d;
            border-radius: 3px;
            animation: fadeInUp 0.3s ease;
        }
        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(10px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        .loading-animation {
            display: inline-block;
            margin-left: 8px;
            font-size: 16px;
            line-height: 1;
            animation: bounce 0.8s ease-in-out infinite;
        }
        @keyframes bounce {
            0%, 100% { transform: translateY(0) rotate(0deg); }
            25% { transform: translateY(-5px) rotate(-8deg); }
            50% { transform: translateY(0) rotate(0deg); }
            75% { transform: translateY(-5px) rotate(8deg); }
        }
        .typing-cursor {
            display: inline-block;
            width: 2px;
            height: 1em;
            background: #58a6ff;
            margin-left: 2px;
            animation: blink 1s infinite;
        }
        @keyframes blink {
            0%, 50% { opacity: 1; }
            51%, 100% { opacity: 0; }
        }
        /* Custom scrollbar */
        #chat::-webkit-scrollbar {
            width: 10px;
        }
        #chat::-webkit-scrollbar-track {
            background: #0d1117;
        }
        #chat::-webkit-scrollbar-thumb {
            background: #30363d;
            border-radius: 5px;
        }
        #chat::-webkit-scrollbar-thumb:hover {
            background: #484f58;
        }
        .tool-result::-webkit-scrollbar {
            width: 6px;
        }
        .tool-result::-webkit-scrollbar-track {
            background: #0d1117;
        }
        .tool-result::-webkit-scrollbar-thumb {
            background: #30363d;
            border-radius: 3px;
        }
        .tool-result::-webkit-scrollbar-thumb:hover {
            background: #484f58;
        }
        .mode-tab-container {
            position: absolute;
            top: -2px;
            left: 8px;
            z-index: 100;
        }
        .mode-tab {
            background: #238636;
            border: 1px solid #2ea043;
            border-radius: 3px 3px 0 0;
            padding: 1px 4px;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
            display: flex;
            align-items: center;
            gap: 6px;
            box-shadow: 0 1px 4px rgba(35, 134, 54, 0.3);
            height: 4px;
            overflow: hidden;
        }
        .mode-tab:hover {
            background: #2ea043;
            padding: 6px 12px;
            height: auto;
            top: -8px;
            position: relative;
            box-shadow: 0 4px 16px rgba(35, 134, 54, 0.5);
            transition: all 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
        }
        .mode-tab-header {
            display: flex;
            align-items: center;
            gap: 4px;
            white-space: nowrap;
            color: #ffffff;
            font-size: 10px;
            font-weight: 600;
        }
        .mode-tab-icon {
            font-size: 12px;
            display: none;
        }
        .mode-tab:hover .mode-tab-icon {
            display: inline;
        }
        .mode-tab-label {
            max-width: 0;
            overflow: hidden;
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        }
        .mode-tab:hover .mode-tab-label {
            max-width: 50px;
        }
        .mode-options {
            display: flex;
            gap: 6px;
            max-width: 0;
            overflow: hidden;
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        }
        .mode-tab:hover .mode-options {
            max-width: 500px;
        }
        .mode-option {
            padding: 6px 14px;
            font-size: 11px;
            font-weight: 500;
            cursor: pointer;
            border-radius: 4px;
            transition: all 0.3s;
            background: #0d1117;
            color: #c9d1d9;
            border: 1px solid #30363d;
            font-family: Monaco, monospace;
            white-space: nowrap;
            display: flex;
            flex-direction: column;
            align-items: center;
        }
        .mode-option:hover {
            color: #ffffff;
            background: #21262d;
            border-color: #484f58;
            transform: scale(1.05);
        }
        .mode-option.active {
            background: #58a6ff;
            color: #ffffff;
            border-color: #79c0ff;
        }
        .mode-option.active:hover {
            background: #79c0ff;
        }
        .mode-option-hint {
            font-size: 9px;
            color: #6e7681;
            margin-top: 2px;
        }
        .mode-option.active .mode-option-hint {
            color: #c9d1d9;
        }
        .input-area {
            background: #161b22;
            border-top: 1px solid #30363d;
            padding: 12px;
            display: flex;
            gap: 8px;
            position: relative;
        }
        #input {
            flex: 1;
            border: 1px solid #30363d;
            border-radius: 3px;
            padding: 8px 12px;
            font-size: 12px;
            outline: none;
            background: #0d1117;
            color: #c9d1d9;
            font-family: Monaco, Menlo, monospace;
        }
        #input:focus {
            border-color: #58a6ff;
            background: #161b22;
        }
        #input::placeholder {
            color: #6e7681;
        }
        #send {
            background: #238636;
            color: #ffffff;
            border: 1px solid #2ea043;
            border-radius: 3px;
            padding: 8px 20px;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
            transition: background 0.2s;
            font-family: Monaco, monospace;
        }
        #send:hover {
            background: #2ea043;
            border-color: #3fb950;
        }
        #send:disabled {
            background: #21262d;
            border-color: #30363d;
            color: #6e7681;
            cursor: not-allowed;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>[ urAi ]</h1>
        <div class="header-controls">
            <div class="session-container">
                <select id="sessionSelector" class="session-selector">
                    <option value="">loading sessions...</option>
                </select>
                <div class="session-actions-inline">
                    <button id="renameSessionBtn" class="session-icon-btn rename-session-btn" title="Rename session">✎</button>
                    <button id="deleteSessionBtn" class="session-icon-btn delete-session-btn" title="Delete session">✕</button>
                </div>
            </div>
            <button id="newChatBtn" class="new-chat-btn">new session</button>
            <div class="status">authenticated</div>
        </div>
    </div>

    <div class="container">
        <div class="chat-panel">
            <div id="chat"></div>
            <div class="input-area">
                <input type="text" id="input" placeholder="enter your prompt...">
                <button id="send">send</button>
                <div class="mode-tab-container">
                    <div class="mode-tab" id="modeTab">
                        <div class="mode-tab-header">
                            <span class="mode-tab-icon">⚡</span>
                            <span class="mode-tab-label">mode</span>
                        </div>
                        <div class="mode-options">
                            <button class="mode-option active" data-mode="regular">
                                regular
                                <div class="mode-option-hint">full execution</div>
                            </button>
                            <button class="mode-option" data-mode="thinking">
                                thinking
                                <div class="mode-option-hint">deep analysis</div>
                            </button>
                            <button class="mode-option" data-mode="plan">
                                plan
                                <div class="mode-option-hint">interactive planning</div>
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        <div class="preview-panel">
            <div class="preview-header">
                <input type="text" id="previewUrl" class="preview-url" value="http://localhost:3002" placeholder="preview url (e.g., http://localhost:3002)">
                <button id="refreshPreview" class="preview-btn secondary">refresh</button>
                <button id="openNewTab" class="preview-btn">new tab</button>
            </div>
            <iframe id="preview" src="http://localhost:3002"></iframe>
        </div>
    </div>

    <script>
        const chat = document.getElementById('chat');
        const input = document.getElementById('input');
        const send = document.getElementById('send');
        const sessionSelector = document.getElementById('sessionSelector');
        const newChatBtn = document.getElementById('newChatBtn');
        const renameSessionBtn = document.getElementById('renameSessionBtn');
        const deleteSessionBtn = document.getElementById('deleteSessionBtn');
        const previewUrl = document.getElementById('previewUrl');
        const preview = document.getElementById('preview');
        const refreshPreview = document.getElementById('refreshPreview');
        const openNewTab = document.getElementById('openNewTab');
        const modeOptions = document.querySelectorAll('.mode-option');
        let currentSessionId = null;
        let selectedMode = 'regular';

        // Preview handlers
        previewUrl.addEventListener('change', () => {
            preview.src = previewUrl.value;
        });
        previewUrl.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                preview.src = previewUrl.value;
            }
        });
        refreshPreview.addEventListener('click', () => {
            // Force reload by setting src to empty then back to URL
            const url = preview.src;
            preview.src = '';
            setTimeout(() => { preview.src = url; }, 10);
        });
        openNewTab.addEventListener('click', () => {
            window.open(previewUrl.value, '_blank');
        });

        async function loadSessions() {
            try {
                const response = await fetch('/sessions/list');
                const data = await response.json();

                sessionSelector.innerHTML = '';
                if (data.sessions && data.sessions.length > 0) {
                    data.sessions.forEach(session => {
                        const option = document.createElement('option');
                        option.value = session.id;
                        option.textContent = session.title + ' (' + session.message_count + ' messages)';
                        sessionSelector.appendChild(option);
                    });
                    currentSessionId = data.sessions[0].id;
                    sessionSelector.value = currentSessionId;
                    await loadSession(currentSessionId);
                } else {
                    await createNewSession();
                }
            } catch (error) {
                console.error('Error loading sessions:', error);
            }
        }

        async function createNewSession() {
            try {
                const response = await fetch('/sessions/create', { method: 'POST' });
                const session = await response.json();
                currentSessionId = session.id;
                await loadSessions();
            } catch (error) {
                console.error('Error creating session:', error);
            }
        }

        async function loadSession(sessionId) {
            try {
                chat.innerHTML = '';
                const response = await fetch('/sessions/' + sessionId);
                const session = await response.json();

                session.messages.forEach(msg => {
                    if (msg.role === 'user') {
                        addMessage(msg.content, 'user');
                    } else if (msg.role === 'assistant') {
                        addMessage(msg.content, 'agent');
                    }
                });
            } catch (error) {
                console.error('Error loading session:', error);
            }
        }

        sessionSelector.addEventListener('change', (e) => {
            currentSessionId = e.target.value;
            loadSession(currentSessionId);
        });

        newChatBtn.addEventListener('click', createNewSession);

        // Rename session
        renameSessionBtn.addEventListener('click', async (e) => {
            e.preventDefault();
            e.stopPropagation();

            if (!currentSessionId) return;

            const currentSession = await fetch('/sessions/' + currentSessionId).then(r => r.json());
            const newTitle = prompt('Enter new session name:', currentSession.title);

            if (newTitle && newTitle.trim()) {
                try {
                    const response = await fetch('/sessions/' + currentSessionId + '/rename', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ title: newTitle.trim() })
                    });

                    if (response.ok) {
                        await loadSessions();
                        sessionSelector.value = currentSessionId;
                    }
                } catch (error) {
                    console.error('Error renaming session:', error);
                }
            }
        });

        // Delete session
        deleteSessionBtn.addEventListener('click', async (e) => {
            e.preventDefault();
            e.stopPropagation();

            if (!currentSessionId) return;

            if (confirm('Are you sure you want to delete this session?')) {
                try {
                    const response = await fetch('/sessions/' + currentSessionId, {
                        method: 'DELETE'
                    });

                    if (response.ok) {
                        await loadSessions();
                    }
                } catch (error) {
                    console.error('Error deleting session:', error);
                }
            }
        });

        // Mode selector handlers
        modeOptions.forEach(option => {
            option.addEventListener('click', (e) => {
                e.stopPropagation();
                modeOptions.forEach(opt => opt.classList.remove('active'));
                option.classList.add('active');
                selectedMode = option.dataset.mode;
            });
        });

        function addMessage(content, type) {
            const msg = document.createElement('div');
            msg.className = 'message ' + type;
            msg.textContent = content;
            chat.appendChild(msg);
            chat.scrollTop = chat.scrollHeight;
            return msg;
        }

        const funMessages = [
            'vibing with the code',
            'brewing some magic',
            'grooving through files',
            'sprinkling pixel dust',
            'conjuring solutions',
            'dancing with data',
            'cooking up features',
            'weaving code threads',
            'summoning intelligence',
            'mixing binary potions',
            'orchestrating bits',
            'painting with logic',
            'juggling electrons',
            'channeling the matrix'
        ];

        // All available animations (30% slower = intervals * 1.3)
        const animations = [
            {
                name: 'toggle13',
                interval: 104,  // 80 * 1.3
                frames: ['=', '*', '-']
            },
            {
                name: 'arrow',
                interval: 130,  // 100 * 1.3
                frames: ['←', '↖', '↑', '↗', '→', '↘', '↓', '↙']
            },
            {
                name: 'arrow2',
                interval: 104,  // 80 * 1.3
                frames: ['⬆️ ', '↗️ ', '➡️ ', '↘️ ', '⬇️ ', '↙️ ', '⬅️ ', '↖️ ']
            },
            {
                name: 'arrow3',
                interval: 156,  // 120 * 1.3
                frames: ['▹▹▹▹▹', '▸▹▹▹▹', '▹▸▹▹▹', '▹▹▸▹▹', '▹▹▹▸▹', '▹▹▹▹▸']
            },
            {
                name: 'bouncingBar',
                interval: 104,  // 80 * 1.3
                frames: ['[    ]', '[=   ]', '[==  ]', '[=== ]', '[====]', '[ ===]', '[  ==]', '[   =]', '[    ]', '[   =]', '[  ==]', '[ ===]', '[====]', '[=== ]', '[==  ]', '[=   ]']
            },
            {
                name: 'bouncingBall',
                interval: 104,  // 80 * 1.3
                frames: ['( ●    )', '(  ●   )', '(   ●  )', '(    ● )', '(     ●)', '(    ● )', '(   ●  )', '(  ●   )', '( ●    )', '(●     )']
            },
            {
                name: 'smiley',
                interval: 260,  // 200 * 1.3
                frames: ['😄 ', '😝 ']
            }
        ];

        // Start with random animation
        let currentAnimationIndex = Math.floor(Math.random() * animations.length);
        let asciiFrames = animations[currentAnimationIndex].frames;
        let animationInterval = animations[currentAnimationIndex].interval;

        function addStatus(content) {
            const status = document.createElement('div');
            status.className = 'status';

            const textSpan = document.createElement('span');
            textSpan.className = 'status-text';

            const animSpan = document.createElement('span');
            animSpan.className = 'loading-animation';

            let messageInterval;
            let frameInterval;
            let animationRotationInterval;
            let frameIndex = 0;

            const updateMessage = () => {
                const randomMsg = funMessages[Math.floor(Math.random() * funMessages.length)];
                textSpan.textContent = randomMsg;
            };

            const updateFrame = () => {
                animSpan.textContent = asciiFrames[frameIndex];
                frameIndex = (frameIndex + 1) % asciiFrames.length;
            };

            const rotateAnimation = () => {
                // Move to next animation
                currentAnimationIndex = (currentAnimationIndex + 1) % animations.length;
                asciiFrames = animations[currentAnimationIndex].frames;
                animationInterval = animations[currentAnimationIndex].interval;

                // Reset frame index and restart frame interval with new timing
                frameIndex = 0;
                clearInterval(frameInterval);
                frameInterval = setInterval(updateFrame, animationInterval);
                status._frameInterval = frameInterval;
            };

            // Start with random message and first frame
            updateMessage();
            updateFrame();

            status.appendChild(textSpan);
            status.appendChild(animSpan);

            // Change message every 3 seconds
            messageInterval = setInterval(updateMessage, 3000);

            // Change frame based on selected animation's interval
            frameInterval = setInterval(updateFrame, animationInterval);

            // Rotate to next animation every 5 seconds
            animationRotationInterval = setInterval(rotateAnimation, 5000);

            // Store intervals so we can clear them later
            status._messageInterval = messageInterval;
            status._frameInterval = frameInterval;
            status._animationRotationInterval = animationRotationInterval;

            chat.appendChild(status);
            chat.scrollTop = chat.scrollHeight;
            return status;
        }

        function addToolIndicator(toolName, toolData) {
            const tool = document.createElement('div');
            tool.className = 'tool-indicator collapsed';
            tool.dataset.expanded = 'false';

            const header = document.createElement('div');
            header.className = 'tool-indicator-header';
            header.textContent = '> running ' + toolName.toLowerCase() + '...';
            tool.appendChild(header);

            if (toolData) {
                const details = document.createElement('div');
                details.className = 'tool-details hidden';
                details.textContent = 'tool: ' + toolName + '\\nwaiting for parameters...';
                tool.appendChild(details);
            }

            tool.addEventListener('click', function() {
                const details = this.querySelector('.tool-details');
                if (details) {
                    const isExpanded = this.dataset.expanded === 'true';
                    this.dataset.expanded = isExpanded ? 'false' : 'true';
                    details.classList.toggle('hidden');
                    if (isExpanded) {
                        this.classList.add('collapsed');
                    } else {
                        this.classList.remove('collapsed');
                    }
                }
            });

            chat.appendChild(tool);
            chat.scrollTop = chat.scrollHeight;
            return tool;
        }

        function filterImportantInfo(text, toolName) {
            if (!text) return '';

            // For file operations, show what changed
            if (toolName === 'Write' || toolName === 'Edit') {
                return 'modified files and code';
            }

            // For bash, show the command
            if (toolName === 'Bash') {
                const cmdMatch = text.match(/command[:\\s]+(.+?)\\n/i);
                if (cmdMatch) return 'running: ' + cmdMatch[1].substring(0, 100);
            }

            // For grep/glob, show what was found
            if (toolName === 'Grep' || toolName === 'Glob') {
                const lines = text.split('\\n').filter(l => l.trim());
                return 'found ' + lines.length + ' matches';
            }

            // Show first 200 chars for everything else
            return text.substring(0, 200) + (text.length > 200 ? '...' : '');
        }

        function updateToolIndicator(tool, params) {
            let details = tool.querySelector('.tool-details');
            if (!details) {
                details = document.createElement('div');
                details.className = 'tool-details hidden';
                tool.appendChild(details);
            }

            // Get tool name from header
            const header = tool.querySelector('.tool-indicator-header');
            const toolName = header ? header.textContent.match(/running (\\w+)/i)?.[1] : '';

            try {
                const paramObj = JSON.parse(params);
                let formatted = '';

                // Filter important parameters based on tool type
                if (toolName === 'Bash' && paramObj.command) {
                    formatted = 'command: ' + paramObj.command.substring(0, 150);
                } else if ((toolName === 'Edit' || toolName === 'Write') && paramObj.file_path) {
                    formatted = 'file: ' + paramObj.file_path;
                } else if (toolName === 'Read' && paramObj.file_path) {
                    formatted = 'reading: ' + paramObj.file_path;
                } else {
                    // Show key parameters
                    for (const [key, value] of Object.entries(paramObj)) {
                        if (key !== 'description' && typeof value === 'string' && value.length < 200) {
                            formatted += key + ': ' + value + '\\n';
                        }
                    }
                }

                details.textContent = formatted || 'processing...';
            } catch (e) {
                details.textContent = params.substring(0, 200);
            }
        }

        function addToolResult(result) {
            const resultEl = document.createElement('div');
            resultEl.className = 'tool-result';
            resultEl.textContent = result;
            chat.appendChild(resultEl);
            chat.scrollTop = chat.scrollHeight;
            return resultEl;
        }

        let messageQueue = [];
        let isProcessing = false;
        let currentAbortController = null;

        async function sendMessage() {
            const message = input.value.trim();
            if (!message || !currentSessionId) return;

            // Add to queue if already processing
            if (isProcessing) {
                messageQueue.push(message);
                input.value = '';
                addMessage(message + ' [queued]', 'user');
                return;
            }

            addMessage(message, 'user');
            input.value = '';
            send.disabled = true;
            isProcessing = true;

            // Show initial status
            let statusEl = addStatus();
            console.log('[STATUS] Created status indicator:', statusEl);
            let responseEl = null;
            let currentText = '';
            let currentTool = null;
            currentAbortController = new AbortController();

            // Force a small delay to ensure status is rendered
            await new Promise(resolve => setTimeout(resolve, 100));

            try {
                const response = await fetch('/query/stream', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        message,
                        session_id: currentSessionId,
                        mode: selectedMode
                    }),
                    signal: currentAbortController.signal
                });

                if (!response.ok) {
                    statusEl.remove();
                    if (response.status === 401) {
                        addMessage('error: not authenticated. please refresh and authenticate.', 'agent');
                        setTimeout(() => location.reload(), 2000);
                    } else {
                        const error = await response.json().catch(() => ({error: response.statusText}));
                        addMessage('error: ' + (error.error || response.statusText), 'agent');
                    }
                    send.disabled = false;
                    return;
                }

                const reader = response.body.getReader();
                const decoder = new TextDecoder();
                let buffer = '';

                while (true) {
                    const {done, value} = await reader.read();
                    if (done) break;

                    buffer += decoder.decode(value, {stream: true});
                    const lines = buffer.split('\\n');
                    buffer = lines.pop(); // Keep incomplete line in buffer

                    for (const line of lines) {
                        if (!line.trim() || !line.startsWith('data: ')) continue;

                        const jsonStr = line.substring(6); // Remove 'data: ' prefix
                        try {
                            const event = JSON.parse(jsonStr);

                            switch(event.type) {
                                case 'processing':
                                    // Backend confirmed it's processing - status should already be visible
                                    console.log('[EVENT] processing - CLI started, status:', statusEl);
                                    break;

                                case 'init':
                                    console.log('[EVENT] init - status should be visible:', statusEl);
                                    break;

                                case 'start':
                                    console.log('[EVENT] start - status should be visible:', statusEl);
                                    break;

                                case 'text_start':
                                    console.log('[EVENT] text_start - status:', statusEl);
                                    currentText = '';
                                    break;

                                case 'text_delta':
                                    if (event.text) {
                                        console.log('[EVENT] text_delta - statusEl:', statusEl, 'responseEl:', responseEl, 'text:', event.text.substring(0, 20));

                                        // Don't remove status when text arrives - keep it visible!
                                        // Status will be removed at the end (stop event)

                                        if (!responseEl) {
                                            responseEl = addMessage('', 'agent');
                                        }
                                        currentText += event.text;
                                        responseEl.textContent = currentText;
                                        chat.scrollTop = chat.scrollHeight;
                                    }
                                    break;

                                case 'tool_start':
                                    // Don't remove previous tools - let them accumulate
                                    console.log('[TOOL] Starting tool:', event.tool);
                                    currentTool = addToolIndicator(event.tool, true);
                                    break;

                                case 'tool_input':
                                    if (currentTool && event.partial) {
                                        updateToolIndicator(currentTool, event.partial);
                                    }
                                    break;

                                case 'tool_result':
                                    if (currentTool) {
                                        console.log('[TOOL] Tool completed');
                                        const header = currentTool.querySelector('.tool-indicator-header');

                                        // Extract tool name safely
                                        const match = header?.textContent.match(/running (\\w+)/i);
                                        const toolName = (match && match[1]) ? match[1] : 'tool';

                                        if (header) {
                                            header.textContent = '> completed ' + toolName.toLowerCase();
                                        }
                                        currentTool.style.borderLeftColor = '#3fb950';
                                        currentTool.style.color = '#8b949e';

                                        // Update details with filtered result
                                        const details = currentTool.querySelector('.tool-details');
                                        if (details && event.result) {
                                            const filtered = filterImportantInfo(event.result, toolName);
                                            details.textContent = filtered || 'completed';
                                        }

                                        // Auto-refresh iframe when code-changing tools complete
                                        const lowerToolName = toolName.toLowerCase();
                                        if (['write', 'edit', 'bash'].includes(lowerToolName)) {
                                            console.log('[IFRAME] Auto-refreshing preview after', toolName);
                                            setTimeout(() => {
                                                const preview = document.getElementById('preview');
                                                if (preview && preview.src) {
                                                    const url = preview.src;
                                                    preview.src = '';
                                                    setTimeout(() => { preview.src = url; }, 50);
                                                }
                                            }, 500); // Small delay to let changes take effect
                                        }
                                    }
                                    currentTool = null;
                                    break;

                                case 'block_stop':
                                    // Block complete
                                    break;

                                case 'stop':
                                    // Don't remove status here - agent might continue with more tools
                                    // Status only removed on 'complete' or 'error'
                                    console.log('[EVENT] stop - keeping status visible');
                                    break;

                                case 'complete':
                                    console.log('[EVENT] complete - removing status and tools');
                                    if (statusEl) {
                                        if (statusEl._messageInterval) clearInterval(statusEl._messageInterval);
                                        if (statusEl._frameInterval) clearInterval(statusEl._frameInterval);
                                        if (statusEl._animationRotationInterval) clearInterval(statusEl._animationRotationInterval);
                                        statusEl.remove();
                                        statusEl = null;
                                    }
                                    if (currentTool) currentTool.remove();
                                    // Don't reload - streaming already added the message
                                    break;

                                case 'error':
                                    if (statusEl) {
                                        if (statusEl._messageInterval) clearInterval(statusEl._messageInterval);
                                        if (statusEl._frameInterval) clearInterval(statusEl._frameInterval);
                                        if (statusEl._animationRotationInterval) clearInterval(statusEl._animationRotationInterval);
                                        statusEl.remove();
                                    }
                                    if (currentTool) currentTool.remove();
                                    addMessage('error: ' + event.message, 'agent');
                                    break;
                            }
                        } catch (e) {
                            console.error('Failed to parse event:', e, jsonStr);
                        }
                    }
                }

            } catch (error) {
                if (statusEl) {
                    if (statusEl._messageInterval) clearInterval(statusEl._messageInterval);
                    if (statusEl._frameInterval) clearInterval(statusEl._frameInterval);
                    if (statusEl._animationRotationInterval) clearInterval(statusEl._animationRotationInterval);
                    statusEl.remove();
                }
                if (currentTool) currentTool.remove();

                // Show different message for user abort vs actual errors
                if (error.name === 'AbortError') {
                    addMessage('⏸ agent stopped by user (esc pressed)', 'agent');
                } else {
                    addMessage('error: ' + error.message, 'agent');
                }
            } finally {
                isProcessing = false;
                send.disabled = false;
                currentAbortController = null;
                input.focus();

                // Process next message in queue
                if (messageQueue.length > 0) {
                    const nextMessage = messageQueue.shift();
                    input.value = nextMessage;
                    setTimeout(() => sendMessage(), 500);
                }
            }
        }

        // ESC key to pause/cancel
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && isProcessing) {
                if (currentAbortController) {
                    currentAbortController.abort();
                    // Message will be added in catch block as AbortError
                    isProcessing = false;
                    send.disabled = false;
                }
            }
        });

        send.addEventListener('click', sendMessage);
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !send.disabled) sendMessage();
        });

        // Load sessions on page load
        loadSessions();

        input.focus();
    </script>
</body>
</html>
"""
