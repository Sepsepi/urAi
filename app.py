#!/usr/bin/env python3
"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                          Claude Agent Web UI                              ║
║                   Interactive chat interface for Claude Code              ║
╚═══════════════════════════════════════════════════════════════════════════╝

Entry point for the Flask application
"""

# Import the Flask app from the web_ui package
from web_ui import app

if __name__ == '__main__':
    import os

    # Banner
    print("=" * 70)
    print("Claude Agent Web UI")
    print("=" * 70)
    print()

    # Determine port and host
    port = int(os.environ.get('PORT', 5000))

    # Check if running in container
    if os.path.exists('/.dockerenv'):
        print(f"Container: Running on port {port}")
        print(f"Host access: http://localhost:5002")
    else:
        print(f"Running on: http://localhost:{port}")

    print()
    print("Requires Claude Code authentication (claude setup-token)")
    print()
    print("=" * 70)
    print()

    app.run(host='0.0.0.0', port=port, debug=False)
