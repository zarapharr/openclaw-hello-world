#!/usr/bin/env python3
"""
Email Delivery Monitoring and Backup System
Continuous monitoring, health checks, and backup delivery methods
"""

import json
import time
import logging
import threading
import schedule
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from email_delivery_system import EmailDeliverySystem
import requests
import os

logger = logging.getLogger('EmailMonitor')

class EmailDeliveryMonitor:
    """Comprehensive monitoring system for email delivery"""
    
    def __init__(self, email_system: EmailDeliverySystem):
        self.email_system = email_system
        self.monitoring = False
        self.monitor_thread = None
        self.health_checks = []
        self.alarms = []
        self.backup_delivery_methods = []
        
    def start_monitoring(self, interval_minutes: int = 30):
        """Start continuous monitoring"""
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, args=(interval_minutes,))
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
        logger.info(f"Started email delivery monitoring (interval: {interval_minutes} minutes)")
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=10)
        logger.info("Stopped email delivery monitoring")
    
    def _monitor_loop(self, interval_minutes: int):
        """Main monitoring loop"""
        while self.monitoring:
            try:
                self._perform_health_check()
                time.sleep(interval_minutes * 60)
            except Exception as e:
                logger.error(f"Monitoring loop error: {e}")
                time.sleep(60)  # Wait 1 minute before retrying
    
    def _perform_health_check(self):
        """Perform comprehensive health check"""
        check_time = datetime.now()
        health_status = {
            'timestamp': check_time,
            'dns_health': self._check_dns_health(),
            'smtp_connectivity': self._check_smtp_connectivity(),
            'email_validation': self._check_email_validation(),
            'spam_score_health': self._check_spam_score_health(),
            'overall_status': 'healthy'
        }
        
        # Determine overall status
        failed_checks = []
        for check, status in health_status.items():
            if check != 'timestamp' and check != 'overall_status' and status != 'healthy':
                failed_checks.append(f"{check}: {status}")
        
        if failed_checks:
            health_status['overall_status'] = 'degraded' if len(failed_checks) < 3 else 'critical'
            logger.warning(f"Health check issues: {', '.join(failed_checks)}")
            self._trigger_alarm('health_degraded', failed_checks)
        else:
            logger.info("Health check passed - all systems operational")
        
        self.health_checks.append(health_status)
        
        # Keep only last 24 hours of checks
        cutoff_time = check_time - timedelta(hours=24)
        self.health_checks = [check for check in self.health_checks if check['timestamp'] > cutoff_time]
    
    def _check_dns_health(self) -> str:
        """Check DNS health for sender and recipient domains"""
        try:
            sender_dns = self.email_system.check_dns_records('agentmail.to')
            target_dns = self.email_system.check_dns_records('gmail.com')
            
            if sender_dns['dns_health'] == 'poor' or target_dns['dns_health'] == 'poor':
                return 'poor'
            elif sender_dns['dns_health'] == 'error' or target_dns['dns_health'] == 'error':
                return 'error'
            elif sender_dns['dns_health'] == 'fair' or target_dns['dns_health'] == 'fair':
                return 'fair'
            else:
                return 'healthy'
        except Exception as e:
            logger.error(f"DNS health check failed: {e}")
            return 'error'
    
    def _check_smtp_connectivity(self) -> str:
        """Check SMTP connectivity to major providers"""
        test_servers = [
            ('smtp.gmail.com', 587),
            ('smtp.mail.yahoo.com', 587),
            ('smtp.outlook.com', 587)
        ]
        
        successful_connections = 0
        for host, port in test_servers:
            try:
                import socket
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(10)
                result = sock.connect_ex((host, port))
                sock.close()
                if result == 0:
                    successful_connections += 1
            except:
                pass
        
        if successful_connections >= 2:
            return 'healthy'
        elif successful_connections == 1:
            return 'degraded'
        else:
            return 'critical'
    
    def _check_email_validation(self) -> str:
        """Check email validation system"""
        try:
            # Test with known valid and invalid emails
            valid_test = self.email_system.validate_email_address('test@gmail.com')
            invalid_test = self.email_system.validate_email_address('invalid-email-format')
            
            if valid_test[0] and not invalid_test[0]:
                return 'healthy'
            else:
                return 'error'
        except:
            return 'error'
    
    def _check_spam_score_health(self) -> str:
        """Check spam score calculation"""
        try:
            test_content = "This is a legitimate newsletter with no spam words."
            test_subject = "THE DAILY CIRCUIT - Test"
            spam_result = self.email_system.check_spam_score(test_content, test_subject)
            
            if spam_result['spam_score'] < 3:
                return 'healthy'
            else:
                return 'degraded'
        except:
            return 'error'
    
    def _trigger_alarm(self, alarm_type: str, details: List[str]):
        """Trigger alarm for system issues"""
        alarm = {
            'timestamp': datetime.now(),
            'type': alarm_type,
            'details': details,
            'acknowledged': False
        }
        self.alarms.append(alarm)
        logger.error(f"ALARM TRIGGERED: {alarm_type} - {details}")
        
        # Save alarm to file for persistence
        self._save_alarms()
    
    def _save_alarms(self, filename: str = '/home/epharr/.openclaw/workspace/email_alarms.json'):
        """Save alarms to file"""
        try:
            with open(filename, 'w') as f:
                json.dump(self.alarms, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Failed to save alarms: {e}")
    
    def get_health_summary(self) -> Dict[str, any]:
        """Get current health summary"""
        if not self.health_checks:
            return {'status': 'no_data', 'message': 'No health checks performed yet'}
        
        latest_check = self.health_checks[-1]
        recent_checks = self.health_checks[-10:]  # Last 10 checks
        
        healthy_count = sum(1 for check in recent_checks if check['overall_status'] == 'healthy')
        
        return {
            'current_status': latest_check['overall_status'],
            'uptime_percentage': (healthy_count / len(recent_checks)) * 100 if recent_checks else 0,
            'last_check': latest_check['timestamp'],
            'total_checks': len(self.health_checks),
            'active_alarms': len([a for a in self.alarms if not a['acknowledged']])
        }

class BackupDeliverySystem:
    """Backup delivery methods when primary email fails"""
    
    def __init__(self, email_system: EmailDeliverySystem):
        self.email_system = email_system
        self.backup_methods = [
            self.webhook_delivery,
            self.file_backup,
            self.alternative_smtp_delivery
        ]
    
    def attempt_backup_delivery(self, subject: str, content: str, primary_failure_reason: str) -> Dict[str, any]:
        """Attempt backup delivery methods"""
        logger.warning(f"Attempting backup delivery due to: {primary_failure_reason}")
        
        for method in self.backup_methods:
            try:
                result = method(subject, content, primary_failure_reason)
                if result.get('success'):
                    logger.info(f"Backup delivery successful using {method.__name__}")
                    return result
            except Exception as e:
                logger.error(f"Backup method {method.__name__} failed: {e}")
                continue
        
        return {
            'success': False,
            'error': 'All backup delivery methods failed',
            'attempted_methods': [m.__name__ for m in self.backup_methods]
        }
    
    def webhook_delivery(self, subject: str, content: str, failure_reason: str) -> Dict[str, any]:
        """Deliver via webhook (e.g., Discord, Slack, Telegram)"""
        try:
            # This is a placeholder - you would configure actual webhook URLs
            webhook_url = os.environ.get('BACKUP_WEBHOOK_URL')
            if not webhook_url:
                return {'success': False, 'error': 'No webhook URL configured'}
            
            payload = {
                'text': f"THE DAILY CIRCUIT - Email Delivery Alert",
                'details': {
                    'subject': subject,
                    'failure_reason': failure_reason,
                    'timestamp': datetime.now().isoformat(),
                    'content_preview': content[:200] + '...' if len(content) > 200 else content
                }
            }
            
            response = requests.post(webhook_url, json=payload, timeout=30)
            return {
                'success': response.status_code == 200,
                'status_code': response.status_code,
                'method': 'webhook'
            }
        except Exception as e:
            return {'success': False, 'error': str(e), 'method': 'webhook'}
    
    def file_backup(self, subject: str, content: str, failure_reason: str) -> Dict[str, any]:
        """Save email to file as backup"""
        try:
            backup_dir = '/home/epharr/.openclaw/workspace/email_backups'
            os.makedirs(backup_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{backup_dir}/failed_email_{timestamp}.json"
            
            backup_data = {
                'timestamp': datetime.now().isoformat(),
                'subject': subject,
                'content': content,
                'failure_reason': failure_reason,
                'sender': self.email_system.sender_email,
                'recipient': self.email_system.target_email
            }
            
            with open(filename, 'w') as f:
                json.dump(backup_data, f, indent=2)
            
            return {
                'success': True,
                'filename': filename,
                'method': 'file_backup'
            }
        except Exception as e:
            return {'success': False, 'error': str(e), 'method': 'file_backup'}
    
    def alternative_smtp_delivery(self, subject: str, content: str, failure_reason: str) -> Dict[str, any]:
        """Try alternative SMTP servers"""
        try:
            # Use a different approach - try direct delivery to recipient's MX
            target_domain = self.email_system.target_email.split('@')[1]
            dns_info = self.email_system.check_dns_records(target_domain)
            
            if dns_info['mx_records']:
                # Try direct delivery to MX servers
                for priority, mx_server in dns_info['mx_records'][:2]:
                    try:
                        import smtplib
                        smtp = smtplib.SMTP(mx_server, 25, timeout=30)
                        
                        # Create simple message
                        msg = self.email_system.create_email_message(subject, content)
                        smtp.send_message(msg)
                        smtp.quit()
                        
                        return {
                            'success': True,
                            'server': mx_server,
                            'method': 'alternative_smtp'
                        }
                    except:
                        continue
            
            return {'success': False, 'error': 'Alternative SMTP delivery failed', 'method': 'alternative_smtp'}
        except Exception as e:
            return {'success': False, 'error': str(e), 'method': 'alternative_smtp'}

class NewsletterScheduler:
    """Schedule and manage newsletter deliveries"""
    
    def __init__(self, email_system: EmailDeliverySystem, monitor: EmailDeliveryMonitor):
        self.email_system = email_system
        self.monitor = monitor
        self.backup_system = BackupDeliverySystem(email_system)
        self.scheduled_deliveries = []
        
    def schedule_daily_delivery(self, delivery_time: str = "08:00"):
        """Schedule daily newsletter delivery"""
        schedule.every().day.at(delivery_time).do(self.deliver_daily_newsletter)
        logger.info(f"Scheduled daily newsletter delivery at {delivery_time}")
    
    def schedule_test_delivery(self, interval_hours: int = 24):
        """Schedule regular test deliveries"""
        schedule.every(interval_hours).hours.do(self.deliver_test_newsletter)
        logger.info(f"Scheduled test delivery every {interval_hours} hours")
    
    def deliver_daily_newsletter(self):
        """Deliver the daily newsletter"""
        try:
            subject = f"THE DAILY CIRCUIT - {datetime.now().strftime('%B %d, %Y')}"
            content = self.generate_daily_content()
            
            result = self.email_system.deliver_newsletter(subject, content)
            
            if not result['success']:
                logger.error(f"Primary delivery failed: {result.get('errors', [])}")
                backup_result = self.backup_system.attempt_backup_delivery(
                    subject, content, str(result.get('errors', []))
                )
                logger.info(f"Backup delivery result: {backup_result}")
            
            return result
            
        except Exception as e:
            logger.error(f"Daily newsletter delivery failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def deliver_test_newsletter(self):
        """Deliver test newsletter"""
        subject = f"THE DAILY CIRCUIT - Test Delivery {datetime.now().strftime('%H:%M')}"
        content = """
        <html>
        <body>
            <h1>THE DAILY CIRCUIT</h1>
            <h2>Test Delivery</h2>
            <p>This is an automated test delivery to verify the email system is working correctly.</p>
            <p>Delivery time: """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + """</p>
            <hr>
            <p><small>This is an automated test message.</small></p>
        </body>
        </html>
        """
        
        return self.email_system.deliver_newsletter(subject, content)
    
    def generate_daily_content(self) -> str:
        """Generate daily newsletter content"""
        # This would be replaced with actual content generation
        return """
        <html>
        <body>
            <h1>THE DAILY CIRCUIT</h1>
            <h2>""" + datetime.now().strftime('%B %d, %Y') + """</h2>
            <p>Welcome to today's edition of THE DAILY CIRCUIT!</p>
            <p>This is your daily newsletter with the latest updates and insights.</p>
            <hr>
            <p><small>To unsubscribe, reply with "unsubscribe" in the subject line.</small></p>
        </body>
        </html>
        """
    
    def run_scheduler(self):
        """Run the scheduler loop"""
        logger.info("Starting newsletter scheduler")
        while True:
            try:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
            except Exception as e:
                logger.error(f"Scheduler error: {e}")
                time.sleep(60)

def main():
    """Main function to run the complete email delivery system"""
    # Initialize systems
    email_system = EmailDeliverySystem()
    monitor = EmailDeliveryMonitor(email_system)
    scheduler = NewsletterScheduler(email_system, monitor)
    
    # Start monitoring
    monitor.start_monitoring(interval_minutes=30)
    
    # Schedule deliveries
    scheduler.schedule_daily_delivery("08:00")  # Daily at 8 AM
    scheduler.schedule_test_delivery(interval_hours=24)  # Daily test
    
    # Run initial test
    logger.info("Running initial delivery test...")
    test_result = scheduler.deliver_test_newsletter()
    logger.info(f"Initial test result: {'SUCCESS' if test_result['success'] else 'FAILED'}")
    
    # Save initial report
    report_file = email_system.save_delivery_report()
    logger.info(f"Initial report saved to: {report_file}")
    
    # Start scheduler (this will run forever)
    try:
        scheduler.run_scheduler()
    except KeyboardInterrupt:
        logger.info("Shutting down email delivery system...")
        monitor.stop_monitoring()

if __name__ == "__main__":
    main()