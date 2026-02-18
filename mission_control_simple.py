#!/usr/bin/env python3
"""
Mission Control Simple Launcher
Just the dashboard without the briefing system complications
"""

import os
import sys
import subprocess
import signal
import logging
from pathlib import Path

def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('mission_control_simple.log'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def main():
    """Main entry point"""
    logger = setup_logging()
    
    print("🚀 Starting Mission Control Dashboard (Simple Mode)...")
    
    # Change to workspace directory
    os.chdir('/home/epharr/.openclaw/workspace')
    
    try:
        # Import and run the dashboard directly
        from mission_control_dashboard import MissionControlDashboard
        
        dashboard = MissionControlDashboard()
        
        print("🎯 Starting dashboard on http://127.0.0.1:8081")
        dashboard.run(host='127.0.0.1', port=8081, debug=False)
        
    except KeyboardInterrupt:
        print("\n🛑 Shutting down Mission Control...")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error starting Mission Control: {e}")
        logger.error(f"Startup error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()