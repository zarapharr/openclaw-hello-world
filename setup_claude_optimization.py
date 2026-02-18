#!/usr/bin/env python3
"""
Claude Model Optimization System - Setup and Configuration
Complete setup script for the model optimization infrastructure
"""

import os
import sys
import subprocess
import json
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta

def install_dependencies():
    """Install required Python dependencies"""
    print("📦 Installing Python dependencies...")
    
    dependencies = [
        "matplotlib>=3.5.0",
        "sqlite3",  # Usually built-in
        "requests>=2.25.0",
        "python-telegram-bot>=13.0"  # For Telegram integration
    ]
    
    for dep in dependencies:
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", dep], check=True)
            print(f"✅ Installed {dep}")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install {dep}: {e}")
            return False
    
    return True

def create_directory_structure():
    """Create necessary directory structure"""
    print("📁 Creating directory structure...")
    
    directories = [
        "dashboard_outputs",
        "local_model_setup",
        "logs",
        "backups",
        "reports"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created {directory}")

def initialize_database():
    """Initialize the SQLite database with all required tables"""
    print("🗄️ Initializing database...")
    
    db_path = "model_optimization.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Usage statistics table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usage_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            model_name TEXT NOT NULL,
            task_id TEXT NOT NULL,
            input_tokens INTEGER NOT NULL,
            output_tokens INTEGER NOT NULL,
            cost REAL NOT NULL,
            success BOOLEAN NOT NULL,
            response_time REAL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            complexity TEXT,
            week_start DATE
        )
    ''')
    
    # Budget alerts table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS budget_alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            alert_type TEXT NOT NULL,
            threshold_percentage REAL NOT NULL,
            actual_percentage REAL NOT NULL,
            message TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            acknowledged BOOLEAN DEFAULT FALSE,
            week_start DATE
        )
    ''')
    
    # Performance metrics table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS performance_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            model_name TEXT NOT NULL,
            week_start DATE NOT NULL,
            tasks_completed INTEGER DEFAULT 0,
            total_input_tokens INTEGER DEFAULT 0,
            total_output_tokens INTEGER DEFAULT 0,
            total_cost REAL DEFAULT 0,
            success_rate REAL DEFAULT 0,
            avg_response_time REAL DEFAULT 0,
            UNIQUE(model_name, week_start)
        )
    ''')
    
    # Complexity analysis table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS complexity_analysis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id TEXT NOT NULL,
            content_hash TEXT NOT NULL,
            detected_complexity TEXT NOT NULL,
            confidence_score REAL NOT NULL,
            keyword_score REAL,
            code_pattern_score REAL,
            length_score REAL,
            context_score REAL,
            technical_score REAL,
            feedback_correct BOOLEAN,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Complexity feedback table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS complexity_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id TEXT NOT NULL,
            detected_complexity TEXT NOT NULL,
            actual_complexity TEXT NOT NULL,
            feedback_notes TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Model configurations table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS model_configs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            model_name TEXT NOT NULL UNIQUE,
            tier TEXT NOT NULL,
            input_cost_per_1k REAL NOT NULL,
            output_cost_per_1k REAL NOT NULL,
            weekly_allocation REAL NOT NULL,
            max_weekly_cost REAL NOT NULL,
            context_window INTEGER NOT NULL,
            success_rate REAL NOT NULL,
            avg_response_time REAL NOT NULL
        )
    ''')
    
    # Insert default model configurations
    default_models = [
        ('claude-haiku', 'fast', 1.0, 5.0, 0.70, 14.0, 200000, 0.85, 2.0),
        ('claude-sonnet', 'balanced', 3.0, 15.0, 0.25, 5.0, 200000, 0.90, 4.0),
        ('claude-opus', 'premium', 5.0, 25.0, 0.05, 1.0, 200000, 0.95, 8.0)
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO model_configs 
        (model_name, tier, input_cost_per_1k, output_cost_per_1k, weekly_allocation, 
         max_weekly_cost, context_window, success_rate, avg_response_time)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', default_models)
    
    conn.commit()
    conn.close()
    print("✅ Database initialized with default model configurations")

def create_configuration_file():
    """Create configuration file with system settings"""
    print("⚙️ Creating configuration file...")
    
    config = {
        "system": {
            "name": "Claude Model Optimization System",
            "version": "1.0.0",
            "weekly_budget": 20.0,
            "currency": "USD",
            "timezone": "UTC"
        },
        "models": {
            "routing_strategy": "complexity_based",
            "fallback_model": "claude-haiku",
            "budget_priority": True,
            "performance_tracking": True
        },
        "budget": {
            "alert_thresholds": [50, 75, 90],
            "notification_channels": ["console", "log", "telegram"],
            "weekly_reset_day": "monday",
            "emergency_threshold": 95
        },
        "performance": {
            "enable_dashboard": True,
            "dashboard_update_interval": 3600,
            "metrics_retention_days": 90,
            "health_check_interval": 300
        },
        "local_hosting": {
            "enabled": True,
            "research_models": ["codellama-7b", "codellama-13b", "mistral-7b-code"],
            "setup_methods": ["ollama", "llamacpp"],
            "hardware_configs": ["budget", "mid_range", "high_end"]
        },
        "logging": {
            "level": "INFO",
            "file": "model_optimization.log",
            "max_size_mb": 100,
            "backup_count": 5
        }
    }
    
    with open("model_optimization_config.json", 'w') as f:
        json.dump(config, f, indent=2)
    
    print("✅ Configuration file created: model_optimization_config.json")

def create_systemd_service():
    """Create systemd service file for automatic startup"""
    print("🔧 Creating systemd service...")
    
    service_content = """[Unit]
Description=Claude Model Optimization System
After=network.target

[Service]
Type=simple
User=claude-opt
WorkingDirectory=/opt/claude-optimization
ExecStart=/usr/bin/python3 /opt/claude-optimization/claude_optimization_system.py
Restart=always
RestartSec=10
Environment=PYTHONPATH=/opt/claude-optimization

[Install]
WantedBy=multi-user.target
"""
    
    with open("claude-optimization.service", 'w') as f:
        f.write(service_content)
    
    print("✅ Systemd service file created: claude-optimization.service")
    print("To install: sudo cp claude-optimization.service /etc/systemd/system/")
    print("Then: sudo systemctl enable claude-optimization && sudo systemctl start claude-optimization")

def create_cron_jobs():
    """Create cron job configurations for automated tasks"""
    print("⏰ Creating cron job configurations...")
    
    cron_jobs = """# Claude Model Optimization System Cron Jobs
# Weekly report generation (Mondays at 9 AM)
0 9 * * 1 /usr/bin/python3 /opt/claude-optimization/claude_optimization_system.py --generate-report

# Daily health check (8 AM daily)
0 8 * * * /usr/bin/python3 /opt/claude-optimization/claude_optimization_system.py --health-check

# Budget monitoring (every 4 hours during business hours)
0 8,12,16,20 * * * /usr/bin/python3 /opt/claude-optimization/claude_optimization_system.py --budget-check

# Performance dashboard update (every 6 hours)
0 */6 * * * /usr/bin/python3 /opt/claude-optimization/claude_optimization_system.py --update-dashboard

# Database backup (daily at 2 AM)
0 2 * * * /usr/bin/sqlite3 /opt/claude-optimization/model_optimization.db ".backup '/opt/claude-optimization/backups/model_optimization_$(date +\%Y\%m\%d).db'"
"""
    
    with open("cron_jobs.txt", 'w') as f:
        f.write(cron_jobs)
    
    print("✅ Cron jobs configuration created: cron_jobs.txt")
    print("To install: crontab -e (and paste the contents)")

def create_startup_script():
    """Create startup script for easy system initialization"""
    print("🚀 Creating startup script...")
    
    startup_script = """#!/bin/bash
# Claude Model Optimization System Startup Script

set -e

echo "🚀 Starting Claude Model Optimization System..."

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed"
    exit 1
fi

# Check if configuration exists
if [ ! -f "model_optimization_config.json" ]; then
    echo "⚠️  Configuration file not found, creating default..."
    python3 setup_claude_optimization.py --create-config
fi

# Check if database exists
if [ ! -f "model_optimization.db" ]; then
    echo "⚠️  Database not found, initializing..."
    python3 setup_claude_optimization.py --init-db
fi

# Run system demonstration
echo "📊 Running system demonstration..."
python3 claude_optimization_system.py

echo "✅ System startup complete!"
echo ""
echo "📋 Available commands:"
echo "  python3 claude_optimization_system.py --help     # Show all options"
echo "  python3 claude_optimization_system.py --status   # Show system status"
echo "  python3 claude_optimization_system.py --report   # Generate weekly report"
echo "  python3 claude_optimization_system.py --dashboard # Generate dashboard"
echo ""
echo "📁 Generated files:"
echo "  - model_optimization.db          # Main database"
echo "  - model_optimization_config.json # Configuration"
echo "  - model_optimization.log         # System logs"
echo "  - weekly_model_optimization_report.md # Latest report"
echo "  - dashboard_outputs/             # Performance charts"
echo ""
echo "🌐 Local model research: local_model_hosting_report.md"
"""
    
    with open("start_system.sh", 'w') as f:
        f.write(startup_script)
    
    # Make executable
    os.chmod("start_system.sh", 0o755)
    
    print("✅ Startup script created: start_system.sh")

def create_readme():
    """Create comprehensive README file"""
    print("📖 Creating README file...")
    
    readme_content = """# Claude Model Optimization System for BodyPulse

A comprehensive system for optimizing Claude model usage, managing costs, and improving performance for the BodyPulse development project.

## 🎯 Features

- **Intelligent Model Routing**: Automatically routes tasks to the most cost-effective model based on complexity
- **Budget Monitoring**: Real-time budget tracking with alerts at 50%, 75%, and 90% usage
- **Task Complexity Detection**: AI-powered analysis to determine task complexity for optimal model selection
- **Performance Dashboard**: Comprehensive analytics and visualization of model performance
- **Local Hosting Research**: Analysis of local model hosting options to eliminate API costs
- **Automated Reporting**: Weekly reports with insights and recommendations

## 📊 Budget Optimization

- **Target Budget**: $20/week
- **Model Distribution**: 70% Haiku, 25% Sonnet, 5% Opus
- **Cost Tracking**: Real-time monitoring with automated alerts
- **Performance Metrics**: Success rates, response times, cost per task

## 🚀 Quick Start

### 1. Setup
```bash
# Run the setup script
python3 setup_claude_optimization.py

# Or manually install dependencies
pip install matplotlib requests python-telegram-bot

# Initialize the system
./start_system.sh
```

### 2. Process a Task
```python
from claude_optimization_system import ClaudeModelOptimizationSystem

system = ClaudeModelOptimizationSystem(weekly_budget=20.0)

# Process a task
result = system.process_task(
    content="Generate a Python function to calculate fibonacci numbers",
    estimated_input_tokens=50,
    estimated_output_tokens=100
)

print(f"Selected model: {result['selected_model']}")
print(f"Estimated cost: ${result['estimated_cost']:.4f}")
```

### 3. Monitor Performance
```bash
# Generate weekly report
python3 claude_optimization_system.py --generate-report

# Check system status
python3 claude_optimization_system.py --status

# Generate performance dashboard
python3 claude_optimization_system.py --dashboard
```

## 📋 System Components

### Core Modules

1. **Model Router** (`claude_model_optimizer.py`)
   - Intelligent task routing based on complexity and budget
   - Supports Haiku (70%), Sonnet (25%), Opus (5%) distribution
   - Real-time budget constraint enforcement

2. **Budget Monitor** (`budget_monitor.py`)
   - Weekly budget tracking ($20 limit)
   - Automated alerts at 50%, 75%, 90% usage
   - Cost forecasting and efficiency analysis

3. **Complexity Detector** (`task_complexity_detector.py`)
   - AI-powered task complexity analysis
   - Keyword, pattern, and context-based scoring
   - Continuous learning from feedback

4. **Performance Dashboard** (`performance_dashboard.py`)
   - Real-time performance metrics
   - Cost analysis and efficiency charts
   - Success rate and response time tracking

5. **Local Model Research** (`local_model_research.py`)
   - ROI analysis for local hosting options
   - Hardware recommendations and setup guides
   - Break-even analysis and cost projections

### Configuration

Edit `model_optimization_config.json` to customize:
- Weekly budget limits
- Alert thresholds
- Model configurations
- Performance settings

## 💰 Cost Analysis

### Current API Costs (Estimated)
- Haiku: $1 input / $5 output per 1K tokens
- Sonnet: $3 input / $15 output per 1K tokens  
- Opus: $5 input / $25 output per 1K tokens

### Target Cost per Task
- Simple tasks: $0.007 (Haiku)
- Moderate tasks: $0.021 (Sonnet)
- Complex tasks: $0.035 (Opus)

### Local Hosting ROI
- Break-even: 1,200-6,200 tasks depending on model
- Monthly savings: $15-200+ after payback
- Payback period: 12-36 months

## 📈 Performance Metrics

### Key Performance Indicators
- **Budget Utilization**: Target <80% weekly usage
- **Success Rate**: Target >85% for all models
- **Response Time**: Target <5s average
- **Cost Efficiency**: Target <$0.05 per task

### Monitoring
- Real-time dashboard with charts
- Weekly performance reports
- Automated health checks
- Budget utilization tracking

## 🔧 Setup Options

### Automated Setup
```bash
python3 setup_claude_optimization.py --full-setup
```

### Manual Setup
1. Install dependencies: `pip install -r requirements.txt`
2. Initialize database: `python3 setup_claude_optimization.py --init-db`
3. Create config: `python3 setup_claude_optimization.py --create-config`
4. Start system: `./start_system.sh`

## 🏠 Local Model Hosting

### Quick Start
```bash
# Generate local hosting analysis
python3 local_model_research.py

# Create setup scripts
python3 setup_claude_optimization.py --local-setup
```

### Recommended Setup
- **Hardware**: RTX 4070 12GB, 32GB RAM, 1TB SSD
- **Model**: CodeLlama 7B or Mistral 7B Code
- **Software**: Ollama for easy deployment
- **Cost**: ~$1,800 hardware + $22/month electricity

## 📊 Dashboards and Reports

### Generated Files
- `weekly_model_optimization_report.md` - Comprehensive weekly analysis
- `dashboard_outputs/cost_analysis.png` - Cost breakdown charts
- `dashboard_outputs/performance_analysis.png` - Performance metrics
- `dashboard_outputs/efficiency_analysis.png` - Efficiency comparisons
- `local_model_hosting_report.md` - Local hosting ROI analysis

### Automated Reports
- Weekly performance summaries
- Budget utilization reports
- Cost efficiency analysis
- Local hosting recommendations

## 🚨 Alerts and Monitoring

### Budget Alerts
- 50% threshold: Warning notification
- 75% threshold: High priority alert
- 90% threshold: Critical alert with cost reduction recommendations

### Health Monitoring
- Database connectivity checks
- Performance degradation detection
- Model availability monitoring
- System resource usage

## 🔧 Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Check file permissions
   - Verify SQLite installation
   - Check disk space

2. **High Budget Usage**
   - Review task complexity detection
   - Check for unusual task volumes
   - Verify model routing logic

3. **Low Success Rates**
   - Analyze error patterns
   - Check model API status
   - Review task complexity assignments

### Support
- Check logs: `model_optimization.log`
- Run health check: `python3 claude_optimization_system.py --health-check`
- Export system data for analysis

## 📚 Additional Resources

### Files Generated
- `model_optimization.db` - Main SQLite database
- `model_optimization_config.json` - System configuration
- `claude-optimization.service` - Systemd service file
- `cron_jobs.txt` - Automated task schedules
- `local_model_setup/` - Local hosting setup scripts

### External Resources
- [Claude API Documentation](https://docs.anthropic.com/)
- [Ollama Documentation](https://ollama.ai/)
- [CodeLlama Models](https://github.com/facebookresearch/codellama)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is part of the BodyPulse development infrastructure.

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the log files
3. Run system health checks
4. Contact the development team

---
*System version: 1.0.0*
*Last updated: {subprocess.check_output(['date'], text=True).strip()}*
"""
    
    with open("README.md", 'w') as f:
        f.write(readme_content)
    
    print("✅ README.md created with comprehensive documentation")

def main():
    """Main setup function"""
    print("🚀 Claude Model Optimization System Setup")
    print("=" * 50)
    
    parser = argparse.ArgumentParser(description="Setup Claude Model Optimization System")
    parser.add_argument("--full-setup", action="store_true", help="Run complete setup")
    parser.add_argument("--install-deps", action="store_true", help="Install dependencies only")
    parser.add_argument("--init-db", action="store_true", help="Initialize database only")
    parser.add_argument("--create-config", action="store_true", help="Create configuration only")
    parser.add_argument("--create-service", action="store_true", help="Create systemd service")
    parser.add_argument("--create-cron", action="store_true", help="Create cron jobs")
    parser.add_argument("--create-readme", action="store_true", help="Create README")
    parser.add_argument("--local-setup", action="store_true", help="Setup local model hosting")
    
    args = parser.parse_args()
    
    # If no specific arguments, run full setup
    if not any(vars(args).values()):
        args.full_setup = True
    
    try:
        if args.full_setup or args.install_deps:
            if not install_dependencies():
                print("❌ Dependency installation failed")
                return 1
        
        if args.full_setup:
            create_directory_structure()
            initialize_database()
            create_configuration_file()
            create_startup_script()
            create_readme()
            create_systemd_service()
            create_cron_jobs()
            print("\n✅ Full setup complete!")
            print("\n🎯 Next steps:")
            print("1. Review configuration in model_optimization_config.json")
            print("2. Run: ./start_system.sh to initialize the system")
            print("3. Check README.md for usage instructions")
            print("4. Monitor logs in model_optimization.log")
        else:
            if args.init_db:
                initialize_database()
            if args.create_config:
                create_configuration_file()
            if args.create_service:
                create_systemd_service()
            if args.create_cron:
                create_cron_jobs()
            if args.create_readme:
                create_readme()
            if args.local_setup:
                # Import and run local setup
                try:
                    from local_model_research import LocalModelResearch
                    research = LocalModelResearch()
                    setup_dir = research.create_setup_scripts()
                    print(f"✅ Local model setup scripts created in: {setup_dir}")
                except ImportError:
                    print("❌ Local model research module not found")
        
        print(f"\n🎉 Setup completed successfully!")
        return 0
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())