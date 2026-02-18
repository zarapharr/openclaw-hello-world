#!/bin/bash
# THE DAILY CIRCUIT - Daily 6:30 AM Automation Script
# For Eric's daily newsletter delivery

echo "🌅 THE DAILY CIRCUIT - Daily Automation Starting at 6:30 AM CST"

# Set working directory
cd /home/epharr/.openclaw/workspace

# Generate today's newsletter
echo "Generating newsletter..."
cd /home/epharr/.openclaw/workspace/openclaw/daily-circuit && ./production.sh

# Check if newsletter was generated successfully
NEWSLETTER_FILE="/tmp/openclaw_daily_circuit/newsletter_$(date +%Y%m%d)_full.html"
if [ -f "$NEWSLETTER_FILE" ]; then
    echo "✅ Newsletter generated: $(wc -c < "$NEWSLETTER_FILE") bytes"
    
    # Send notification that newsletter is ready
    echo "📧 Newsletter ready for delivery validation"
    echo "File: $NEWSLETTER_FILE"
    echo "Date: $(date)"
    echo "Status: Ready for email delivery"
else
    echo "❌ Newsletter generation failed"
    exit 1
fi

echo "🎯 Daily automation complete - newsletter ready for validation!"