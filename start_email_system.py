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
