#!/usr/bin/env python3
"""
Gmail Monitoring System Configuration and Management
Handles setup, configuration, and management of Gmail monitoring for zarapharr@gmail.com
"""

import os
import json
import logging
from pathlib import Path
from datetime import datetime

logger = logging.getLogger('GmailMonitorSetup')

class GmailMonitorSetup:
    """Setup and configuration manager for Gmail monitoring"""
    
    def __init__(self):
        self.config_dir = Path('/home/epharr/.openclaw/workspace/email_config')
        self.config_file = self.config_dir / 'gmail_monitor_config.json'
        self.service_file = self.config_dir / 'gmail_monitor.service'
        self.log_file = '/home/epharr/.openclaw/workspace/gmail_monitor_setup.log'
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler()
            ]
        )
    
    def setup_configuration(self):
        """Create default configuration file"""
        config = {
            "monitored_account": "zarapharr@gmail.com",
            "check_interval_minutes": 5,
            "alert_criteria": {
                "priority_keywords": [
                    "urgent", "emergency", "critical", "immediate", "asap",
                    "important", "priority", "deadline", "expired", "failure",
                    "error", "alert", "warning", "breach", "security"
                ],
                "sender_whitelist": [
                    "bank", "paypal", "amazon", "google", "microsoft", "apple",
                    "irs.gov", "ssa.gov", "medicare.gov", "healthcare.gov",
                    "zarapharr@gmail.com", "agentmail.to", "openclaw.com"
                ],
                "subject_patterns": [
                    "(?i)(urgent|emergency|critical|immediate)",
                    "(?i)(payment|transaction|billing|invoice)",
                    "(?i)(security|breach|suspicious|unauthorized)",
                    "(?i)(appointment|reminder|deadline|due)",
                    "(?i)(system|server|database|error|failed)"
                ],
                "body_patterns": [
                    "(?i)(please respond|reply immediately|contact urgently)",
                    "(?i)(your account.*suspended|locked.*account)",
                    "(?i)(payment.*failed|transaction.*declined)",
                    "(?i)(system.*down|service.*unavailable)",
                    "(?i)(security.*alert|unusual.*activity)"
                ],
                "urgency_indicators": [
                    "within 24 hours", "by end of day", "immediate action required",
                    "time sensitive", "expires soon", "last chance", "final notice"
                ],
                "business_domains": [
                    "agentmail.to", "openclaw.com", "mission-control.io",
                    "daily-circuit.com", "newsletter.system"
                ],
                "system_error_patterns": [
                    "(?i)(error|exception|failed|failure|critical)",
                    "(?i)(database.*down|server.*crash|system.*offline)",
                    "(?i)(backup.*failed|restore.*error|data.*corruption)",
                    "(?i)(network.*issue|connectivity.*problem|timeout)"
                ]
            },
            "alert_thresholds": {
                "critical": {
                    "max_age_minutes": 5,
                    "notification_channels": ["telegram", "log", "voice"],
                    "urgency_score_min": 10
                },
                "high": {
                    "max_age_minutes": 15,
                    "notification_channels": ["telegram", "log"],
                    "urgency_score_min": 6
                },
                "medium": {
                    "max_age_minutes": 60,
                    "notification_channels": ["telegram"],
                    "urgency_score_min": 3
                },
                "low": {
                    "max_age_minutes": 240,
                    "notification_channels": ["log"],
                    "urgency_score_min": 1
                }
            },
            "notification_settings": {
                "telegram": {
                    "enabled": True,
                    "rate_limit_minutes": 1,
                    "max_length": 1000
                },
                "voice": {
                    "enabled": True,
                    "only_critical": True,
                    "rate_limit_minutes": 5
                }
            },
            "monitoring_settings": {
                "max_emails_per_check": 20,
                "email_age_threshold_hours": 24,
                "cleanup_interval_hours": 24,
                "stats_retention_days": 30
            },
            "file_paths": {
                "alerts_log": "/home/epharr/.openclaw/workspace/gmail_alerts.json",
                "stats_file": "/home/epharr/.openclaw/workspace/gmail_monitor_stats.json",
                "error_log": "/home/epharr/.openclaw/workspace/gmail_monitor_errors.log",
                "backup_dir": "/home/epharr/.openclaw/workspace/email_backups"
            }
        }
        
        # Create config directory
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        # Save configuration
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"Configuration saved to {self.config_file}")
        return config
    
    def create_systemd_service(self):
        """Create systemd service file for automatic startup"""
        service_content = f"""[Unit]
Description=Gmail Monitoring System for zarapharr@gmail.com
After=network.target
Wants=network.target

[Service]
Type=simple
User=epharr
WorkingDirectory=/home/epharr/.openclaw/workspace
ExecStart=/home/epharr/.openclaw/workspace/venv/bin/python /home/epharr/.openclaw/workspace/gmail_monitor.py
Restart=always
RestartSec=30
Environment=PYTHONPATH=/home/epharr/.openclaw/workspace:/home/epharr/.openclaw/workspace/skills/google-workspace
StandardOutput=append:/home/epharr/.openclaw/workspace/gmail_monitor.log
StandardError=append:/home/epharr/.openclaw/workspace/gmail_monitor.log

# Security settings
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=read-only
ReadWritePaths=/home/epharr/.openclaw/workspace

[Install]
WantedBy=multi-user.target
"""
        
        with open(self.service_file, 'w') as f:
            f.write(service_content)
        
        logger.info(f"Systemd service file created: {self.service_file}")
        
        # Instructions for installation
        print("\n" + "="*60)
        print("To install the Gmail monitoring service:")
        print(f"1. sudo cp {self.service_file} /etc/systemd/system/")
        print("2. sudo systemctl daemon-reload")
        print("3. sudo systemctl enable gmail-monitor.service")
        print("4. sudo systemctl start gmail-monitor.service")
        print("5. sudo systemctl status gmail-monitor.service")
        print("="*60 + "\n")
    
    def create_startup_script(self):
        """Create startup script for manual launching"""
        script_content = f"""#!/bin/bash
# Gmail Monitoring System Startup Script

# Set environment variables
export PYTHONPATH="/home/epharr/.openclaw/workspace:/home/epharr/.openclaw/workspace/skills/google-workspace:$PYTHONPATH"
export PATH="/home/epharr/.openclaw/workspace/venv/bin:$PATH"

# Change to workspace directory
cd /home/epharr/.openclaw/workspace

# Create log file if it doesn't exist
touch gmail_monitor.log

# Start the monitoring system
echo "Starting Gmail monitoring system for zarapharr@gmail.com..."
echo "Log file: gmail_monitor.log"
echo "Config file: email_config/gmail_monitor_config.json"
echo "Press Ctrl+C to stop"
echo "========================================"

python gmail_monitor.py
"""
        
        script_path = self.config_dir / 'start_gmail_monitor.sh'
        with open(script_path, 'w') as f:
            f.write(script_content)
        
        # Make script executable
        os.chmod(script_path, 0o755)
        
        logger.info(f"Startup script created: {script_path}")
        return script_path
    
    def create_status_check_script(self):
        """Create script to check monitoring status"""
        script_content = f"""#!/bin/bash
# Gmail Monitoring Status Check Script

CONFIG_FILE="/home/epharr/.openclaw/workspace/email_config/gmail_monitor_config.json"
STATS_FILE="/home/epharr/.openclaw/workspace/gmail_monitor_stats.json"
ALERTS_FILE="/home/epharr/.openclaw/workspace/gmail_alerts.json"
LOG_FILE="/home/epharr/.openclaw/workspace/gmail_monitor.log"

echo "📧 Gmail Monitoring System Status"
echo "=================================="
echo ""

# Check if monitoring is running
if pgrep -f "gmail_monitor.py" > /dev/null; then
    echo "✅ Monitoring Status: ACTIVE"
else
    echo "❌ Monitoring Status: INACTIVE"
fi

echo ""
echo "📊 Recent Statistics:"
if [ -f "$STATS_FILE" ]; then
    if command -v jq >/dev/null 2>&1; then
        echo "Emails Processed: $(jq -r '.emails_processed // 0' "$STATS_FILE")"
        echo "Alerts Triggered: $(jq -r '.alerts_triggered // 0' "$STATS_FILE")"
        echo "Critical Alerts: $(jq -r '.critical_alerts // 0' "$STATS_FILE")"
        echo "Last Check: $(jq -r '.last_check_time // "Never"' "$STATS_FILE")"
    else
        echo "⚠️  jq not installed - install with: sudo apt-get install jq"
        echo "Stats file exists but cannot parse JSON"
    fi
else
    echo "No statistics file found"
fi

echo ""
echo "🚨 Recent Alerts:"
if [ -f "$ALERTS_FILE" ] && command -v jq >/dev/null 2>&1; then
    alert_count=$(jq 'length' "$ALERTS_FILE")
    echo "Total Alerts: $alert_count"
    if [ "$alert_count" -gt 0 ]; then
        echo "Latest alerts:"
        jq -r '.[-5:][] | "\(.timestamp) - \(.alert_type) - \(.subject)"' "$ALERTS_FILE"
    fi
else
    echo "No alerts file found or jq not available"
fi

echo ""
echo "📋 Log Information:"
if [ -f "$LOG_FILE" ]; then
    echo "Log file exists: $LOG_FILE"
    echo "Log size: $(du -h "$LOG_FILE" | cut -f1)"
    echo "Last log entry:"
    tail -n 1 "$LOG_FILE"
else
    echo "No log file found"
fi

echo ""
echo "🔧 Configuration:"
if [ -f "$CONFIG_FILE" ]; then
    echo "Config file exists: $CONFIG_FILE"
    if command -v jq >/dev/null 2>&1; then
        monitored_account=$(jq -r '.monitored_account // "Not set"' "$CONFIG_FILE")
        check_interval=$(jq -r '.check_interval_minutes // "Not set"' "$CONFIG_FILE")
        echo "Monitored Account: $monitored_account"
        echo "Check Interval: $check_interval minutes"
    fi
else
    echo "No config file found"
fi
"""
        
        script_path = self.config_dir / 'check_gmail_status.sh'
        with open(script_path, 'w') as f:
            f.write(script_content)
        
        # Make script executable
        os.chmod(script_path, 0o755)
        
        logger.info(f"Status check script created: {script_path}")
        return script_path
    
    def verify_google_credentials(self):
        """Verify Google OAuth credentials are available"""
        credentials_path = Path.home() / ".openclaw" / "google_credentials.json"
        token_path = Path.home() / ".openclaw" / "google_token.json"
        
        print("🔍 Checking Google OAuth credentials...")
        
        if credentials_path.exists():
            print(f"✅ Credentials file found: {credentials_path}")
            
            # Verify credentials format
            try:
                with open(credentials_path) as f:
                    creds = json.load(f)
                if 'installed' in creds:
                    print("✅ Credentials format appears valid")
                else:
                    print("⚠️  Credentials format may be invalid")
            except Exception as e:
                print(f"❌ Error reading credentials: {e}")
        else:
            print(f"❌ Credentials file NOT found: {credentials_path}")
            print("   You need to set up Google OAuth credentials first")
        
        if token_path.exists():
            print(f"✅ Token file found: {token_path}")
            
            # Verify token
            try:
                with open(token_path) as f:
                    token = json.load(f)
                if 'access_token' in token:
                    print("✅ Token format appears valid")
                else:
                    print("⚠️  Token format may be invalid")
            except Exception as e:
                print(f"❌ Error reading token: {e}")
        else:
            print(f"⚠️  Token file NOT found: {token_path}")
            print("   You may need to authorize the application on first run")
        
        return credentials_path.exists()
    
    def run_setup(self):
        """Run complete setup process"""
        print("🚀 Setting up Gmail Monitoring System for zarapharr@gmail.com")
        print("="*60)
        
        try:
            # Step 1: Verify Google credentials
            print("\n1. Verifying Google OAuth credentials...")
            credentials_ok = self.verify_google_credentials()
            
            if not credentials_ok:
                print("\n❌ Google OAuth credentials are missing!")
                print("   Please set up Google OAuth credentials first:")
                print("   1. Go to https://console.cloud.google.com/")
                print("   2. Create a new project or select existing")
                print("   3. Enable Gmail API")
                print("   4. Create OAuth 2.0 credentials")
                print("   5. Download credentials JSON")
                print("   6. Save as ~/.openclaw/google_credentials.json")
                return False
            
            # Step 2: Create configuration
            print("\n2. Creating configuration...")
            config = self.setup_configuration()
            print(f"   ✅ Configuration created with {len(config['alert_criteria']['priority_keywords'])} priority keywords")
            
            # Step 3: Create startup scripts
            print("\n3. Creating startup scripts...")
            startup_script = self.create_startup_script()
            status_script = self.create_status_check_script()
            print(f"   ✅ Startup script: {startup_script}")
            print(f"   ✅ Status script: {status_script}")
            
            # Step 4: Create systemd service (optional)
            print("\n4. Creating systemd service...")
            self.create_systemd_service()
            print("   ✅ Systemd service file created (manual installation required)")
            
            # Step 5: Create necessary directories
            print("\n5. Setting up directories...")
            backup_dir = Path('/home/epharr/.openclaw/workspace/email_backups')
            backup_dir.mkdir(exist_ok=True)
            print(f"   ✅ Backup directory: {backup_dir}")
            
            print("\n" + "="*60)
            print("✅ Setup completed successfully!")
            print("\nNext steps:")
            print(f"1. Run the monitoring system: {startup_script}")
            print(f"2. Check status: {status_script}")
            print("3. Monitor logs: tail -f gmail_monitor.log")
            print("\nTo install as a system service, follow the systemd instructions above.")
            print("="*60)
            
            return True
            
        except Exception as e:
            logger.error(f"Setup failed: {e}")
            print(f"\n❌ Setup failed: {e}")
            return False

def main():
    """Main setup function"""
    setup = GmailMonitorSetup()
    return setup.run_setup()

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)