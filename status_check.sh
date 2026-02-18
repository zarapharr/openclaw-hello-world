#!/bin/bash
# Mission Control Status Check Script
# Generated on 2026-02-15 16:19:48

echo "🔍 Checking Mission Control Status..."
cd "/home/epharr/.openclaw/workspace"

# Run status check
python3 mission_control_launcher.py --status
