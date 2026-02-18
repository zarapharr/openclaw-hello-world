#!/bin/bash
# Gmail Monitoring System - Virtual Environment Wrapper
# This script ensures the monitoring system uses the correct Python environment

# Set up environment
export PYTHONPATH="/home/epharr/.openclaw/workspace:/home/epharr/.openclaw/workspace/skills/google-workspace:$PYTHONPATH"
export PATH="/home/epharr/.openclaw/workspace/venv/bin:$PATH"

# Change to workspace directory
cd /home/epharr/.openclaw/workspace

# Use virtual environment Python
VENV_PYTHON="/home/epharr/.openclaw/workspace/venv/bin/python"

# Execute command with virtual environment Python
if [ $# -eq 0 ]; then
    echo "Usage: $0 <python_script> [arguments]"
    echo "Example: $0 gmail_monitor.py"
    echo "Example: $0 gmail_manager.py start"
    exit 1
fi

exec $VENV_PYTHON "$@"