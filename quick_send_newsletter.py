#!/usr/bin/env python3
"""
Quick script to send THE DAILY CIRCUIT newsletter
Usage: python quick_send_newsletter.py [recipient_email]
"""

import sys
import os
from datetime import datetime

def main():
    # Default recipient
    recipient = "wirelesseric1@gmail.com"
    
    # Check if custom recipient provided
    if len(sys.argv) > 1:
        recipient = sys.argv[1]
    
    print(f"🚀 Sending THE DAILY CIRCUIT to {recipient}...")
    
    # Run the main newsletter script
    os.system("source venv/bin/activate && python send_daily_circuit_newsletter.py")
    
    print(f"✅ Newsletter delivery completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()