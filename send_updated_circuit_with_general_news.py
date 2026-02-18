#!/usr/bin/env python3
"""
THE DAILY CIRCUIT Newsletter - Updated with General News Section
Sends the updated newsletter with new General News section for review
"""

import os
from datetime import datetime
from agentmail import AgentMail

def send_updated_daily_circuit():
    """Send THE DAILY CIRCUIT with new General News section"""
    
    api_key = os.getenv('AGENTMAIL_API_KEY')
    if not api_key:
        print("❌ AGENTMAIL_API_KEY not found in environment")
        return False
    
    try:
        # Read the updated newsletter content
        with open('/home/epharr/.openclaw/workspace/THE_DAILY_CIRCUIT_with_General_News.md', 'r') as f:
            newsletter_content = f.read()
        
        # Initialize AgentMail client
        client = AgentMail(api_key=api_key)
        
        # Send newsletter
        response = client.inboxes.messages.send(
            inbox_id='zara1@agentmail.to',
            to=['wirelesseric1@gmail.com'],
            subject='REVIEW REQUEST: THE DAILY CIRCUIT - Updated with General News Section | Feb 15, 2026',
            text=newsletter_content
        )
        
        print(f"✅ Updated THE DAILY CIRCUIT newsletter sent successfully!")
        print(f"   Message ID: {response.message_id}")
        print(f"   Thread ID: {response.thread_id}")
        return True
        
    except Exception as e:
        print(f"❌ Error sending newsletter: {e}")
        return False

if __name__ == "__main__":
    print("=" * 70)
    print("THE DAILY CIRCUIT - GENERAL NEWS SECTION UPDATE")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S %Z')}")
    print(f"Recipient: wirelesseric1@gmail.com (for review)")
    print(f"Delivery System: AgentMail API")
    print("=" * 70)
    print("\n📧 SENDING UPDATED NEWSLETTER WITH NEW GENERAL NEWS SECTION...")
    print("\n📋 NEW SECTION INCLUDES:")
    print("   • Top national stories from verified sources")
    print("   • AI & Technology developments with business impact")
    print("   • Health & Fitness advancements analysis")
    print("   • Positioned after 'Today's Tasks & Improvements'")
    print("   • Consistent professional, grounded tone")
    
    success = send_updated_daily_circuit()
    
    if success:
        print("\n🎯 MISSION ACCOMPLISHED!")
        print("📧 Updated newsletter delivered for review")
        print("📊 Delivery confirmation: CONFIRMED")
        print("🎯 New General News section added successfully")
        print("\n✨ THE DAILY CIRCUIT updated with comprehensive news coverage")
    else:
        print("\n⚠️  Delivery failed - system requires attention")