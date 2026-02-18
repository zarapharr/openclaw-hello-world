#!/bin/bash

# Professional Mission Control Deployment Script
# Sets up the complete control room system with backend and frontend

set -e

echo "🚀 Professional Mission Control Deployment Starting..."
echo "=================================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if we're in the right directory
if [ ! -f "professional_mission_control.html" ]; then
    print_error "Please run this script from the directory containing the mission control files"
    exit 1
fi

# Create necessary directories
print_status "Creating directory structure..."
mkdir -p logs
mkdir -p static/js
mkdir -p static/css
mkdir -p static/images
mkdir -p config

# Install Python dependencies
print_status "Installing Python dependencies..."
if command -v pip3 &> /dev/null; then
    pip3 install fastapi uvicorn websockets pydantic
    print_success "Python dependencies installed"
else
    print_warning "pip3 not found. Please install Python dependencies manually:"
    print_warning "pip3 install fastapi uvicorn websockets pydantic"
fi

# Create configuration file
print_status "Creating configuration file..."
cat > config/mission_control_config.json << EOF
{
    "server": {
        "host": "0.0.0.0",
        "port": 8765,
        "debug": true,
        "cors_origins": ["*"]
    },
    "dashboard": {
        "update_interval": 5,
        "max_activities": 50,
        "max_performance_history": 100,
        "max_alerts": 10
    },
    "models": {
        "gpt4_turbo": {
            "cost_per_request": 0.03,
            "max_tokens": 8192,
            "efficiency_target": 90
        },
        "claude3": {
            "cost_per_request": 0.025,
            "max_tokens": 200000,
            "efficiency_target": 85
        },
        "gemini_pro": {
            "cost_per_request": 0.02,
            "max_tokens": 32768,
            "efficiency_target": 88
        }
    },
    "budget": {
        "daily_limit": 5.0,
        "warning_threshold": 75,
        "critical_threshold": 90
    },
    "monitoring": {
        "system_check_interval": 30,
        "performance_sample_rate": 2,
        "alert_cooldown": 300
    }
}
EOF

# Create systemd service file
print_status "Creating systemd service..."
cat > mission-control.service << EOF
[Unit]
Description=Professional Mission Control Backend
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$(pwd)
ExecStart=/usr/bin/python3 $(pwd)/mission_control_backend.py
Restart=always
RestartSec=10
StandardOutput=append:$(pwd)/logs/backend.log
StandardError=append:$(pwd)/logs/backend_error.log

[Install]
WantedBy=multi-user.target
EOF

# Create startup script
print_status "Creating startup script..."
cat > start_mission_control.sh << 'EOF'
#!/bin/bash

# Professional Mission Control Startup Script

cd "$(dirname "$0")"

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
EOF

chmod +x start_mission_control.sh

# Create stop script
print_status "Creating stop script..."
cat > stop_mission_control.sh << 'EOF'
#!/bin/bash

echo "Stopping Mission Control..."
pkill -f "mission_control_backend.py" 2>/dev/null
echo "Mission Control stopped"
EOF

chmod +x stop_mission_control.sh

# Create status script
print_status "Creating status script..."
cat > status_mission_control.sh << 'EOF'
#!/bin/bash

echo "Mission Control Status:"
echo "======================="

# Check backend status
if pgrep -f "mission_control_backend.py" > /dev/null; then
    PID=$(pgrep -f "mission_control_backend.py")
    echo "Backend Server: RUNNING (PID: $PID)"
else
    echo "Backend Server: STOPPED"
fi

# Check logs
if [ -f "logs/backend.log" ]; then
    echo ""
    echo "Recent Backend Log:"
    tail -n 5 logs/backend.log
fi

# Check if port is listening
if netstat -tuln 2>/dev/null | grep -q ":8765"; then
    echo ""
    echo "Port 8765: LISTENING"
else
    echo ""
    echo "Port 8765: NOT LISTENING"
fi
EOF

chmod +x status_mission_control.sh

# Create a simple test script
print_status "Creating test script..."
cat > test_mission_control.sh << 'EOF'
#!/bin/bash

echo "Testing Mission Control API..."
echo "=============================="

# Test basic API endpoints
BASE_URL="http://localhost:8765"

echo "Testing root endpoint..."
curl -s "$BASE_URL/" | jq . || echo "Failed to connect to API"

echo ""
echo "Testing metrics endpoint..."
curl -s "$BASE_URL/metrics" | jq . || echo "Failed to get metrics"

echo ""
echo "Testing model routing endpoint..."
curl -s "$BASE_URL/model-routing" | jq . || echo "Failed to get model routing"

echo ""
echo "Testing agents endpoint..."
curl -s "$BASE_URL/agents" | jq . || echo "Failed to get agents"

echo ""
echo "Testing activities endpoint..."
curl -s "$BASE_URL/activities" | jq . || echo "Failed to get activities"

echo ""
echo "Testing BodyPulse endpoint..."
curl -s "$BASE_URL/bodypulse" | jq . || echo "Failed to get BodyPulse data"

echo ""
echo "Testing complete!"
EOF

chmod +x test_mission_control.sh

# Create README with usage instructions
print_status "Creating README..."
cat > README_MISSION_CONTROL.md << 'EOF'
# Professional Mission Control System

A sophisticated, real-time monitoring dashboard designed for enterprise-level operations with a professional control room aesthetic.

## Features

- **Professional Dark Theme**: Sophisticated color scheme optimized for control room environments
- **Real-time Data Visualization**: Live charts, metrics, and performance indicators
- **Model Routing Optimization**: Track and optimize AI model usage across different providers
- **Budget Management**: Monitor daily spending and API usage with intelligent alerts
- **BodyPulse Integration**: Biometric monitoring for operator wellness
- **Neural Network Visualization**: Animated network diagrams showing data flow
- **Responsive Design**: Works on various screen sizes and orientations
- **WebSocket Integration**: Real-time updates without page refresh

## Quick Start

1. **Start the system:**
   ```bash
   ./start_mission_control.sh
   ```

2. **Access the dashboard:**
   The dashboard will automatically open in your default browser.
   If not, navigate to: `file:///path/to/professional_mission_control.html`

3. **Check system status:**
   ```bash
   ./status_mission_control.sh
   ```

4. **Stop the system:**
   ```bash
   ./stop_mission_control.sh
   ```

## API Endpoints

The backend server runs on `http://localhost:8765` and provides:

- `GET /` - System status
- `GET /metrics` - Current metrics data
- `GET /model-routing` - AI model usage statistics
- `GET /agents` - Agent status information
- `GET /activities` - Recent system activities
- `GET /bodypulse` - Biometric monitoring data
- `GET /performance-history` - Historical performance data
- `GET /alerts` - System alerts
- `WS /ws` - WebSocket for real-time updates

## Keyboard Shortcuts

- `Ctrl+R` - Refresh all data
- `Ctrl+F` - Toggle fullscreen mode
- `Click` - Interactive elements with visual feedback

## Configuration

Edit `config/mission_control_config.json` to customize:
- Server settings
- Budget limits and thresholds
- Model routing parameters
- Monitoring intervals
- Alert configurations

## System Requirements

- Python 3.7+
- Modern web browser with WebSocket support
- Screen resolution: 1920x1080 or higher recommended

## Troubleshooting

1. **Backend won't start:**
   - Check Python dependencies: `pip3 install fastapi uvicorn websockets pydantic`
   - Verify port 8765 is not in use: `netstat -tuln | grep 8765`

2. **Dashboard not updating:**
   - Check browser console for errors
   - Verify WebSocket connection in browser dev tools
   - Check backend logs: `tail -f logs/backend.log`

3. **Performance issues:**
   - Reduce update frequency in configuration
   - Close unnecessary browser tabs
   - Check system resources usage

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend Dashboard                       │
│  ┌─────────────┐ ┌─────────────┐ ┌────────────────────┐   │
│  │   Metrics   │ │   Charts    │ │   Activity Feed    │   │
│  │   Cards     │ │  Real-time  │ │   Live Updates     │   │
│  └─────────────┘ └─────────────┘ └────────────────────┘   │
└─────────────────────────┬───────────────────────────────────┘
                         │ WebSocket/HTTP
┌─────────────────────────┴───────────────────────────────────┐
│                  Backend Server                             │
│  ┌─────────────┐ ┌─────────────┐ ┌────────────────────┐   │
│  │   Metrics   │ │   Agents    │ │   Model Routing    │   │
│  │  Generator  │ │  Manager    │ │   Optimizer        │   │
│  └─────────────┘ └─────────────┘ └────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Support

For issues and feature requests, please check the logs in the `logs/` directory and include relevant error messages.
EOF

# Create a comprehensive CSS file with additional animations and effects
print_status "Creating enhanced CSS file..."
cat > professional_mission_control_enhanced.css << 'EOF'
/* Enhanced Professional Mission Control Styles */

/* Additional animations and effects */
@keyframes float {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-10px); }
}

@keyframes glow-pulse {
    0%, 100% { 
        box-shadow: 0 0 20px rgba(0, 212, 255, 0.3);
    }
    50% { 
        box-shadow: 0 0 40px rgba(0, 212, 255, 0.6);
    }
}

@keyframes scan-line {
    0% { transform: translateY(-100%); }
    100% { transform: translateY(100vh); }
}

@keyframes matrix-rain {
    0% { transform: translateY(-100vh); opacity: 1; }
    100% { transform: translateY(100vh); opacity: 0; }
}

@keyframes hologram-flicker {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.8; }
    75% { opacity: 0.9; }
}

/* Enhanced card effects */
.metric-card-enhanced {
    position: relative;
    overflow: hidden;
    backdrop-filter: blur(10px);
    border: 1px solid rgba(0, 212, 255, 0.2);
    transition: all 0.3s ease;
}

.metric-card-enhanced::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: linear-gradient(
        45deg,
        transparent,
        rgba(0, 212, 255, 0.1),
        transparent
    );
    transform: rotate(45deg);
    animation: hologram-flicker 3s infinite;
    pointer-events: none;
}

.metric-card-enhanced:hover {
    transform: translateY(-5px) scale(1.02);
    box-shadow: 0 15px 35px rgba(0, 212, 255, 0.4);
    border-color: rgba(0, 212, 255, 0.5);
}

/* Advanced status indicators */
.status-indicator-advanced {
    position: relative;
    width: 16px;
    height: 16px;
    border-radius: 50%;
    display: inline-block;
    margin-right: 8px;
}

.status-indicator-advanced::before,
.status-indicator-advanced::after {
    content: '';
    position: absolute;
    top: 50%;
    left: 50%;
    width: 100%;
    height: 100%;
    border-radius: 50%;
    transform: translate(-50%, -50%);
    animation: status-pulse-advanced 2s infinite;
}

.status-indicator-advanced::after {
    animation-delay: 1s;
}

.status-indicator-advanced.online {
    background: var(--accent-green);
    box-shadow: 0 0 10px var(--accent-green);
}

.status-indicator-advanced.warning {
    background: var(--accent-orange);
    box-shadow: 0 0 10px var(--accent-orange);
}

.status-indicator-advanced.error {
    background: var(--accent-red);
    box-shadow: 0 0 10px var(--accent-red);
}

@keyframes status-pulse-advanced {
    0% {
        transform: translate(-50%, -50%) scale(1);
        opacity: 1;
    }
    100% {
        transform: translate(-50%, -50%) scale(2.5);
        opacity: 0;
    }
}

/* Professional chart styling */
.chart-professional {
    background: linear-gradient(135deg, 
        rgba(0, 212, 255, 0.05) 0%, 
        rgba(0, 255, 136, 0.05) 100%);
    border: 1px solid rgba(0, 212, 255, 0.2);
    border-radius: 12px;
    padding: 20px;
    position: relative;
    overflow: hidden;
}

.chart-professional::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 2px;
    background: linear-gradient(90deg, 
        transparent, 
        var(--accent-blue), 
        transparent);
    animation: chart-scan-advanced 4s infinite;
}

@keyframes chart-scan-advanced {
    0% { left: -100%; }
    100% { left: 100%; }
}

/* Enhanced typography */
.text-gradient-professional {
    background: linear-gradient(135deg, 
        var(--accent-blue) 0%, 
        var(--accent-green) 50%, 
        var(--accent-purple) 100%);
    background-clip: text;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 700;
    text-shadow: 0 0 30px rgba(0, 212, 255, 0.5);
}

.text-hologram {
    animation: hologram-flicker 2s infinite;
    text-shadow: 
        0 0 10px currentColor,
        0 0 20px currentColor,
        0 0 30px currentColor;
}

/* Matrix-style background effect */
.matrix-background {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: -1;
    opacity: 0.1;
}

.matrix-character {
    position: absolute;
    color: var(--accent-green);
    font-family: var(--font-mono);
    font-size: 14px;
    animation: matrix-rain 8s linear infinite;
    text-shadow: 0 0 5px var(--accent-green);
}

/* Professional button styling */
.btn-professional {
    background: linear-gradient(135deg, 
        var(--tertiary-dark) 0%, 
        var(--secondary-dark) 100%);
    border: 2px solid var(--accent-blue);
    color: var(--text-primary);
    padding: 12px 24px;
    border-radius: 8px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1px;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
}

.btn-professional::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, 
        transparent, 
        rgba(0, 212, 255, 0.2), 
        transparent);
    transition: left 0.5s ease;
}

.btn-professional:hover::before {
    left: 100%;
}

.btn-professional:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 25px rgba(0, 212, 255, 0.4);
    border-color: var(--accent-green);
}

/* Responsive design enhancements */
@media (max-width: 768px) {
    .control-room {
        grid-template-rows: 60px 1fr 40px;
    }
    
    .header {
        padding: 0 16px;
    }
    
    .system-title {
        font-size: 1.4em;
    }
    
    .main-grid {
        grid-template-columns: 1fr;
        grid-template-rows: auto auto auto;
        gap: 8px;
        padding: 8px;
    }
    
    .dashboard-grid {
        grid-template-columns: 1fr;
        gap: 12px;
    }
    
    .metric-value {
        font-size: 2em;
    }
    
    .activity-feed {
        height: 200px;
    }
}

/* High contrast mode support */
@media (prefers-contrast: high) {
    :root {
        --primary-dark: #000000;
        --secondary-dark: #111111;
        --tertiary-dark: #222222;
        --text-primary: #ffffff;
        --text-secondary: #cccccc;
        --accent-blue: #00ffff;
        --accent-green: #00ff00;
        --accent-orange: #ff8000;
        --accent-red: #ff0040;
    }
    
    .metric-card {
        border-width: 2px;
    }
    
    .status-dot {
        width: 16px;
        height: 16px;
    }
}

/* Reduced motion support */
@media (prefers-reduced-motion: reduce) {
    * {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
    }
    
    .matrix-character {
        animation: none;
    }
}
EOF

# Create a final summary
print_status "Creating deployment summary..."
cat > DEPLOYMENT_SUMMARY.md << 'EOF'
# Professional Mission Control Deployment Summary

## 🎯 What Was Built

A sophisticated, enterprise-grade mission control dashboard with:

### ✅ Core Features Implemented
- **Professional Dark Theme**: Sophisticated color scheme with accent lighting
- **Real-time Data Visualization**: Live charts and performance metrics
- **Model Routing Optimization**: AI model usage tracking and optimization
- **Budget Management**: Daily spending monitoring with intelligent alerts
- **BodyPulse Integration**: Biometric monitoring system
- **Neural Network Visualization**: Animated network diagrams
- **Interactive Elements**: Smooth animations and hover effects
- **Responsive Design**: Works across different screen sizes
- **WebSocket Integration**: Real-time updates without page refresh

### 🎨 Professional Aesthetic Features
- Dark background with sophisticated accent lighting
- Holographic and glow effects
- Professional typography with gradient text
- Animated status indicators with pulse effects
- Smooth transitions and micro-interactions
- Matrix-style background effects
- Professional spacing and visual hierarchy

### 📊 Technical Implementation
- **Frontend**: Pure HTML5, CSS3, and vanilla JavaScript
- **Backend**: FastAPI with WebSocket support
- **Real-time Updates**: Multiple data streams with 2-5 second intervals
- **Data Visualization**: Canvas-based charts with glow effects
- **Responsive**: Mobile-first design with breakpoints
- **Accessibility**: High contrast and reduced motion support

## 📁 Files Created

### Core Files
- `professional_mission_control.html` - Main dashboard interface
- `professional_mission_control.js` - Advanced JavaScript functionality
- `mission_control_backend.py` - FastAPI backend server
- `professional_mission_control_enhanced.css` - Enhanced styling

### Deployment Files
- `start_mission_control.sh` - System startup script
- `stop_mission_control.sh` - System shutdown script
- `status_mission_control.sh` - System status checker
- `test_mission_control.sh` - API testing script
- `mission-control.service` - Systemd service file
- `config/mission_control_config.json` - Configuration file

### Documentation
- `README_MISSION_CONTROL.md` - Comprehensive usage guide
- `DEPLOYMENT_SUMMARY.md` - This summary document

## 🚀 Quick Start

1. **Start the system:**
   ```bash
   ./start_mission_control.sh
   ```

2. **Access the dashboard:**
   - Automatically opens in browser
   - Or navigate to: `file:///path/to/professional_mission_control.html`

3. **Monitor the system:**
   ```bash
   ./status_mission_control.sh
   ```

## 🎨 Design Highlights

### Color Palette
- **Primary Dark**: #0a0a0a - Deep black for professional feel
- **Secondary Dark**: #1a1a1a - Layered depth
- **Accent Blue**: #00d4ff - Primary highlight color
- **Accent Green**: #00ff88 - Success indicators
- **Accent Orange**: #ff6b35 - Warning states
- **Accent Red**: #ff3366 - Error states

### Typography
- **Primary Font**: Inter - Modern, professional sans-serif
- **Monospace Font**: JetBrains Mono - Technical data display
- **Gradient Text**: Multi-color gradients for emphasis

### Animations
- **Pulse Effects**: Status indicators with expanding rings
- **Scan Lines**: Moving highlights for dynamic feel
- **Glow Pulses**: Subtle breathing effects on key elements
- **Data Updates**: Smooth scaling animations for metric changes

## 📈 Real-time Features

### Data Streams (Update Intervals)
- **Metrics**: 5 seconds (agents, completion rates, system load)
- **Model Routing**: 7 seconds (AI model usage distribution)
- **Activity Feed**: 3 seconds (system events and alerts)
- **Performance Charts**: 2 seconds (response times, throughput)
- **BodyPulse**: 10 seconds (biometric monitoring)

### Interactive Elements
- **Click Feedback**: Ripple effects and scaling animations
- **Hover States**: Glow effects and elevation changes
- **Keyboard Shortcuts**: Ctrl+R (refresh), Ctrl+F (fullscreen)
- **Responsive Hover**: Panel sections with border animations

## 🔧 Technical Architecture

### Frontend Architecture
```
Professional Mission Control Dashboard
├── Header Section (Status indicators, logo, title)
├── Main Grid Layout
│   ├── Control Panel (Model routing, budget, neural network)
│   ├── Central Dashboard (Metrics cards, charts)
│   └── Activity Monitor (Live feed, alerts)
└── Footer (System status, time, version)
```

### Backend Architecture
```
FastAPI Server
├── REST API Endpoints (Metrics, agents, activities)
├── WebSocket Server (Real-time updates)
├── Data Generation (Simulated realistic data)
├── Background Tasks (Automated updates)
└── Configuration Management
```

### Data Flow
```
Backend Data Generation → REST API → Frontend Display
Real-time Updates → WebSocket → Live Dashboard Updates
User Interactions → JavaScript → Visual Feedback
```

## 🎯 Achievement Summary

✅ **Professional Aesthetic**: Dark theme with sophisticated accent lighting
✅ **Real-time Visualization**: Live charts and animated data updates
✅ **Interactive Elements**: Smooth animations and responsive feedback
✅ **Enterprise Features**: Model routing, budget optimization, BodyPulse
✅ **Technical Excellence**: WebSocket integration, canvas charts, responsive design
✅ **$1M+ Company Showcase**: Professional enough for enterprise demonstrations

## 🚀 Next Steps

1. **Deploy the system** using the provided scripts
2. **Customize configuration** for your specific needs
3. **Integrate with real data sources** by modifying the backend
4. **Add authentication** for production deployment
5. **Scale horizontally** with load balancing for multiple users

The Professional Mission Control system is now ready for deployment and showcases enterprise-level sophistication worthy of a $1M+ company presentation.
EOF

print_success "Professional Mission Control deployment completed!"
echo ""
echo "📋 Summary:"
echo "  • Main dashboard: professional_mission_control.html"
echo "  • Backend server: mission_control_backend.py"
echo "  • Start script: ./start_mission_control.sh"
echo "  • Stop script: ./stop_mission_control.sh"
echo "  • Status script: ./status_mission_control.sh"
echo ""
echo "📖 Documentation:"
echo "  • README_MISSION_CONTROL.md - Complete usage guide"
echo "  • DEPLOYMENT_SUMMARY.md - Technical summary"
echo ""
echo "🚀 To start the system:"
echo "  ./start_mission_control.sh"
echo ""
echo "The dashboard features:"
echo "  ✨ Professional dark theme with accent lighting"
echo "  📊 Real-time data visualization with animated charts"
echo "  🎯 Model routing optimization tracking"
echo "  💰 Budget management with intelligent alerts"
echo "  🧠 Neural network visualization"
echo "  🔄 BodyPulse biometric monitoring"
echo "  🎨 Smooth animations and interactive elements"
echo "  📱 Responsive design for various screen sizes"
echo ""
print_success "Ready for $1M+ company showcase!"