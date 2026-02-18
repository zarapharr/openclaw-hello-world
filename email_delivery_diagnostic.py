#!/usr/bin/env python3
"""
Email Delivery Diagnostic Tool
Comprehensive analysis of why emails from eric-newsletter@agentmail.to 
are not reaching wirelesseric1@gmail.com despite successful API responses.
"""

import os
import json
from datetime import datetime
from agentmail import AgentMail

def diagnose_email_delivery():
    """Run comprehensive email delivery diagnostics"""
    
    print("🔍 EMAIL DELIVERY DIAGNOSTICS")
    print("=" * 50)
    
    # Initialize client
    api_key = os.getenv('AGENTMAIL_API_KEY')
    if not api_key:
        print("❌ AGENTMAIL_API_KEY not found")
        return False
    
    client = AgentMail(api_key=api_key)
    
    diagnostics = {
        "timestamp": datetime.now().isoformat(),
        "api_key_valid": True,
        "issues_found": [],
        "recommendations": [],
        "test_results": {}
    }
    
    # 1. Check API connectivity and inboxes
    print("1️⃣  API Connectivity Test")
    try:
        inboxes = client.inboxes.list()
        print(f"   ✅ API connected successfully")
        print(f"   📧 Found {len(inboxes.inboxes)} inboxes")
        
        for inbox in inboxes.inboxes:
            print(f"      - {inbox.inbox_id} ({inbox.display_name})")
            
    except Exception as e:
        print(f"   ❌ API connection failed: {e}")
        diagnostics["issues_found"].append(f"API connection error: {e}")
        return diagnostics
    
    # 2. Check sender inbox configuration
    print("\n2️⃣  Sender Inbox Analysis")
    try:
        sender_inbox = client.inboxes.get(inbox_id='eric-newsletter@agentmail.to')
        print(f"   ✅ Sender inbox exists: {sender_inbox.inbox_id}")
        print(f"   📝 Display name: {sender_inbox.display_name}")
        print(f"   🆔 Client ID: {sender_inbox.client_id}")
        print(f"   📅 Created: {sender_inbox.created_at}")
        
        # Check domain
        domain = sender_inbox.inbox_id.split("@")[1] if "@" in sender_inbox.inbox_id else "unknown"
        print(f"   🌐 Domain: {domain}")
        
        # New domain might have reputation issues
        if domain == "agentmail.to":
            print(f"   ⚠️  Using shared domain - potential reputation issues")
            diagnostics["issues_found"].append("Using shared domain (agentmail.to) - may have reputation issues")
            diagnostics["recommendations"].append("Consider using custom domain for better deliverability")
            
    except Exception as e:
        print(f"   ❌ Sender inbox error: {e}")
        diagnostics["issues_found"].append(f"Sender inbox error: {e}")
    
    # 3. Check recent message history
    print("\n3️⃣  Message History Analysis")
    try:
        messages = client.inboxes.messages.list(inbox_id='eric-newsletter@agentmail.to')
        print(f"   📊 Total messages sent: {len(messages.messages)}")
        
        if messages.messages:
            latest = messages.messages[0]
            print(f"   🕐 Latest message: {latest.created_at}")
            print(f"   📨 Subject: {latest.subject}")
            print(f"   👥 Recipient: {latest.to}")
            print(f"   🆔 Message ID: {latest.message_id}")
            
            # Check delivery service
            if 'amazonses' in str(latest.message_id):
                print(f"   📮 Delivery via: Amazon SES")
                diagnostics["test_results"]["delivery_service"] = "Amazon SES"
            
            # Check if recipient is consistent
            if 'wirelesseric1@gmail.com' not in str(latest.to):
                print(f"   ⚠️  Recipient mismatch detected")
                diagnostics["issues_found"].append("Recipient address may have typos or variations")
                
        else:
            print(f"   ❌ No messages found in sender inbox")
            diagnostics["issues_found"].append("No messages in sender inbox history")
            
    except Exception as e:
        print(f"   ❌ Message history error: {e}")
        diagnostics["issues_found"].append(f"Message history error: {e}")
    
    # 4. Content analysis
    print("\n4️⃣  Content Analysis")
    try:
        if messages.messages:
            latest = messages.messages[0]
            
            # Check subject line for spam triggers
            subject = latest.subject
            spam_indicators = []
            
            if "🚀" in subject or "💰" in subject or "🎯" in subject:
                spam_indicators.append("Excessive emojis")
            
            if len(subject) > 50:
                spam_indicators.append("Subject too long")
                
            if "FREE" in subject.upper() or "WIN" in subject.upper() or "MONEY" in subject.upper():
                spam_indicators.append("Spam trigger words")
            
            if spam_indicators:
                print(f"   ⚠️  Potential spam indicators: {', '.join(spam_indicators)}")
                diagnostics["issues_found"].extend(spam_indicators)
            else:
                print(f"   ✅ Subject line looks clean")
                
    except Exception as e:
        print(f"   ❌ Content analysis error: {e}")
    
    # 5. Deliver a test email with tracking
    print("\n5️⃣  Live Delivery Test")
    try:
        test_subject = "DELIVERY TEST - Please Confirm Receipt (Diagnostic)"
        test_content = f"""
This is a diagnostic test email to verify delivery to wirelesseric1@gmail.com.

Please confirm receipt by replying with:
1. Time received
2. Folder it appeared in (inbox/spam/promotions)
3. Any delivery notices

Test ID: DIAG-{datetime.now().strftime('%Y%m%d-%H%M%S')}
Sent: {datetime.now().strftime('%Y-%m-%d %H:%M:%S CST')}
From: eric-newsletter@agentmail.to
Purpose: Delivery diagnostics

This test will help identify why previous emails may not be reaching you.
"""
        
        response = client.inboxes.messages.send(
            inbox_id='eric-newsletter@agentmail.to',
            to=['wirelesseric1@gmail.com'],
            subject=test_subject,
            text=test_content
        )
        
        print(f"   ✅ Test email sent successfully")
        print(f"   🆔 Test message ID: {response.message_id}")
        print(f"   ⏰ Test ID: DIAG-{datetime.now().strftime('%Y%m%d-%H%M%S')}")
        
        diagnostics["test_results"]["test_sent"] = True
        diagnostics["test_results"]["test_message_id"] = response.message_id
        
    except Exception as e:
        print(f"   ❌ Test email failed: {e}")
        diagnostics["test_results"]["test_sent"] = False
        diagnostics["issues_found"].append(f"Test email failed: {e}")
    
    # 6. Generate recommendations
    print("\n6️⃣  Recommendations")
    
    if not diagnostics["issues_found"]:
        print("   ✅ No obvious issues detected")
        print("   📋 Basic deliverability checklist:")
        print("      - Check Gmail spam/promotions folders")
        print("      - Verify email filters aren't blocking sender")
        print("      - Test with different subject lines")
        diagnostics["recommendations"].extend([
            "Check Gmail spam/promotions folders",
            "Verify email filters aren't blocking sender",
            "Test with different subject lines"
        ])
    else:
        print(f"   ⚠️  Found {len(diagnostics['issues_found'])} potential issues:")
        for issue in diagnostics["issues_found"]:
            print(f"      - {issue}")
        
        print(f"\n   🔧 Recommended fixes:")
        for rec in diagnostics["recommendations"]:
            print(f"      - {rec}")
    
    # Save diagnostic report
    report_file = f"email_diagnostics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w') as f:
        json.dump(diagnostics, f, indent=2, default=str)
    
    print(f"\n📋 Full diagnostic report saved to: {report_file}")
    
    return diagnostics

if __name__ == "__main__":
    result = diagnose_email_delivery()
    
    print("\n" + "=" * 50)
    print("📋 DIAGNOSTIC SUMMARY")
    print("=" * 50)
    
    if result.get("issues_found"):
        print(f"⚠️  Issues found: {len(result['issues_found'])}")
        for issue in result["issues_found"]:
            print(f"   - {issue}")
        print(f"\n🔧 Recommendations: {len(result['recommendations'])}")
        for rec in result["recommendations"]:
            print(f"   - {rec}")
    else:
        print("✅ No major issues detected")
        print("📧 Check recipient's spam/promotions folders")
    
    print(f"\n🧪 Test email sent: {result.get('test_results', {}).get('test_sent', False)}")
    if result.get('test_results', {}).get('test_message_id'):
        print(f"   Message ID: {result['test_results']['test_message_id']}")
    
    print("\n✅ Diagnostics complete")