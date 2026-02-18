# BodyPulse Morning Brief Deployment Guide

## Prerequisites

### System Requirements
- Linux/Unix environment (Ubuntu 20.04+ recommended)
- Python 3.8+ or Bash shell
- 2GB+ available RAM
- 10GB+ storage for historical data
- Internet connectivity for API access

### Required Software Packages
```bash
# Install system dependencies
sudo apt-get update
sudo apt-get install -y \
    curl \
    xmlstarlet \
    jq \
    python3-pip \
    cron \
    sendmail \
    git

# Install Python packages
pip3 install \
    feedparser \
    requests \
    beautifulsoup4 \
    python-dateutil \
    pytz \
    markdown \
    jinja2 \
    schedule
```

### API Keys and Credentials
Set up the following API keys as environment variables:

```bash
# Add to ~/.bashrc or ~/.profile
export FDA_API_KEY="your_fda_api_key"
export NEWS_API_KEY="your_news_api_key"
export WEATHER_API_KEY="your_weather_api_key"
export EMAIL_SMTP_SERVER="your_smtp_server"
export EMAIL_SMTP_PORT="587"
export EMAIL_USERNAME="your_email@domain.com"
export EMAIL_PASSWORD="your_email_password"
```

## Installation Steps

### 1. Clone and Setup
```bash
# Create working directory
mkdir -p /opt/bodypulse-brief
cd /opt/bodypulse-brief

# Copy automation scripts
cp bodypulse_brief_generator.sh .
cp bodypulse_brief_config.ini .
chmod +x bodypulse_brief_generator.sh

# Create necessary directories
mkdir -p {logs,output,config,historical}
```

### 2. Configuration
```bash
# Edit configuration file
nano bodypulse_brief_config.ini

# Update settings:
# - API endpoints and keys
# - Recipient email addresses
# - Geographic coordinates for weather
# - Business-specific keywords and filters
```

### 3. Test Run
```bash
# Test the basic functionality
./bodypulse_brief_generator.sh $(date +%Y-%m-%d)

# Check output
ls -la output/
cat output/morning_brief_$(date +%Y-%m-%d).md
```

### 4. Setup Cron Job
```bash
# Edit crontab
crontab -e

# Add daily execution at 6:30 AM
30 6 * * 1-5 /opt/bodypulse-brief/bodypulse_brief_generator.sh >> /opt/bodypulse-brief/logs/cron.log 2>&1

# Test cron job
sudo service cron reload
```

## Advanced Configuration

### Custom Content Sources
Add additional RSS feeds or API endpoints:

```ini
# In bodypulse_brief_config.ini
[custom_sources]
source1_name = Custom Industry News
source1_url = https://example.com/rss.xml
source1_priority = 6
source1_category = industry_news
```

### Business-Specific Filtering
Customize relevance scoring for your specific business:

```python
# Create custom_scoring.py
def calculate_relevance_score(content, business_context):
    """Custom relevance scoring algorithm"""
    score = 0
    
    # BodyPulse-specific keywords
    if 'cardiac monitoring' in content.lower():
        score += 5
    if 'wearable medical device' in content.lower():
        score += 4
    if 'remote patient monitoring' in content.lower():
        score += 3
    if 'FDA clearance' in content.lower():
        score += 6
    
    # Competitor mentions
    competitors = ['apple watch', 'fitbit', 'garmin', 'biobeat']
    for competitor in competitors:
        if competitor in content.lower():
            score += 2
    
    return min(score, 10)  # Cap at 10
```

### Integration with Business Systems

#### CRM Integration
```python
# Connect to Salesforce or other CRM
def get_customer_insights():
    """Fetch customer feedback and market insights"""
    # Implementation depends on your CRM system
    pass
```

#### Financial Systems
```python
# Connect to financial data
def get_market_performance():
    """Fetch stock performance and financial metrics"""
    # Integration with Bloomberg, Yahoo Finance, etc.
    pass
```

## Monitoring and Maintenance

### Log Analysis
```bash
# Daily log review
tail -f /opt/bodypulse-brief/logs/cron.log

# Weekly performance report
grep "successfully" /opt/bodypulse-brief/logs/cron.log | wc -l
grep "Error" /opt/bodypulse-brief/logs/cron.log | wc -l
```

### Health Checks
```bash
# Create health check script
cat > /opt/bodypulse-brief/health_check.sh << 'EOF'
#!/bin/bash
echo "BodyPulse Brief System Health Check - $(date)"
echo "==========================================="

# Check if cron job is running
if pgrep -f "bodypulse_brief_generator" > /dev/null; then
    echo "✓ Brief generation job is running"
else
    echo "✗ Brief generation job is not running"
fi

# Check disk space
df -h /opt/bodypulse-brief | tail -1

# Check recent output
ls -la /opt/bodypulse-brief/output/ | tail -5

# Check API connectivity
curl -s "https://api.openweathermap.org/data/2.5/weather?q=London&appid=${WEATHER_API_KEY}" > /dev/null && echo "✓ Weather API reachable" || echo "✗ Weather API unreachable"
EOF

chmod +x /opt/bodypulse-brief/health_check.sh
```

### Backup Strategy
```bash
# Daily backup of configuration and historical data
rsync -av /opt/bodypulse-brief/ /backup/bodypulse-brief/$(date +%Y%m%d)/

# Weekly cleanup of old files
find /opt/bodypulse-brief/logs/ -name "*.log" -mtime +30 -delete
find /opt/bodypulse-brief/output/ -name "*.md" -mtime +90 -delete
```

## Troubleshooting

### Common Issues

#### RSS Feed Failures
```bash
# Test RSS feed connectivity
curl -I https://www.fda.gov/medical-devices/medical-device-recalls/rss.xml

# Check XML parsing
xmlstarlet val https://www.fda.gov/medical-devices/medical-device-recalls/rss.xml
```

#### API Rate Limiting
```bash
# Monitor API usage
grep "API" /opt/bodypulse-brief/logs/generation_log_*.txt | tail -20

# Implement rate limiting in scripts
sleep 1  # Add delays between API calls
```

#### Email Delivery Issues
```bash
# Test email configuration
echo "Test message" | sendmail -v your-email@domain.com

# Check mail logs
tail -f /var/log/mail.log
```

### Performance Optimization

#### Caching Strategy
```python
# Implement content caching to reduce API calls
import pickle
import os
from datetime import datetime, timedelta

def get_cached_content(cache_key, max_age_minutes=60):
    cache_file = f"/tmp/brief_cache_{cache_key}.pkl"
    if os.path.exists(cache_file):
        with open(cache_file, 'rb') as f:
            cached_data = pickle.load(f)
            if datetime.now() - cached_data['timestamp'] < timedelta(minutes=max_age_minutes):
                return cached_data['content']
    return None

def set_cached_content(cache_key, content):
    cache_file = f"/tmp/brief_cache_{cache_key}.pkl"
    with open(cache_file, 'wb') as f:
        pickle.dump({'content': content, 'timestamp': datetime.now()}, f)
```

#### Parallel Processing
```bash
# Modify script to process feeds in parallel
fetch_rss_feed "${FDA_RECALLS_URL}" "${WORK_DIR}/fda_recalls.txt" 5 &
fetch_rss_feed "${MASSDEVICE_RSS}" "${WORK_DIR}/massdevice_news.txt" 10 &
fetch_rss_feed "${MDDI_RSS}" "${WORK_DIR}/mddi_news.txt" 10 &
wait  # Wait for all background jobs to complete
```

## Security Considerations

### API Key Management
```bash
# Use secure key management
export $(cat /secure/keys/bodypulse_brief.env)

# Rotate keys regularly
echo "0 0 1 * * /opt/bodypulse-brief/rotate_api_keys.sh" | crontab -
```

### Data Privacy
```bash
# Encrypt sensitive output
gpg --encrypt --recipient recipient@domain.com "${OUTPUT_FILE}"

# Secure log files
chmod 600 /opt/bodypulse-brief/logs/*.log
```

### Access Control
```bash
# Limit script execution permissions
chown root:root /opt/bodypulse-brief/bodypulse_brief_generator.sh
chmod 750 /opt/bodypulse-brief/bodypulse_brief_generator.sh

# Restrict configuration file access
chmod 600 /opt/bodypulse-brief/bodypulse_brief_config.ini
```

## Scaling and Expansion

### Multi-tenant Support
```python
# Support multiple business units
def generate_brief_for_business_unit(unit_name, config):
    """Generate customized brief for specific business unit"""
    # Load unit-specific configuration
    # Apply unit-specific filtering
    # Generate targeted content
    pass
```

### Real-time Updates
```python
# Implement webhook support for real-time alerts
from flask import Flask, request

app = Flask(__name__)

@app.route('/webhook/fda-alert', methods=['POST'])
def handle_fda_alert():
    alert_data = request.json
    # Process critical FDA alerts immediately
    # Send emergency notifications
    return 'Alert processed'
```

### Analytics Dashboard
```python
# Create web dashboard for brief analytics
import dash
import dash_core_components as dcc
import dash_html_components as html

app = dash.Dash(__name__)

app.layout = html.Div([
    html.H1('BodyPulse Brief Analytics'),
    dcc.Graph(id='open-rates-chart'),
    dcc.Graph(id='content-engagement-chart'),
    dcc.Graph(id='source-performance-chart')
])
```

## Support and Maintenance

### Regular Maintenance Tasks
```bash
# Create maintenance script
cat > /opt/bodypulse-brief/maintenance.sh << 'EOF'
#!/bin/bash
echo "Monthly Maintenance - $(date)"

# Update dependencies
pip3 install --upgrade feedparser requests beautifulsoup4

# Clean up old files
find /opt/bodypulse-brief/logs/ -name "*.log" -mtime +30 -delete
find /tmp/ -name "brief_cache_*" -mtime +7 -delete

# Check for script updates
git pull origin main 2>/dev/null || echo "No git repository configured"

# Update API keys if needed
/opt/bodypulse-brief/update_api_keys.sh

# Run comprehensive test
/opt/bodypulse-brief/test_comprehensive.sh
EOF

chmod +x /opt/bodypulse-brief/maintenance.sh

# Schedule monthly maintenance
0 2 1 * * /opt/bodypulse-brief/maintenance.sh
```

### Documentation Updates
- Keep configuration documentation current
- Update API endpoint documentation as sources change
- Maintain troubleshooting guides based on common issues
- Document any customizations or business-specific modifications

This deployment guide provides a complete framework for implementing the BodyPulse Morning Brief system with robust automation, monitoring, and maintenance capabilities.