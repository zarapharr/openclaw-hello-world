#!/bin/bash
# Mission Control Stop Script
# Generated on 2026-02-15 16:19:48

echo "🛑 Stopping Mission Control..."
pkill -f "mission_control"
pkill -f "flask"
echo "✅ Mission Control stopped"
