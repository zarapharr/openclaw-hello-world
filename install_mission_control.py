#!/usr/bin/env python3
"""
Mission Control Installation and Setup Script
Complete setup for Eric's AI-driven Operations Dashboard
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
from datetime import datetime

def print_header(text):
    """Print formatted header"""
    print(f"\n{'='*60}")
    print(f"🚀 {text}")
    print(f"{'='*60}")

def run_command(cmd, description=None):
    """Run shell command with error handling"""
    if description:
        print(f"📋 {description}")
    
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Success: {cmd}")
            return True
        else:
            print(f"❌ Failed: {cmd}")
            if result.stderr:
                print(f"   Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Exception running {cmd}: {e}")
        return False

def check_python_version():
    """Check Python version compatibility"""
    print("🔍 Checking Python version...")
    
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} is too old (need 3.8+)")
        return False

def create_directory_structure():
    """Create necessary directories"""
    print("📁 Creating directory structure...")
    
    directories = [
        'dashboard_outputs',
        'dashboard_outputs/briefings',
        'dashboard_outputs/reports',
        'dashboard_outputs/charts',
        'templates',
        'logs',
        'data',
        'backups'
    ]
    
    created = 0
    for directory in directories:
        try:
            Path(directory).mkdir(exist_ok=True)
            created += 1
            print(f"   ✅ {directory}")
        except Exception as e:
            print(f"   ❌ {directory}: {e}")
    
    print(f"📊 Created {created}/{len(directories)} directories")
    return created == len(directories)

def setup_database():
    """Setup the database"""
    print("🗄️ Setting up database...")
    
    if not Path('setup_mission_control_db.py').exists():
        print("❌ Database setup script not found")
        return False
    
    return run_command(f"{sys.executable} setup_mission_control_db.py", "Running database setup")

def verify_database():
    """Verify database setup"""
    print("🔍 Verifying database...")
    
    return run_command(f"{sys.executable} setup_mission_control_db.py --verify", "Verifying database integrity")

def test_components():
    """Test all components"""
    print("🧪 Testing system components...")
    
    if not Path('test_mission_control.py').exists():
        print("❌ Test script not found")
        return False
    
    return run_command(f"{sys.executable} test_mission_control.py", "Running component tests")

def generate_demo_data():
    """Generate demo data and reports"""
    print("🎮 Generating demo data...")
    
    # Generate performance dashboard
    success1 = run_command(f"{sys.executable} performance_dashboard.py", "Generating performance dashboard")
    
    # Generate sample briefing
    success2 = run_command(f"{sys.executable} daily_briefing_system.py --type morning", "Generating sample briefing")
    
    return success1 and success2

def create_startup_scripts():
    """Create startup scripts for different scenarios"""
    print("📝 Creating startup scripts...")
    
    scripts = {
        'start_mission_control.sh': f'''#!/bin/bash
# Mission Control Startup Script
# Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

echo "🚀 Starting Mission Control Dashboard..."
cd "{os.getcwd()}"

# Start with demo data
echo "🎮 Starting with demo data..."
python3 mission_control_launcher.py --demo

# Or start in production mode (uncomment below)
# python3 mission_control_launcher.py
''',
        
        'start_production.sh': f'''#!/bin/bash
# Mission Control Production Startup Script
# Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

echo "🚀 Starting Mission Control in Production Mode..."
cd "{os.getcwd()}"

# Start in production mode
python3 mission_control_launcher.py --host 0.0.0.0 --port 8080
''',
        
        'start_development.sh': f'''#!/bin/bash
# Mission Control Development Startup Script
# Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

echo "🚀 Starting Mission Control in Development Mode..."
cd "{os.getcwd()}"

# Start in development mode with debug and interactive
python3 mission_control_launcher.py --debug --demo --interactive
''',
        
        'stop_mission_control.sh': f'''#!/bin/bash
# Mission Control Stop Script
# Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

echo "🛑 Stopping Mission Control..."
pkill -f "mission_control"
pkill -f "flask"
echo "✅ Mission Control stopped"
''',
        
        'status_check.sh': f'''#!/bin/bash
# Mission Control Status Check Script
# Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

echo "🔍 Checking Mission Control Status..."
cd "{os.getcwd()}"

# Run status check
python3 mission_control_launcher.py --status
'''
    }
    
    created = 0
    for filename, content in scripts.items():
        try:
            with open(filename, 'w') as f:
                f.write(content)
            
            # Make executable
            os.chmod(filename, 0o755)
            created += 1
            print(f"   ✅ {filename}")
        except Exception as e:
            print(f"   ❌ {filename}: {e}")
    
    print(f"📊 Created {created}/{len(scripts)} startup scripts")
    return created == len(scripts)

def create_documentation():
    """Create installation documentation"""
    print("📚 Creating documentation...")
    
    quick_start = f"""# 🚀 Mission Control Quick Start

Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Quick Start

### 1. Start Mission Control
```bash
./start_mission_control.sh
```

### 2. Access Dashboard
Open: http://localhost:8080

### 3. Monitor Operations
- View real-time agent status
- Monitor budget utilization
- Track project progress
- Check security status

### 4. Daily Briefings
Automated briefings at:
- 6:30 AM (Morning)
- 12:00 PM (Midday)
- 5:00 PM (Evening)

## Available Scripts
- `./start_mission_control.sh` - Start with demo data
- `./start_production.sh` - Start in production mode
- `./start_development.sh` - Start in development mode
- `./stop_mission_control.sh` - Stop all services
- `./status_check.sh` - Check system status

## Files Generated
- Dashboard outputs in `dashboard_outputs/`
- Logs in `logs/`
- Database: `model_optimization.db`

## Next Steps
1. Configure environment variables
2. Set up email notifications
3. Customize briefing content
4. Add custom metrics
5. Set up monitoring alerts

For detailed documentation, see MISSION_CONTROL_README.md
"""
    
    try:
        with open('QUICK_START.md', 'w') as f:
            f.write(quick_start)
        print("   ✅ QUICK_START.md created")
        return True
    except Exception as e:
        print(f"   ❌ Documentation creation failed: {e}")
        return False

def show_final_summary():
    """Show final installation summary"""
    print_header("Installation Complete!")
    
    print("""
🎉 Mission Control Dashboard has been successfully installed!

📊 What's been set up:
   ✅ Database with sample data
   ✅ All system components tested
   ✅ Demo data generated
   ✅ Startup scripts created
   ✅ Documentation generated

🚀 Next Steps:
   1. Run: ./start_mission_control.sh
   2. Open: http://localhost:8080
   3. Monitor your AI operations!

📁 Important Files:
   • mission_control_dashboard.py - Main dashboard
   • daily_briefing_system.py - Automated briefings
   • dashboard_outputs/ - Generated reports
   • QUICK_START.md - Quick start guide
   • MISSION_CONTROL_README.md - Full documentation

🔧 Configuration:
   • Edit environment variables as needed
   • Customize briefing content
   • Add custom metrics
   • Set up notifications

📞 Support:
   • Check logs in logs/ directory
   • Run: ./status_check.sh
   • Review troubleshooting in README

The Mission Control Dashboard is now ready for Eric's AI-driven operations!
""")

def main():
    """Main installation function"""
    print_header("Mission Control Installation")
    
    print("Installing comprehensive monitoring dashboard for Eric's AI operations...")
    
    # Installation steps
    steps = [
        ("Python Version Check", check_python_version),
        ("Directory Structure", create_directory_structure),
        ("Database Setup", setup_database),
        ("Database Verification", verify_database),
        ("Component Testing", test_components),
        ("Demo Data Generation", generate_demo_data),
        ("Startup Scripts", create_startup_scripts),
        ("Documentation", create_documentation),
    ]
    
    results = []
    
    for step_name, step_func in steps:
        try:
            print(f"\n📋 Starting: {step_name}")
            success = step_func()
            results.append((step_name, success))
            
            if not success:
                print(f"❌ {step_name} failed - installation may be incomplete")
                
        except Exception as e:
            print(f"❌ {step_name} crashed: {e}")
            results.append((step_name, False))
    
    # Final summary
    print_header("Installation Summary")
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    print(f"📊 Installation Results: {passed}/{total} steps completed successfully\n")
    
    for step_name, success in results:
        status = "✅" if success else "❌"
        print(f"{status} {step_name}")
    
    if passed == total:
        show_final_summary()
        return 0
    else:
        print(f"\n⚠️  Installation completed with {total - passed} issues.")
        print("Some features may not work correctly.")
        print("Check the error messages above and run installation again if needed.")
        return 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n🛑 Installation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n💥 Installation failed with error: {e}")
        sys.exit(1)