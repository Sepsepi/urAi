# [ urAi ] - Claude Agent Web UI

A containerized web interface for Claude Agent SDK with clean architecture and rotating ASCII animations. **No API keys required** - users sign in with their Claude account!

## Features

✅ **Sign in with Claude** - Uses Claude Code CLI authentication
✅ **No API key pasting** - Authenticate once, works forever
✅ **Full agent capabilities** - File ops, bash commands, code search
✅ **Persistent auth** - Mount volume to keep credentials
✅ **Session management** - Create, switch, and delete chat sessions
✅ **Live tool indicators** - See exactly what the agent is doing
✅ **Rotating animations** - 7 different ASCII animations that rotate every 5 seconds
✅ **ESC to abort** - Press ESC anytime to stop the agent
✅ **Organized codebase** - Clean package structure with separation of concerns

## Requirements

- Docker installed
- Claude Pro or Teams subscription (required for `setup-token`)

## Quick Start

### Using Docker Compose (Recommended)

```bash
# Build and start
docker-compose up -d

# View logs
docker logs claude-agent

# Stop
docker-compose down
```

Access at **http://localhost:5002**

### Or Using Docker Directly

```bash
# Build
docker build -t claude-agent-ui .

# Run
docker run -d -p 5002:5000 -v claude-auth:/home/claude/.claude --name claude-agent claude-agent-ui
```

Access at **http://localhost:5002**

You'll see a setup page with instructions.

## First-Time Setup

### 1. Authenticate (ONE TIME)

Open a terminal in the running container:

```bash
docker exec -it claude-agent bash
```

Run the setup command:

```bash
claude setup-token
```

Follow the prompts to sign in with your Claude account.

### 2. Refresh the Page

Once authenticated, refresh `http://localhost:5002` and start chatting!

---

## How It Works

1. Container has Claude Code CLI installed
2. User runs `claude setup-token` to authenticate
3. Token stored in `/home/claude/.claude` (persisted via volume)
4. Python SDK uses Claude CLI which uses the token
5. **No API keys needed anywhere!**

---

## Usage

Ask Claude to:
- "List all Python files in this directory"
- "Create a React component for a login form"
- "Fix the bug in app.js line 42"
- "Run the tests and show me the output"
- "Search for TODO comments"

The agent has full access to:
- File system (Read, Write, Edit)
- Bash commands
- Code search
- Web search
- And all Claude Code tools!

---

## Project Structure

```
/Users/sepsepi/Arabic/
├── app.py                    # Entry point
├── web_ui/                   # Main package
│   ├── __init__.py          # Package initialization
│   ├── config.py            # Flask app and global config
│   ├── session_manager.py  # Session persistence
│   ├── templates.py         # HTML templates
│   └── routes.py            # API endpoints
├── Dockerfile               # Container definition
├── docker-compose.yml       # Docker Compose config
└── .gitignore              # Git ignore rules
```

### Code Organization

- **config.py**: Flask app initialization, authentication checks, global variables
- **session_manager.py**: Session creation, loading, saving, deletion
- **templates.py**: HTML/CSS/JS templates for setup and chat pages
- **routes.py**: All Flask routes and request handlers

---

## Current Features

### UI/UX
- **[ urAi ] Logo** - Clean terminal-style branding
- **Rotating Animations** - 7 different ASCII spinners that change every 5 seconds:
  - toggle13 (=, *, -)
  - arrow (spinning directional arrows)
  - arrow2 (emoji arrows)
  - arrow3 (progressive arrow wave)
  - bouncingBar (bouncing progress bar)
  - bouncingBall (ball animation)
  - smiley (alternating emoji faces)
- **Fun Status Messages** - Random messages like "vibing with the code", "brewing some magic"
- **Tool Indicators** - Collapsible sections showing Read, Write, Edit, Bash, etc.
- **Iframe Preview** - Auto-refreshing iframe for viewing dev servers
- **ESC to Abort** - Press ESC to stop agent mid-stream

### Session Management
- Create new sessions
- Switch between sessions
- Delete sessions
- Auto-save messages
- Persistent storage in JSON files

### Authentication
- One-time setup with `claude setup-token`
- Credential checking on startup
- Setup page with clear instructions
- Volume-mounted auth persistence

---

## Docker Commands

**Start container:**
```bash
docker start claude-agent
```

**Stop container:**
```bash
docker stop claude-agent
```

**View logs:**
```bash
docker logs -f claude-agent
```

**Rebuild container:**
```bash
docker-compose down && docker-compose up -d --build
```

**Remove everything (including auth):**
```bash
docker rm -f claude-agent
docker volume rm claude-auth
```

---

## With Git Repos

Mount a git repo to let Claude edit your code:

```bash
docker run -p 5002:5000 \
  -v claude-auth:/home/claude/.claude \
  -v /path/to/your/repo:/workspace \
  claude-agent-ui
```

Then ask Claude to work on files in `/workspace`!

---

## Deployment

### Run on a Server

```bash
# On your server
docker run -d -p 5002:5000 -v claude-auth:/home/claude/.claude claude-agent-ui

# SSH into server and authenticate
docker exec -it claude-agent bash
claude setup-token
```

Now access from anywhere: `http://your-server-ip:5002`

### Share on Local Network

Others on your network can access it at: `http://your-ip:5002`

Everyone shares the same Claude authentication.

---

## Why This is Better

### ❌ OLD WAY (with API keys):
- Users paste API keys (security risk)
- Keys in environment variables
- Easy to leak keys

### ✅ NEW WAY (with Claude auth):
- Sign in with Claude account
- No keys to manage
- Secure token storage
- Requires Claude subscription (built-in billing)

---

## Troubleshooting

**"Claude Code not found"**
- The container should have it installed automatically
- Try rebuilding: `docker-compose up -d --build`

**"Not authenticated"**
- Run `docker exec -it claude-agent bash`
- Then `claude setup-token`
- Refresh the web page

**Auth doesn't persist**
- Make sure you're using the volume: `-v claude-auth:/home/claude/.claude`

**Port already in use**
- Change the port mapping in docker-compose.yml: `5003:5000` instead of `5002:5000`

---

## How Authentication Works

```
User visits web UI
    ↓
Container checks if authenticated
    ↓
If NO: Show setup instructions
    ↓
User runs: claude setup-token
    ↓
Browser opens to claude.ai
    ↓
User signs in (requires subscription)
    ↓
Token saved to ~/.claude/
    ↓
Refresh page → Authenticated!
    ↓
Chat with Claude Agent
```

No API keys. Just sign in once. Done.

---

## Contributing

Want to improve this? Here are some ideas:

1. **File Browser** - Show files in a tree view
2. **Terminal Access** - Interactive bash in browser
3. **GitHub Integration** - Import repos with one click
4. **Multi-user** - Each user authenticates separately
5. **Dark/Light Mode** - Theme switching
6. **Export Chats** - Download conversations as markdown

---

## License

MIT
