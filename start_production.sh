#!/bin/bash
# Mission Control Production Startup Script
# Generated on 2026-02-15 16:19:48

echo "🚀 Starting Mission Control in Production Mode..."
cd "/home/epharr/.openclaw/workspace"

# Start in production mode
python3 mission_control_launcher.py --host 0.0.0.0 --port 8080
