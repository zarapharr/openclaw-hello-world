#!/bin/bash

# Professional Mission Control Startup Script

cd "$(dirname "$0")"

# Activate virtual environment
source mission_control_env/bin/activate

# Check if backend is already running
if pgrep -f "mission_control_backend.py" > /dev/null; then
    echo "Backend server is already running"
else
    echo "Starting Mission Control Backend..."
    mkdir -p logs
    nohup python3 mission_control_backend.py > logs/backend.log 2>&1 &
    echo "Backend server started (PID: $!)"
fi

# Wait a moment for backend to start
sleep 3

# Open the dashboard in default browser
if command -v xdg-open &> /dev/null; then
    xdg-open professional_mission_control.html
elif command -v open &> /dev/null; then
    open professional_mission_control.html
else
    echo "Please open professional_mission_control.html in your browser"
fi

echo "Mission Control is starting up..."
echo "Dashboard URL: file://$(pwd)/professional_mission_control.html"
echo "Backend API: http://localhost:8765"
echo ""
echo "Press Ctrl+C to stop the backend server"

# Keep script running to maintain backend process
trap 'echo "Stopping Mission Control..."; pkill -f "mission_control_backend.py"; exit 0' INT TERM
wait