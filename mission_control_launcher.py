#!/usr/bin/env python3
"""
Mission Control Launcher
Main entry point for Eric's AI-driven Operations Dashboard
"""

import os
import sys
import time
import signal
import logging
import argparse
import subprocess
from pathlib import Path
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('mission_control.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class MissionControlLauncher:
    """Main launcher for Mission Control Dashboard"""
    
    def __init__(self):
        self.running = False
        self.processes = []
        
    def setup_environment(self):
        """Setup environment and dependencies"""
        print("🔧 Setting up Mission Control environment...")
        
        # Create necessary directories
        directories = [
            'dashboard_outputs',
            'dashboard_outputs/briefings',
            'dashboard_outputs/reports',
            'dashboard_outputs/charts',
            'templates',
            'logs'
        ]
        
        for directory in directories:
            Path(directory).mkdir(exist_ok=True)
            print(f"📁 Created directory: {directory}")
        
        # Setup database
        print("🗄️ Setting up database...")
        try:
            subprocess.run([sys.executable, 'setup_mission_control_db.py'], check=True)
            print("✅ Database setup completed")
        except subprocess.CalledProcessError as e:
            print(f"❌ Database setup failed: {e}")
            return False
        
        return True
    
    def start_dashboard(self, host='0.0.0.0', port=8080, debug=False):
        """Start the main dashboard"""
        print(f"🚀 Starting Mission Control Dashboard on {host}:{port}")
        
        try:
            # Start dashboard in background
            dashboard_cmd = [
                sys.executable, 'mission_control_dashboard.py',
                '--host', host,
                '--port', str(port)
            ]
            
            if debug:
                dashboard_cmd.append('--debug')
            
            dashboard_process = subprocess.Popen(dashboard_cmd)
            self.processes.append(('dashboard', dashboard_process))
            
            print(f"✅ Dashboard started on http://{host}:{port}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to start dashboard: {e}")
            return False
    
    def start_briefing_system(self, continuous=True, interval=5):
        """Start the briefing system"""
        print("📢 Starting Daily Briefing System...")
        
        try:
            briefing_cmd = [sys.executable, 'daily_briefing_system.py']
            
            if continuous:
                briefing_cmd.extend(['--continuous', '--interval', str(interval)])
            
            briefing_process = subprocess.Popen(briefing_cmd)
            self.processes.append(('briefing', briefing_process))
            
            print(f"✅ Briefing system started (continuous: {continuous})")
            return True
            
        except Exception as e:
            print(f"❌ Failed to start briefing system: {e}")
            return False
    
    def generate_demo_data(self):
        """Generate demo data for testing"""
        print("🎮 Generating demo data...")
        
        try:
            # Run performance dashboard to generate charts
            print("📊 Generating performance charts...")
            result = subprocess.run([sys.executable, 'performance_dashboard.py'], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ Performance charts generated")
            else:
                print(f"⚠️ Performance dashboard warning: {result.stderr}")
            
            # Generate a sample briefing
            print("📧 Generating sample briefing...")
            result = subprocess.run([sys.executable, 'daily_briefing_system.py', '--type', 'morning'], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ Sample briefing generated")
            else:
                print(f"⚠️ Briefing generation warning: {result.stderr}")
            
            return True
            
        except Exception as e:
            print(f"❌ Demo data generation failed: {e}")
            return False
    
    def check_status(self):
        """Check status of all components"""
        print("🔍 Checking Mission Control status...")
        
        status = {
            'dashboard': False,
            'briefing': False,
            'database': False,
            'files': False
        }
        
        # Check database
        try:
            result = subprocess.run([sys.executable, 'setup_mission_control_db.py', '--verify'], 
                                  capture_output=True, text=True)
            status['database'] = result.returncode == 0
        except:
            status['database'] = False
        
        # Check dashboard (try to connect)
        try:
            import requests
            response = requests.get('http://localhost:8080/api/status', timeout=5)
            status['dashboard'] = response.status_code == 200
        except:
            status['dashboard'] = False
        
        # Check files
        required_files = [
            'mission_control_dashboard.py',
            'daily_briefing_system.py',
            'budget_monitor.py',
            'performance_dashboard.py'
        ]
        status['files'] = all(Path(f).exists() for f in required_files)
        
        # Check briefing system (check if process is running)
        briefing_running = any(name == 'briefing' for name, proc in self.processes if proc.poll() is None)
        status['briefing'] = briefing_running
        
        return status
    
    def show_status(self):
        """Display current status"""
        status = self.check_status()
        
        print("\n📊 Mission Control Status:")
        print("=" * 40)
        
        for component, running in status.items():
            status_icon = "✅" if running else "❌"
            print(f"{status_icon} {component.title()}: {'Running' if running else 'Stopped'}")
        
        print("=" * 40)
        
        return status
    
    def stop_all(self):
        """Stop all running processes"""
        print("🛑 Stopping all Mission Control processes...")
        
        for name, process in self.processes:
            try:
                process.terminate()
                process.wait(timeout=10)
                print(f"✅ Stopped {name}")
            except subprocess.TimeoutExpired:
                process.kill()
                print(f"⚠️ Force killed {name}")
            except Exception as e:
                print(f"❌ Error stopping {name}: {e}")
        
        self.processes.clear()
        self.running = False
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        print(f"\n🛑 Received signal {signum}, shutting down...")
        self.stop_all()
        sys.exit(0)
    
    def run_interactive(self):
        """Run in interactive mode"""
        print("\n🚀 Mission Control Interactive Mode")
        print("Available commands: status, demo, stop, quit")
        
        while self.running:
            try:
                command = input("\nMission Control> ").strip().lower()
                
                if command == 'status':
                    self.show_status()
                elif command == 'demo':
                    self.generate_demo_data()
                elif command == 'stop':
                    self.stop_all()
                elif command in ['quit', 'exit', 'q']:
                    self.stop_all()
                    break
                else:
                    print("Available commands: status, demo, stop, quit")
                    
            except KeyboardInterrupt:
                print("\n🛑 Use 'quit' to exit")
            except EOFError:
                break
    
    def run(self, host='0.0.0.0', port=8080, debug=False, continuous_briefing=True, 
            briefing_interval=5, demo=False, interactive=False):
        """Main run method"""
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        self.running = True
        
        print("🚀 Starting Mission Control System...")
        print(f"🕐 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Setup environment
        if not self.setup_environment():
            print("❌ Environment setup failed")
            return False
        
        # Start dashboard
        if not self.start_dashboard(host, port, debug):
            print("❌ Failed to start dashboard")
            return False
        
        # Start briefing system
        if not self.start_briefing_system(continuous_briefing, briefing_interval):
            print("❌ Failed to start briefing system")
            return False
        
        # Generate demo data if requested
        if demo:
            self.generate_demo_data()
        
        # Show initial status
        self.show_status()
        
        print(f"\n🌐 Dashboard URL: http://{host}:{port}")
        print("📊 Mission Control is running...")
        
        if interactive:
            self.run_interactive()
        else:
            try:
                # Wait for processes
                while self.running:
                    time.sleep(1)
                    # Check if any processes died
                    for name, process in self.processes:
                        if process.poll() is not None:
                            print(f"⚠️ {name} process died (exit code: {process.poll()})")
                            self.running = False
                            break
                            
            except KeyboardInterrupt:
                print("\n🛑 Shutting down Mission Control...")
            finally:
                self.stop_all()
        
        print("✅ Mission Control shutdown complete")
        return True

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Mission Control Launcher')
    parser.add_argument('--host', default='0.0.0.0', help='Dashboard host')
    parser.add_argument('--port', type=int, default=8080, help='Dashboard port')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    parser.add_argument('--no-continuous-briefing', action='store_true', 
                       help='Disable continuous briefing generation')
    parser.add_argument('--briefing-interval', type=int, default=5, 
                       help='Briefing check interval in minutes')
    parser.add_argument('--demo', action='store_true', help='Generate demo data')
    parser.add_argument('--interactive', action='store_true', help='Interactive mode')
    parser.add_argument('--status', action='store_true', help='Show status and exit')
    parser.add_argument('--setup-only', action='store_true', help='Setup only, don\'t start services')
    
    args = parser.parse_args()
    
    launcher = MissionControlLauncher()
    
    if args.status:
        status = launcher.check_status()
        print("Mission Control Status:")
        for component, running in status.items():
            print(f"  {component}: {'Running' if running else 'Stopped'}")
        return
    
    if args.setup_only:
        success = launcher.setup_environment()
        exit(0 if success else 1)
    
    # Run Mission Control
    success = launcher.run(
        host=args.host,
        port=args.port,
        debug=args.debug,
        continuous_briefing=not args.no_continuous_briefing,
        briefing_interval=args.briefing_interval,
        demo=args.demo,
        interactive=args.interactive
    )
    
    exit(0 if success else 1)

if __name__ == "__main__":
    main()