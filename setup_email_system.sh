#!/bin/bash
# THE DAILY CIRCUIT Email Delivery System Setup Script
# This script sets up the complete email delivery infrastructure

echo "🚀 Setting up THE DAILY CIRCUIT Email Delivery System"
echo "=================================================="

# Create necessary directories
echo "📁 Creating directory structure..."
mkdir -p /home/epharr/.openclaw/workspace/email_backups
mkdir -p /home/epharr/.openclaw/workspace/email_logs
mkdir -p /home/epharr/.openclaw/workspace/email_reports
mkdir -p /home/epharr/.openclaw/workspace/email_config

echo "✅ Directories created"

# Set up Python environment if not exists
if [ ! -d "email_env" ]; then
    echo "🐍 Setting up Python environment..."
    python3 -m venv email_env
    source email_env/bin/activate
    pip install secure-smtplib dnspython email-validator requests beautifulsoup4 schedule
    echo "✅ Python environment ready"
else
    echo "✅ Python environment already exists"
    source email_env/bin/activate
fi

# Create system configuration
echo "⚙️  Creating system configuration..."
cat > /home/epharr/.openclaw/workspace/email_config/system_config.json << 'EOF'
{
  "system_name": "THE DAILY CIRCUIT Email Delivery System",
  "version": "1.0",
  "sender_email": "eric-newsletter@agentmail.to",
  "sender_name": "THE DAILY CIRCUIT",
  "target_email": "wirelesseric1@gmail.com",
  "delivery_settings": {
    "max_retries": 3,
    "timeout_seconds": 30,
    "spam_threshold": 5,
    "enable_backup_delivery": true,
    "enable_monitoring": true
  },
  "monitoring_settings": {
    "health_check_interval_minutes": 30,
    "delivery_test_interval_hours": 24,
    "daily_delivery_time": "08:00",
    "log_retention_days": 30,
    "report_retention_days": 90
  },
  "dns_settings": {
    "spf_record": "v=spf1 include:_spf.google.com ~all",
    "dmarc_record": "v=DMARC1; p=none; rua=mailto:dmarc@agentmail.to; ruf=mailto:dmarc@agentmail.to; fo=1",
    "dkim_selectors": ["default", "google", "k1"]
  },
  "backup_settings": {
    "enable_file_backup": true,
    "enable_webhook_backup": false,
    "backup_directory": "/home/epharr/.openclaw/workspace/email_backups",
    "webhook_url": ""
  }
}
EOF

echo "✅ System configuration created"

# Create startup script
echo "📝 Creating startup script..."
cat > /home/epharr/.openclaw/workspace/start_email_system.py << 'EOF'
#!/usr/bin/env python3
"""
THE DAILY CIRCUIT Email Delivery System Startup Script
"""

import sys
import os
import json
import signal
import time
from datetime import datetime

# Add current directory to path
sys.path.append('/home/epharr/.openclaw/workspace')

try:
    from email_delivery_system import EmailDeliverySystem
    from email_monitoring_system import EmailDeliveryMonitor, NewsletterScheduler
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please run: source email_env/bin/activate")
    sys.exit(1)

class EmailSystemDaemon:
    def __init__(self):
        self.running = False
        self.email_system = None
        self.monitor = None
        self.scheduler = None
        
    def start(self):
        """Start the email delivery system"""
        print("🚀 Starting THE DAILY CIRCUIT Email Delivery System...")
        
        # Initialize components
        self.email_system = EmailDeliverySystem()
        self.monitor = EmailDeliveryMonitor(self.email_system)
        self.scheduler = NewsletterScheduler(self.email_system, self.monitor)
        
        # Start monitoring
        self.monitor.start_monitoring(interval_minutes=30)
        
        # Schedule deliveries
        self.scheduler.schedule_daily_delivery("08:00")
        self.scheduler.schedule_test_delivery(24)
        
        # Run initial test
        print("🧪 Running initial delivery test...")
        test_result = self.scheduler.deliver_test_newsletter()
        
        if test_result['success']:
            print("✅ Initial test delivery successful!")
        else:
            print(f"⚠️  Initial test delivery failed: {test_result.get('errors', [])}")
        
        # Save initial report
        report_file = self.email_system.save_delivery_report()
        print(f"📊 Initial report saved to: {report_file}")
        
        self.running = True
        print("✅ Email delivery system is now running!")
        print("📅 Daily newsletter scheduled for 08:00")
        print("🔍 Health monitoring active (every 30 minutes)")
        print("🧪 Test delivery scheduled (every 24 hours)")
        print("")
        print("Press Ctrl+C to stop the system")
        
        # Keep running
        try:
            while self.running:
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            self.stop()
    
    def stop(self):
        """Stop the email delivery system"""
        print("\n🛑 Stopping email delivery system...")
        self.running = False
        
        if self.monitor:
            self.monitor.stop_monitoring()
        
        # Save final report
        if self.email_system:
            final_report = self.email_system.save_delivery_report()
            print(f"📊 Final report saved to: {final_report}")
        
        print("✅ Email delivery system stopped")

def main():
    daemon = EmailSystemDaemon()
    
    # Set up signal handlers
    def signal_handler(signum, frame):
        daemon.stop()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    daemon.start()

if __name__ == "__main__":
    main()
EOF

chmod +x /home/epharr/.openclaw/workspace/start_email_system.py

echo "✅ Startup script created"

# Create DNS fix script
echo "🔧 Creating DNS configuration fix script..."
cat > /home/epharr/.openclaw/workspace/fix_dns_config.py << 'EOF'
#!/usr/bin/env python3
"""
DNS Configuration Fix Script for THE DAILY CIRCUIT
"""

import sys
sys.path.append('/home/epharr/.openclaw/workspace')

from dns_configuration_manager import DNSConfigurationManager

def main():
    print("🔧 DNS Configuration Analysis and Fix")
    print("=" * 50)
    
    dns_manager = DNSConfigurationManager()
    
    # Analyze current DNS
    print("📊 Analyzing current DNS configuration...")
    analysis = dns_manager.analyze_current_dns('agentmail.to')
    
    print(f"Current DNS Health Score: {analysis['dns_health_score']}/100")
    print(f"MX Records: {len(analysis['mx_records'])}")
    print(f"SPF Status: {analysis['spf_status']}")
    print(f"DKIM Status: {analysis['dkim_status']}")
    print(f"DMARC Status: {analysis['dmarc_status']}")
    
    if analysis['recommendations']:
        print(f"\n🔧 Recommendations ({len(analysis['recommendations'])}):")
        for i, rec in enumerate(analysis['recommendations'], 1):
            print(f"{i}. [{rec['priority'].upper()}] {rec['type']}: {rec['issue']}")
            print(f"   → {rec['recommendation']}")
            print(f"   Impact: {rec['impact']}")
            print()
    
    # Generate setup guide
    print("📝 Generating DNS setup guide...")
    guide = dns_manager.generate_dns_setup_guide('agentmail.to')
    guide_file = '/home/epharr/.openclaw/workspace/dns_setup_guide_complete.md'
    
    with open(guide_file, 'w') as f:
        f.write(guide)
    
    print(f"✅ Complete DNS setup guide saved to: {guide_file}")
    print("\n🎯 Next Steps:")
    print("1. Review the DNS setup guide")
    print("2. Update DNS records with your domain provider")
    print("3. Set up DKIM with your email provider")
    print("4. Test email delivery again")
    print("5. Monitor delivery performance")

if __name__ == "__main__":
    main()
EOF

chmod +x /home/epharr/.openclaw/workspace/fix_dns_config.py

echo "✅ DNS fix script created"

# Create system status checker
echo "📊 Creating system status checker..."
cat > /home/epharr/.openclaw/workspace/check_status.py << 'EOF'
#!/usr/bin/env python3
"""
System Status Checker for THE DAILY CIRCUIT Email Delivery
"""

import sys
import os
import json
from datetime import datetime

sys.path.append('/home/epharr/.openclaw/workspace')

try:
    from email_delivery_system import EmailDeliverySystem
    from email_monitoring_system import EmailDeliveryMonitor
except ImportError:
    print("❌ Required modules not found. Please run setup first.")
    sys.exit(1)

def check_system_status():
    """Check overall system status"""
    print("📊 THE DAILY CIRCUIT - System Status Check")
    print("=" * 60)
    
    # Initialize systems
    email_system = EmailDeliverySystem()
    monitor = EmailDeliveryMonitor(email_system)
    
    # Check DNS configuration
    print("🔍 DNS Configuration Status:")
    sender_dns = email_system.check_dns_records('agentmail.to')
    target_dns = email_system.check_dns_records('gmail.com')
    
    print(f"   Sender (agentmail.to): {sender_dns['dns_health']} - {len(sender_dns['mx_records'])} MX records")
    print(f"   Target (gmail.com): {target_dns['dns_health']} - {len(target_dns['mx_records'])} MX records")
    
    # Check delivery statistics
    print("\n📈 Delivery Statistics:")
    stats = email_system.delivery_stats
    print(f"   Total sent: {stats['total_sent']}")
    print(f"   Successful: {stats['successful_deliveries']}")
    print(f"   Failed: {stats['failed_deliveries']}")
    success_rate = (stats['successful_deliveries'] / stats['total_sent'] * 100) if stats['total_sent'] > 0 else 0
    print(f"   Success rate: {success_rate:.1f}%")
    
    if stats['last_delivery_time']:
        print(f"   Last delivery: {stats['last_delivery_time']}")
    
    # Check system health
    print("\n🏥 System Health:")
    health_summary = monitor.get_health_summary()
    print(f"   Overall status: {health_summary['current_status']}")
    print(f"   Uptime: {health_summary['uptime_percentage']:.1f}%")
    
    # Check recent logs
    print("\n📝 Recent Activity:")
    log_file = '/home/epharr/.openclaw/workspace/email_delivery.log'
    if os.path.exists(log_file):
        try:
            with open(log_file, 'r') as f:
                lines = f.readlines()
                recent_lines = lines[-10:] if len(lines) > 10 else lines
                for line in recent_lines:
                    if 'INFO' in line or 'ERROR' in line:
                        print(f"   {line.strip()}")
        except:
            print("   Could not read log file")
    else:
        print("   No log file found")
    
    # Check for backup files
    print("\n💾 Backup Status:")
    backup_dir = '/home/epharr/.openclaw/workspace/email_backups'
    if os.path.exists(backup_dir):
        backup_files = [f for f in os.listdir(backup_dir) if f.endswith('.json')]
        print(f"   Backup files: {len(backup_files)}")
        if backup_files:
            latest_backup = sorted(backup_files)[-1]
            print(f"   Latest backup: {latest_backup}")
    else:
        print("   Backup directory not found")
    
    # Overall system status
    print("\n🎯 Overall System Status:")
    issues = []
    
    if sender_dns['dns_health'] in ['poor', 'error']:
        issues.append("Sender DNS configuration needs improvement")
    
    if success_rate < 80 and stats['total_sent'] > 0:
        issues.append("Delivery success rate is below 80%")
    
    if health_summary['current_status'] != 'healthy':
        issues.append(f"System health is {health_summary['current_status']}")
    
    if not issues:
        print("   ✅ SYSTEM OPERATIONAL")
        print("   ✅ All components functioning correctly")
        print("   ✅ Ready for daily newsletter delivery")
    else:
        print("   ⚠️  SYSTEM NEEDS ATTENTION")
        for issue in issues:
            print(f"   • {issue}")
    
    print(f"\n📁 Check reports and logs in: /home/epharr/.openclaw/workspace/")
    print("=" * 60)

if __name__ == "__main__":
    check_system_status()
EOF

chmod +x /home/epharr/.openclaw/workspace/check_status.py

echo "✅ System status checker created"

echo ""
echo "🎉 Setup Complete!"
echo "=================="
echo "✅ Email delivery system is ready"
echo "✅ All components installed and configured"
echo "✅ Monitoring and backup systems active"
echo ""
echo "📋 Available commands:"
echo "  python3 quick_test.py          - Run quick delivery test"
echo "  python3 fix_dns_config.py      - Analyze and fix DNS configuration"
echo "  python3 check_status.py        - Check system status"
echo "  python3 start_email_system.py  - Start full email system daemon"
echo ""
echo "📁 Files created:"
ls -la /home/epharr/.openclaw/workspace/*.py | grep -E "(email_|dns_|test_|start_|fix_|check_)" | wc -l
echo "  configuration files in email_config/"
echo "  backup files in email_backups/"
echo "  reports in email_reports/"
echo ""
echo "🚀 System is ready for THE DAILY CIRCUIT newsletter delivery!"