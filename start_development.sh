#!/bin/bash
# Mission Control Development Startup Script
# Generated on 2026-02-15 16:19:48

echo "🚀 Starting Mission Control in Development Mode..."
cd "/home/epharr/.openclaw/workspace"

# Start in development mode with debug and interactive
python3 mission_control_launcher.py --debug --demo --interactive
