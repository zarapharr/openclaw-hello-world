#!/usr/bin/env python3
"""
Comprehensive Email Delivery Test Suite
Tests all components of the email delivery system
"""

import unittest
import json
import time
import os
from datetime import datetime
from email_delivery_system import EmailDeliverySystem
from email_monitoring_system import EmailDeliveryMonitor, BackupDeliverySystem
from dns_configuration_manager import DNSConfigurationManager

class TestEmailDeliverySystem(unittest.TestCase):
    """Test cases for the email delivery system"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.email_system = EmailDeliverySystem()
        self.monitor = EmailDeliveryMonitor(self.email_system)
        self.backup_system = BackupDeliverySystem(self.email_system)
        self.dns_manager = DNSConfigurationManager()
    
    def test_email_validation(self):
        """Test email address validation"""
        # Test valid email
        valid, msg = self.email_system.validate_email_address('test@gmail.com')
        self.assertTrue(valid)
        
        # Test invalid email
        valid, msg = self.email_system.validate_email_address('invalid-email')
        self.assertFalse(valid)
        
        # Test empty email
        valid, msg = self.email_system.validate_email_address('')
        self.assertFalse(valid)
    
    def test_dns_record_checking(self):
        """Test DNS record checking"""
        dns_info = self.email_system.check_dns_records('gmail.com')
        
        self.assertIn('mx_records', dns_info)
        self.assertIn('spf_record', dns_info)
        self.assertIn('dns_health', dns_info)
        self.assertIn('a_record', dns_info)
        
        # Gmail should have good DNS health
        self.assertIn(dns_info['dns_health'], ['good', 'excellent'])
    
    def test_spam_score_calculation(self):
        """Test spam score calculation"""
        # Test clean content
        clean_content = "This is a legitimate newsletter with no spam words."
        clean_subject = "THE DAILY CIRCUIT - Daily News"
        spam_result = self.email_system.check_spam_score(clean_content, clean_subject)
        
        self.assertIn('spam_score', spam_result)
        self.assertIn('spam_level', spam_result)
        self.assertIn('reasons', spam_result)
        self.assertLess(spam_result['spam_score'], 3)  # Should be low spam score
        
        # Test spammy content
        spammy_content = "FREE WINNER!!! Click here now!!! Act fast!!!"
        spammy_subject = "CONGRATULATIONS YOU WON!!!"
        spam_result = self.email_system.check_spam_score(spammy_content, spammy_subject)
        
        self.assertGreater(spam_result['spam_score'], 5)  # Should be high spam score
    
    def test_email_message_creation(self):
        """Test email message creation"""
        subject = "Test Newsletter"
        content = "<html><body><h1>Test</h1><p>Content</p></body></html>"
        
        msg = self.email_system.create_email_message(subject, content)
        
        self.assertEqual(msg['Subject'], subject)
        self.assertEqual(msg['From'], f'"THE DAILY CIRCUIT" <eric-newsletter@agentmail.to>')
        self.assertEqual(msg['To'], 'wirelesseric1@gmail.com')
        self.assertIn('Message-ID', msg)
        self.assertIn('List-Unsubscribe', msg)
    
    def test_smtp_server_discovery(self):
        """Test SMTP server discovery"""
        servers = self.email_system.get_smtp_servers('gmail.com')
        
        self.assertIsInstance(servers, list)
        self.assertGreater(len(servers), 0)
        
        # Should include gmail's SMTP servers
        server_strings = [f"{host}:{port}" for host, port in servers]
        gmail_servers = [s for s in server_strings if 'gmail' in s.lower()]
        self.assertGreater(len(gmail_servers), 0)
    
    def test_backup_delivery_methods(self):
        """Test backup delivery methods"""
        subject = "Test Backup Delivery"
        content = "Test content for backup delivery"
        failure_reason = "Primary SMTP failed"
        
        # Test file backup (should always work)
        result = self.backup_system.file_backup(subject, content, failure_reason)
        self.assertTrue(result['success'])
        self.assertIn('filename', result)
        self.assertEqual(result['method'], 'file_backup')
        
        # Verify file was created
        self.assertTrue(os.path.exists(result['filename']))
        
        # Test webhook delivery (may fail if no webhook configured)
        result = self.backup_system.webhook_delivery(subject, content, failure_reason)
        # Should handle gracefully even without webhook URL
        self.assertIn('success', result)
        self.assertEqual(result['method'], 'webhook')
    
    def test_dns_analysis(self):
        """Test DNS analysis"""
        analysis = self.dns_manager.analyze_current_dns('gmail.com')
        
        self.assertIn('domain', analysis)
        self.assertIn('dns_health_score', analysis)
        self.assertIn('recommendations', analysis)
        self.assertIn('mx_records', analysis)
        
        # Gmail should have a good health score
        self.assertGreater(analysis['dns_health_score'], 70)
    
    def test_monitoring_health_checks(self):
        """Test monitoring health checks"""
        # Perform a health check
        self.monitor._perform_health_check()
        
        # Should have health check data
        self.assertGreater(len(self.monitor.health_checks), 0)
        
        # Get health summary
        summary = self.monitor.get_health_summary()
        self.assertIn('current_status', summary)
        self.assertIn('uptime_percentage', summary)
    
    def test_delivery_statistics(self):
        """Test delivery statistics tracking"""
        initial_stats = self.email_system.delivery_stats.copy()
        
        # Perform a test delivery
        subject = "Test Statistics"
        content = "Test content"
        result = self.email_system.deliver_newsletter(subject, content)
        
        # Check statistics were updated
        self.assertGreater(self.email_system.delivery_stats['total_sent'], initial_stats['total_sent'])
        
        if result['success']:
            self.assertGreater(self.email_system.delivery_stats['successful_deliveries'], 
                             initial_stats['successful_deliveries'])
        else:
            self.assertGreater(self.email_system.delivery_stats['failed_deliveries'], 
                             initial_stats['failed_deliveries'])
    
    def test_report_generation(self):
        """Test delivery report generation"""
        # Generate a report
        report = self.email_system.get_delivery_report()
        
        self.assertIn('statistics', report)
        self.assertIn('sender_dns', report)
        self.assertIn('target_dns', report)
        self.assertIn('timestamp', report)
        
        # Save report to file
        report_file = self.email_system.save_delivery_report()
        self.assertTrue(os.path.exists(report_file))
        
        # Verify file contains valid JSON
        with open(report_file, 'r') as f:
            saved_report = json.load(f)
        self.assertIn('statistics', saved_report)

class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system"""
    
    def setUp(self):
        """Set up integration test fixtures"""
        self.email_system = EmailDeliverySystem()
        self.monitor = EmailDeliveryMonitor(self.email_system)
    
    def test_complete_delivery_workflow(self):
        """Test complete delivery workflow"""
        subject = "Integration Test - THE DAILY CIRCUIT"
        content = """
        <html>
        <body>
            <h1>THE DAILY CIRCUIT</h1>
            <h2>Integration Test</h2>
            <p>This is a complete integration test of the email delivery system.</p>
            <p>Testing all components: DNS validation, spam checking, message creation, delivery, and monitoring.</p>
            <hr>
            <p><small>To unsubscribe, reply with "unsubscribe" in the subject line.</small></p>
        </body>
        </html>
        """
        
        # Perform complete delivery
        result = self.email_system.deliver_newsletter(subject, content)
        
        # Verify result structure
        self.assertIn('success', result)
        self.assertIn('attempts', result)
        
        # Check monitoring picked up the delivery
        time.sleep(1)  # Give monitoring a moment
        health_summary = self.monitor.get_health_summary()
        self.assertIn('current_status', health_summary)
        
        print(f"Integration test result: {'SUCCESS' if result['success'] else 'FAILED'}")
        if not result['success']:
            print(f"Errors: {result.get('errors', [])}")

def run_comprehensive_tests():
    """Run all tests and generate report"""
    print("Starting comprehensive email delivery system tests...")
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test cases
    suite.addTests(loader.loadTestsFromTestCase(TestEmailDeliverySystem))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Generate test report
    test_report = {
        'timestamp': datetime.now().isoformat(),
        'tests_run': result.testsRun,
        'failures': len(result.failures),
        'errors': len(result.errors),
        'success_rate': ((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100) if result.testsRun > 0 else 0
    }
    
    # Save test report
    report_file = '/home/epharr/.openclaw/workspace/test_report.json'
    with open(report_file, 'w') as f:
        json.dump(test_report, f, indent=2)
    
    print(f"\n{'='*60}")
    print(f"Test Summary:")
    print(f"Tests run: {test_report['tests_run']}")
    print(f"Failures: {test_report['failures']}")
    print(f"Errors: {test_report['errors']}")
    print(f"Success rate: {test_report['success_rate']:.1f}%")
    print(f"Report saved to: {report_file}")
    print(f"{'='*60}")
    
    return result.wasSuccessful()

def test_email_delivery():
    """Quick test of email delivery"""
    print("Running quick email delivery test...")
    
    email_system = EmailDeliverySystem()
    
    subject = "THE DAILY CIRCUIT - Quick Test"
    content = """
    <html>
    <body>
        <h1>THE DAILY CIRCUIT</h1>
        <h2>Quick Delivery Test</h2>
        <p>This is a quick test of the email delivery system.</p>
        <p>Time: """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + """</p>
        <hr>
        <p><small>To unsubscribe, reply with "unsubscribe" in the subject line.</small></p>
    </body>
    </html>
    """
    
    result = email_system.deliver_newsletter(subject, content)
    
    print(f"Delivery result: {'SUCCESS' if result['success'] else 'FAILED'}")
    print(f"Attempts: {result['attempts']}")
    
    if result['success']:
        print(f"Server used: {result.get('server_used', 'Unknown')}")
        print(f"Delivery time: {result.get('delivery_time', 'Unknown')}")
    else:
        print(f"Errors: {result.get('errors', [])}")
    
    # Save report
    report_file = email_system.save_delivery_report()
    print(f"Delivery report saved to: {report_file}")
    
    return result['success']

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == 'quick':
        # Quick test only
        success = test_email_delivery()
        sys.exit(0 if success else 1)
    else:
        # Full test suite
        success = run_comprehensive_tests()
        sys.exit(0 if success else 1)