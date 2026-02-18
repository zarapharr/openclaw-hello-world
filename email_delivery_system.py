#!/usr/bin/env python3
"""
THE DAILY CIRCUIT - Bulletproof Email Delivery System
Comprehensive email delivery infrastructure with monitoring, error handling, and redundancy.
"""

import smtplib
import dns.resolver
import dns.exception
import email.utils
import email.mime.text
import email.mime.multipart
import json
import time
import logging
import traceback
import socket
import ssl
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
from email.utils import formataddr
from typing import Dict, List, Optional, Tuple
import requests
from email_validator import validate_email, EmailNotValidError

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/home/epharr/.openclaw/workspace/email_delivery.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('DailyCircuitEmail')

class EmailDeliverySystem:
    """Bulletproof email delivery system for THE DAILY CIRCUIT"""
    
    def __init__(self):
        self.sender_email = "eric-newsletter@agentmail.to"
        self.sender_name = "THE DAILY CIRCUIT"
        self.target_email = "wirelesseric1@gmail.com"
        self.dns_cache = {}
        self.delivery_stats = {
            'total_sent': 0,
            'successful_deliveries': 0,
            'failed_deliveries': 0,
            'retry_attempts': 0,
            'last_delivery_time': None,
            'error_log': []
        }
        self.setup_dns_resolver()
        
    def setup_dns_resolver(self):
        """Setup DNS resolver with multiple fallback servers"""
        self.dns_resolver = dns.resolver.Resolver()
        self.dns_resolver.nameservers = [
            '8.8.8.8',      # Google Primary
            '8.8.4.4',      # Google Secondary
            '1.1.1.1',      # Cloudflare Primary
            '1.0.0.1',      # Cloudflare Secondary
            '208.67.222.222', # OpenDNS Primary
            '208.67.220.220'  # OpenDNS Secondary
        ]
        self.dns_resolver.timeout = 5
        self.dns_resolver.lifetime = 10
        
    def validate_email_address(self, email: str) -> Tuple[bool, str]:
        """Validate email address format and deliverability"""
        try:
            validation = validate_email(email, check_deliverability=True)
            return True, validation.normalized
        except EmailNotValidError as e:
            return False, str(e)
        except Exception as e:
            return False, f"Validation error: {str(e)}"
    
    def check_dns_records(self, domain: str) -> Dict[str, any]:
        """Comprehensive DNS record checking"""
        records = {
            'domain': domain,
            'mx_records': [],
            'spf_record': None,
            'dkim_record': None,
            'dmarc_record': None,
            'a_record': None,
            'dns_health': 'unknown'
        }
        
        try:
            # Check MX records
            try:
                mx_answers = self.dns_resolver.resolve(domain, 'MX')
                records['mx_records'] = [(int(r.preference), str(r.exchange).rstrip('.')) 
                                       for r in mx_answers]
                records['mx_records'].sort()
            except dns.exception.DNSException:
                pass
            
            # Check SPF record
            try:
                txt_answers = self.dns_resolver.resolve(domain, 'TXT')
                for txt in txt_answers:
                    txt_str = str(txt).strip('"')
                    if txt_str.startswith('v=spf1'):
                        records['spf_record'] = txt_str
                        break
            except dns.exception.DNSException:
                pass
            
            # Check A record
            try:
                a_answers = self.dns_resolver.resolve(domain, 'A')
                records['a_record'] = [str(r) for r in a_answers]
            except dns.exception.DNSException:
                pass
            
            # Determine DNS health
            if records['mx_records'] and records['spf_record']:
                records['dns_health'] = 'excellent'
            elif records['mx_records']:
                records['dns_health'] = 'good'
            elif records['a_record']:
                records['dns_health'] = 'fair'
            else:
                records['dns_health'] = 'poor'
                
        except Exception as e:
            logger.error(f"DNS check error for {domain}: {e}")
            records['dns_health'] = 'error'
            
        return records
    
    def check_spam_score(self, email_content: str, subject: str) -> Dict[str, any]:
        """Check email content for spam indicators"""
        spam_score = 0
        spam_reasons = []
        
        # Check for common spam words
        spam_words = [
            'free', 'win', 'winner', 'congratulations', 'prize', 'lottery',
            'viagra', 'cialis', 'pharmacy', 'pills', 'meds', 'weight loss',
            'make money', 'earn $', 'work from home', 'click here', 'act now',
            'limited time', 'urgent', 'expires', 'guarantee', 'risk free'
        ]
        
        content_lower = (subject + " " + email_content).lower()
        
        for word in spam_words:
            if word in content_lower:
                spam_score += 2
                spam_reasons.append(f"Contains spam word: '{word}'")
        
        # Check for excessive caps
        caps_ratio = sum(1 for c in email_content if c.isupper()) / len(email_content) if email_content else 0
        if caps_ratio > 0.3:
            spam_score += 3
            spam_reasons.append(f"Excessive capitalization ({caps_ratio:.1%})")
        
        # Check for excessive exclamation marks
        exclamation_count = email_content.count('!')
        if exclamation_count > 5:
            spam_score += 2
            spam_reasons.append(f"Too many exclamation marks ({exclamation_count})")
        
        # Check for lack of unsubscribe link
        if 'unsubscribe' not in content_lower:
            spam_score += 1
            spam_reasons.append("Missing unsubscribe link")
        
        return {
            'spam_score': spam_score,
            'spam_level': 'low' if spam_score < 3 else 'medium' if spam_score < 7 else 'high',
            'reasons': spam_reasons
        }
    
    def create_email_message(self, subject: str, content: str, content_type: str = 'html') -> MIMEMultipart:
        """Create a properly formatted email message"""
        msg = MIMEMultipart('alternative')
        msg['Subject'] = Header(subject, 'utf-8')
        msg['From'] = formataddr((str(Header(self.sender_name, 'utf-8')), self.sender_email))
        msg['To'] = self.target_email
        msg['Date'] = email.utils.formatdate(localtime=True)
        msg['Message-ID'] = email.utils.make_msgid(domain='agentmail.to')
        msg['List-Unsubscribe'] = '<mailto:unsubscribe@agentmail.to?subject=unsubscribe>'
        msg['Precedence'] = 'bulk'
        msg['X-Mailer'] = 'THE DAILY CIRCUIT Email System v1.0'
        
        # Add text version
        text_content = self.html_to_text(content) if content_type == 'html' else content
        msg.attach(MIMEText(text_content, 'plain', 'utf-8'))
        
        # Add HTML version if provided
        if content_type == 'html':
            msg.attach(MIMEText(content, 'html', 'utf-8'))
        
        return msg
    
    def html_to_text(self, html: str) -> str:
        """Convert HTML to plain text"""
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html, 'html.parser')
            return soup.get_text()
        except:
            # Fallback simple conversion
            import re
            text = re.sub('<[^<]+?>', '', html)
            return text.strip()
    
    def get_smtp_servers(self, domain: str) -> List[Tuple[str, int]]:
        """Get SMTP servers for a domain with fallback options"""
        servers = []
        
        # Check DNS records
        dns_info = self.check_dns_records(domain)
        
        # Add MX servers first (highest priority)
        if dns_info['mx_records']:
            for priority, server in dns_info['mx_records'][:3]:  # Top 3 MX servers
                servers.append((server, 25))
                servers.append((server, 587))  # Submission port
                servers.append((server, 465))  # SSL port
        
        # Fallback to A record
        if not servers and dns_info['a_record']:
            for ip in dns_info['a_record']:
                servers.append((ip, 25))
        
        # Add common SMTP servers as last resort
        if not servers:
            common_servers = [
                ('smtp.gmail.com', 587),
                ('smtp.mail.yahoo.com', 587),
                ('smtp.outlook.com', 587),
                ('mail.' + domain, 25),
                ('smtp.' + domain, 25)
            ]
            servers.extend(common_servers)
        
        return servers
    
    def send_email_with_retry(self, msg: MIMEMultipart, max_retries: int = 3) -> Dict[str, any]:
        """Send email with comprehensive retry logic"""
        result = {
            'success': False,
            'attempts': 0,
            'errors': [],
            'delivery_time': None,
            'server_used': None
        }
        
        # Get target domain
        target_domain = self.target_email.split('@')[1]
        smtp_servers = self.get_smtp_servers(target_domain)
        
        for attempt in range(max_retries):
            result['attempts'] += 1
            
            for server_host, server_port in smtp_servers:
                try:
                    logger.info(f"Attempt {attempt + 1}: Trying {server_host}:{server_port}")
                    
                    # Try different connection methods
                    connection_methods = [
                        self.connect_smtp_starttls,
                        self.connect_smtp_ssl,
                        self.connect_smtp_plain
                    ]
                    
                    for connect_method in connection_methods:
                        try:
                            smtp = connect_method(server_host, server_port)
                            if smtp:
                                try:
                                    # Send email
                                    smtp.send_message(msg)
                                    result['success'] = True
                                    result['delivery_time'] = datetime.now()
                                    result['server_used'] = f"{server_host}:{server_port}"
                                    
                                    logger.info(f"Email delivered successfully via {server_host}:{server_port}")
                                    smtp.quit()
                                    return result
                                    
                                except Exception as e:
                                    error_msg = f"Send failed: {str(e)}"
                                    result['errors'].append(error_msg)
                                    logger.warning(error_msg)
                                finally:
                                    try:
                                        smtp.quit()
                                    except:
                                        pass
                                        
                        except Exception as e:
                            error_msg = f"Connection failed with {connect_method.__name__}: {str(e)}"
                            result['errors'].append(error_msg)
                            logger.debug(error_msg)
                    
                except Exception as e:
                    error_msg = f"Server {server_host}:{server_port} failed: {str(e)}"
                    result['errors'].append(error_msg)
                    logger.warning(error_msg)
            
            # Wait before retry (exponential backoff)
            if attempt < max_retries - 1 and not result['success']:
                wait_time = (attempt + 1) * 30  # 30s, 60s, 90s
                logger.info(f"Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
        
        return result
    
    def connect_smtp_starttls(self, host: str, port: int) -> Optional[smtplib.SMTP]:
        """Connect using STARTTLS"""
        try:
            smtp = smtplib.SMTP(host, port, timeout=30)
            smtp.ehlo()
            if smtp.has_extn('STARTTLS'):
                context = ssl.create_default_context()
                smtp.starttls(context=context)
                smtp.ehlo()
            return smtp
        except:
            return None
    
    def connect_smtp_ssl(self, host: str, port: int) -> Optional[smtplib.SMTP_SSL]:
        """Connect using SSL/TLS"""
        try:
            if port == 465:
                context = ssl.create_default_context()
                return smtplib.SMTP_SSL(host, port, context=context, timeout=30)
        except:
            return None
    
    def connect_smtp_plain(self, host: str, port: int) -> Optional[smtplib.SMTP]:
        """Connect using plain SMTP"""
        try:
            return smtplib.SMTP(host, port, timeout=30)
        except:
            return None
    
    def deliver_newsletter(self, subject: str, content: str, content_type: str = 'html') -> Dict[str, any]:
        """Main method to deliver the newsletter"""
        logger.info(f"Starting newsletter delivery: {subject}")
        
        # Validate email addresses
        sender_valid, sender_msg = self.validate_email_address(self.sender_email)
        target_valid, target_msg = self.validate_email_address(self.target_email)
        
        if not sender_valid or not target_valid:
            error_msg = f"Email validation failed: {sender_msg} | {target_msg}"
            logger.error(error_msg)
            return {'success': False, 'error': error_msg}
        
        # Check DNS health
        sender_domain = self.sender_email.split('@')[1]
        target_domain = self.target_email.split('@')[1]
        
        sender_dns = self.check_dns_records(sender_domain)
        target_dns = self.check_dns_records(target_domain)
        
        logger.info(f"Sender DNS health: {sender_dns['dns_health']}")
        logger.info(f"Target DNS health: {target_dns['dns_health']}")
        
        # Check spam score
        spam_check = self.check_spam_score(content, subject)
        logger.info(f"Spam score: {spam_check['spam_score']} ({spam_check['spam_level']})")
        
        if spam_check['spam_score'] > 5:
            logger.warning(f"High spam score detected: {spam_check['reasons']}")
        
        # Create email message
        try:
            msg = self.create_email_message(subject, content, content_type)
        except Exception as e:
            error_msg = f"Failed to create email message: {str(e)}"
            logger.error(error_msg)
            return {'success': False, 'error': error_msg}
        
        # Send email with retry logic
        delivery_result = self.send_email_with_retry(msg)
        
        # Update statistics
        self.delivery_stats['total_sent'] += 1
        if delivery_result['success']:
            self.delivery_stats['successful_deliveries'] += 1
            self.delivery_stats['last_delivery_time'] = delivery_result['delivery_time']
        else:
            self.delivery_stats['failed_deliveries'] += 1
            self.delivery_stats['error_log'].append({
                'timestamp': datetime.now(),
                'subject': subject,
                'errors': delivery_result['errors']
            })
        
        self.delivery_stats['retry_attempts'] += delivery_result['attempts'] - 1
        
        # Log results
        if delivery_result['success']:
            logger.info(f"Newsletter delivered successfully in {delivery_result['attempts']} attempts")
        else:
            logger.error(f"Newsletter delivery failed after {delivery_result['attempts']} attempts")
            logger.error(f"Errors: {delivery_result['errors']}")
        
        return delivery_result
    
    def get_delivery_report(self) -> Dict[str, any]:
        """Get comprehensive delivery statistics"""
        return {
            'statistics': self.delivery_stats,
            'sender_dns': self.check_dns_records(self.sender_email.split('@')[1]),
            'target_dns': self.check_dns_records(self.target_email.split('@')[1]),
            'timestamp': datetime.now()
        }
    
    def save_delivery_report(self, filename: str = None):
        """Save delivery report to file"""
        if filename is None:
            filename = f"/home/epharr/.openclaw/workspace/delivery_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        report = self.get_delivery_report()
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        logger.info(f"Delivery report saved to {filename}")
        return filename

def main():
    """Main function for testing the email delivery system"""
    email_system = EmailDeliverySystem()
    
    # Test delivery
    test_subject = "THE DAILY CIRCUIT - Test Delivery"
    test_content = """
    <html>
    <body>
        <h1>THE DAILY CIRCUIT</h1>
        <p>This is a test of the bulletproof email delivery system.</p>
        <p>If you're receiving this email, the delivery system is working correctly!</p>
        <hr>
        <p><small>To unsubscribe, reply with "unsubscribe" in the subject line.</small></p>
    </body>
    </html>
    """
    
    print("Starting email delivery test...")
    result = email_system.deliver_newsletter(test_subject, test_content)
    
    print(f"Delivery result: {'SUCCESS' if result['success'] else 'FAILED'}")
    print(f"Attempts: {result['attempts']}")
    if result['server_used']:
        print(f"Server used: {result['server_used']}")
    if not result['success']:
        print(f"Errors: {result['errors']}")
    
    # Save delivery report
    report_file = email_system.save_delivery_report()
    print(f"Delivery report saved to: {report_file}")
    
    return result

if __name__ == "__main__":
    main()