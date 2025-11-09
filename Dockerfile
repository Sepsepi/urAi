FROM node:20-slim

# Install Python, git, bash, and process management tools
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    git \
    bash \
    sudo \
    procps \
    lsof \
    net-tools \
    && rm -rf /var/lib/apt/lists/*

# Install Claude Code CLI globally
RUN npm install -g @anthropic-ai/claude-code

# Install Python dependencies
RUN pip3 install claude-agent-sdk flask --break-system-packages

# Create non-root user
RUN useradd -m -s /bin/bash claude && \
    echo "claude ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers

# Create directories with proper permissions
RUN mkdir -p /app /workspace /home/claude/.claude/debug && \
    chown -R claude:claude /app /workspace /home/claude/.claude

# Set working directory
WORKDIR /app

# Copy the web UI application
COPY app.py /app/
COPY web_ui/ /app/web_ui/
RUN chown -R claude:claude /app/

# Switch to non-root user
USER claude

# Expose common dev server ports
EXPOSE 5000 3000 8000 8080 4200 5173

# Create startup script to ensure directories exist
RUN echo '#!/bin/bash\n\
# Ensure Claude directories exist\n\
mkdir -p ~/.claude/debug ~/.claude/todos ~/.claude/projects ~/.claude/chat-sessions\n\
\n\
# Start Flask\n\
exec python3 app.py\n\
' > /app/start.sh && chmod +x /app/start.sh

# Run startup script
CMD ["/app/start.sh"]
