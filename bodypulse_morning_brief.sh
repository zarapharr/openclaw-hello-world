#!/bin/bash
# BodyPulse Health Tech Morning Brief Generator
# Primary focus: Health technology business management
# Secondary: Cedar Ridge Farm & Cedar Ridge Sourdough operations

# Set working directory
WORKSPACE="/home/epharr/.openclaw/workspace"
cd "$WORKSPACE"

# Create logs directory if it doesn't exist
mkdir -p logs

# Log start time
echo "$(date '+%Y-%m-%d %H:%M:%S') - Starting BodyPulse Health Tech Morning Brief" >> logs/bodypulse_brief.log

# Run the comprehensive health tech brief generator
python3 bodypulse_morning_brief_complete.py >> logs/bodypulse_brief.log 2>&1

# Check if the script ran successfully
if [ $? -eq 0 ]; then
    echo "$(date '+%Y-%m-%d %H:%M:%S') - BodyPulse brief generated successfully" >> logs/bodypulse_brief.log
else
    echo "$(date '+%Y-%m-%d %H:%M:%S') - ERROR: BodyPulse brief generation failed" >> logs/bodypulse_brief.log
    # Send error notification (placeholder)
    # openclaw message send --channel telegram --target 6036996653 --message "🚨 BodyPulse morning brief generation failed"
fi

# Clean up old log files (keep last 30 days)
find logs -name "bodypulse_brief_*.log" -mtime +30 -delete 2>/dev/null

# Clean up old brief files (keep last 7 days)
find logs -name "bodypulse_brief_*.html" -mtime +7 -delete 2>/dev/null

echo "$(date '+%Y-%m-%d %H:%M:%S') - BodyPulse Health Tech Morning Brief process completed" >> logs/bodypulse_brief.log