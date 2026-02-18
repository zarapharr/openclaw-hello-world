#!/usr/bin/env python3
"""
Optimized Newsletter Delivery Script
Based on diagnostic findings to improve Gmail deliverability
"""

import os
import json
from datetime import datetime
from agentmail import AgentMail

def send_optimized_newsletter(recipient="wirelesseric1@gmail.com", test_mode=False):
    """Send newsletter with optimized settings for better Gmail delivery"""
    
    api_key = os.getenv('AGENTMAIL_API_KEY')
    if not api_key:
        print("❌ AGENTMAIL_API_KEY not found")
        return False
    
    client = AgentMail(api_key=api_key)
    
    # Use optimized sender inbox (create if needed)
    try:
        sender_inbox = "eric-updates@agentmail.to"
        
        # Try to get existing inbox
        try:
            inbox_info = client.inboxes.get(inbox_id=sender_inbox)
            print(f"✅ Using optimized sender: {sender_inbox}")
        except:
            # Create optimized inbox if it doesn't exist
            print(f"🔧 Creating optimized sender inbox...")
            inbox_request = {
                "username": "eric-updates",
                "display_name": "Eric Business Updates", 
                "client_id": "business-updates-optimized"
            }
            
            new_inbox = client.inboxes.create(request=inbox_request)
            sender_inbox = new_inbox.inbox_id
            print(f"✅ Created optimized sender: {sender_inbox}")
    
    except Exception as e:
        print(f"⚠️  Fallback to original sender: {e}")
        sender_inbox = "eric-newsletter@agentmail.to"
    
    # Optimized subject line (no emojis, shorter, business-focused)
    if test_mode:
        subject = f"Newsletter Test - {datetime.now().strftime('%B %d, %Y')}"
    else:
        subject = f"Daily Business Brief - {datetime.now().strftime('%B %d, %Y')}"
    
    # Optimized content (plain text focused, less promotional language)
    text_content = f"""Daily Business Brief - {datetime.now().strftime('%B %d, %Y')}

Good morning,

Here's your daily business intelligence update:

BUSINESS INTELLIGENCE
• AI Market Update: Latest developments in health tech AI
• Competitive Analysis: New market entrants and positioning
• Revenue Opportunities: Data licensing and partnership potential

OPERATIONS UPDATE
• Cedar Ridge Farm: Weather and operational status
• BodyPulse Metrics: User engagement and retention data
• OpenClaw Development: Platform updates and client acquisition

ACTION ITEMS
• Review competitive positioning analysis
• Evaluate new partnership opportunities
• Monitor weekly performance metrics

This brief is optimized for reliable delivery. If you're not receiving these emails consistently, please check your spam folder or reply to let us know.

Sent: {datetime.now().strftime('%Y-%m-%d %H:%M:%S CST')}
From: {sender_inbox}
Test ID: OPT-{datetime.now().strftime('%Y%m%d-%H%M%S')}

---
To ensure delivery:
- Add {sender_inbox} to your contacts
- Mark as "Not spam" if it appears in spam folder
- Reply to confirm receipt
"""

    # Minimal HTML version (less likely to trigger filters)
    html_content = f"""<html>
<head>
    <meta charset="UTF-8">
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background: #f8f9fa; padding: 20px; text-align: center; margin-bottom: 20px; }}
        .section {{ margin: 20px 0; }}
        .footer {{ font-size: 12px; color: #666; text-align: center; margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee; }}
    </style>
</head>
<body>
    <div class="header">
        <h2>Daily Business Brief</h2>
        <p>{datetime.now().strftime('%B %d, %Y')}</p>
    </div>
    
    <div class="section">
        <h3>Business Intelligence</h3>
        <ul>
            <li>AI Market Update: Latest developments in health tech AI</li>
            <li>Competitive Analysis: New market entrants and positioning</li>
            <li>Revenue Opportunities: Data licensing and partnership potential</li>
        </ul>
    </div>
    
    <div class="section">
        <h3>Operations Update</h3>
        <ul>
            <li>Cedar Ridge Farm: Weather and operational status</li>
            <li>BodyPulse Metrics: User engagement and retention data</li>
            <li>OpenClaw Development: Platform updates and client acquisition</li>
        </ul>
    </div>
    
    <div class="section">
        <h3>Action Items</h3>
        <ul>
            <li>Review competitive positioning analysis</li>
            <li>Evaluate new partnership opportunities</li>
            <li>Monitor weekly performance metrics</li>
        </ul>
    </div>
    
    <div class="footer">
        <p><strong>Delivery Optimization:</strong> This email is optimized for reliable delivery.</p>
        <p>Sent: {datetime.now().strftime('%Y-%m-%d %H:%M:%S CST')} | From: {sender_inbox}</p>
        <p>Test ID: OPT-{datetime.now().strftime('%Y%m%d-%H%M%S')}</p>
        <p><strong>Ensure delivery:</strong> Add {sender_inbox} to your contacts and mark as "Not spam" if needed.</p>
    </div>
</body>
</html>"""

    try:
        print(f"🚀 Sending optimized newsletter to {recipient}...")
        
        response = client.inboxes.messages.send(
            inbox_id=sender_inbox,
            to=[recipient],
            subject=subject,
            text=text_content,
            html=html_content,
            reply_to=sender_inbox,
            headers={
                "X-Priority": "1",
                "X-Newsletter-Type": "Business Brief",
                "X-Delivery-Test": f"OPT-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
            }
        )
        
        print(f"✅ Optimized newsletter sent successfully!")
        print(f"📧 Message ID: {response.message_id}")
        print(f"📨 From: {sender_inbox}")
        print(f"🎯 To: {recipient}")
        print(f"📅 Sent: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🧪 Test ID: OPT-{datetime.now().strftime('%Y%m%d-%H%M%S')}")
        
        # Save delivery log
        delivery_log = {
            "timestamp": datetime.now().isoformat(),
            "message_id": response.message_id,
            "sender": sender_inbox,
            "recipient": recipient,
            "subject": subject,
            "optimization_version": "2.0",
            "test_id": f"OPT-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        }
        
        log_file = f"delivery_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(log_file, 'w') as f:
            json.dump(delivery_log, f, indent=2)
        
        print(f"📝 Delivery log saved: {log_file}")
        
        return True
        
    except Exception as e:
        print(f"❌ Optimized newsletter failed: {e}")
        return False

def main():
    """Main function for command-line usage"""
    import sys
    
    recipient = sys.argv[1] if len(sys.argv) > 1 else "wirelesseric1@gmail.com"
    test_mode = "--test" in sys.argv
    
    success = send_optimized_newsletter(recipient=recipient, test_mode=test_mode)
    
    if success:
        print(f"\n🎉 Newsletter delivery completed successfully!")
        print(f"📧 Check {recipient} inbox in the next few minutes.")
        if test_mode:
            print(f"🧪 Test mode enabled - look for test ID in subject line")
    else:
        print(f"\n💥 Newsletter delivery failed")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())