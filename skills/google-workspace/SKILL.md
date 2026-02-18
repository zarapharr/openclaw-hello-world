---
name: google-workspace
description: Complete Google Workspace integration for Gmail, Calendar, and Drive operations. Read emails, manage calendar events, access Drive files, and perform workspace automation. Use when you need to interact with Google Workspace services, check emails, manage calendar, or access Google Drive files programmatically.
---

# Google Workspace Integration

Complete Google Workspace integration providing access to Gmail, Google Calendar, and Google Drive with full CRUD operations, automation capabilities, and intelligent search features.

## Features

- **Gmail Operations**: Read, send, search, label, and manage emails
- **Calendar Management**: Create, update, delete, and search calendar events
- **Drive Integration**: Upload, download, search, and manage Drive files
- **Batch Operations**: Process multiple emails/events/files efficiently
- **Smart Search**: Advanced search with filters and metadata
- **Automation**: Automated workflows and notifications
- **Token Management**: Automatic token refresh and session handling

## Quick Setup

Run the setup script to configure OAuth:
```bash
python3 setup_google_workspace.py
```

## Basic Usage

### Gmail Operations
```python
# Read latest emails
gmail = GoogleWorkspace().gmail
emails = gmail.get_emails(max_results=10)

# Send email
gmail.send_email(
    to="recipient@example.com",
    subject="Test Email",
    body="Hello from OpenClaw!",
    attachments=["file.pdf"]
)

# Search emails
results = gmail.search_emails("from:boss@company.com subject:urgent")
```

### Calendar Operations
```python
calendar = GoogleWorkspace().calendar

# Create event
event = calendar.create_event(
    title="Farm Planning Meeting",
    start_time="2024-02-20T10:00:00",
    end_time="2024-02-20T11:00:00",
    description="Discuss crop rotation and equipment maintenance"
)

# Get today's events
today_events = calendar.get_events(
    start_date="2024-02-15",
    end_date="2024-02-15"
)
```

### Drive Operations
```python
drive = GoogleWorkspace().drive

# Upload file
drive.upload_file(
    local_path="/path/to/document.pdf",
    drive_path="/Farm Documents/2024/"
)

# Search files
files = drive.search_files(
    query="farm equipment",
    file_type="pdf"
)
```

## Advanced Features

### Automated Email Processing
```python
workspace = GoogleWorkspace()

# Set up email filters
workspace.gmail.create_filter(
    from_address="alerts@farm-system.com",
    label="Urgent",
    auto_reply="Received, will check shortly."
)

# Process farm alerts
alerts = workspace.gmail.search_emails(
    query="from:alerts@farm-system.com newer_than:1d",
    fields=["subject", "sender", "timestamp"]
)
```

### Calendar Automation
```python
# Auto-schedule based on weather
def schedule_irigation(weather_data):
    if weather_data['rain_probability'] < 20:
        workspace.calendar.create_event(
            title="Irrigation Schedule",
            start_time=weather_data['optimal_time'],
            duration_minutes=120,
            description=f"Irrigation needed - {weather_data['soil_moisture']}% moisture"
        )
```

### Drive Document Management
```python
# Organize farm documents by date
drive.auto_organize(
    source_folder="/Uploads/",
    destination_pattern="/Farm Documents/{year}/{month}/{type}/"
)

# Create shared folders
drive.create_shared_folder(
    name="2024 Crop Plans",
    collaborators=["farmer1@email.com", "manager@email.com"],
    permissions=["edit", "comment"]
)
```

## Configuration

### Environment Variables
```bash
export GOOGLE_CREDENTIALS_PATH="~/.openclaw/google_credentials.json"
export GOOGLE_TOKEN_PATH="~/.openclaw/google_token.json"
export GOOGLE_WORKSPACE_CACHE_TTL="3600"
```

### Configuration File
Create `~/.openclaw/google_workspace_config.json`:
```json
{
  "cache_enabled": true,
  "cache_ttl": 3600,
  "batch_size": 50,
  "retry_attempts": 3,
  "rate_limit": {
    "requests_per_minute": 100,
    "burst_capacity": 20
  },
  "notifications": {
    "email_alerts": true,
    "calendar_reminders": true
  }
}
```

## Security Features

- **Token Encryption**: OAuth tokens are encrypted at rest
- **Scope Validation**: Only requested scopes are accessed
- **Rate Limiting**: Built-in rate limiting to prevent API abuse
- **Audit Logging**: All operations are logged for security monitoring
- **Permission Checks**: Validates user permissions before operations

## Error Handling

```python
from google_workspace import GoogleWorkspace, GoogleWorkspaceError

try:
    workspace = GoogleWorkspace()
    emails = workspace.gmail.get_emails(max_results=100)
except GoogleWorkspaceError as e:
    if e.error_code == "RATE_LIMIT_EXCEEDED":
        print("Rate limit exceeded, waiting...")
        time.sleep(60)
    elif e.error_code == "INVALID_CREDENTIALS":
        print("Need to re-authorize")
        workspace.reauthorize()
```

## Performance Optimization

### Batch Operations
```python
# Efficient batch email processing
workspace.gmail.batch_process(
    query="is:unread",
    batch_size=50,
    processor=lambda email: process_farm_alert(email)
)

# Bulk calendar operations
events = [
    {"title": "Irrigation 1", "start": "2024-02-20T08:00:00"},
    {"title": "Irrigation 2", "start": "2024-02-20T10:00:00"}
]
workspace.calendar.batch_create_events(events)
```

### Caching Strategy
```python
# Enable intelligent caching
workspace = GoogleWorkspace(
    cache_enabled=True,
    cache_ttl=3600,
    smart_cache=True
)

# Pre-cache frequently accessed data
workspace.gmail.cache_search_results("from:farm-alerts@company.com")
workspace.calendar.cache_upcoming_events(days=7)
```

## Integration Examples

### Farm Management Dashboard
```python
class FarmDashboard:
    def __init__(self):
        self.workspace = GoogleWorkspace()
    
    def get_daily_summary(self):
        return {
            "emails": self.workspace.gmail.get_unread_count(),
            "events": len(self.workspace.calendar.get_today_events()),
            "drive_files": self.workspace.drive.get_recent_files(days=1),
            "weather_alerts": self.workspace.gmail.search_emails("weather alert")
        }
    
    def create_weekly_report(self):
        """Generate comprehensive weekly farm report"""
        report = {
            "calendar_summary": self.workspace.calendar.get_weekly_summary(),
            "email_activity": self.workspace.gmail.get_weekly_stats(),
            "drive_usage": self.workspace.drive.get_storage_stats(),
            "upcoming_tasks": self.workspace.calendar.get_upcoming_tasks(days=7)
        }
        return report
```

### Automated Workflow
```python
# Morning routine automation
def morning_routine():
    workspace = GoogleWorkspace()
    
    # Check overnight emails
    overnight_emails = workspace.gmail.get_emails(
        query="newer_than:1d is:unread",
        max_results=20
    )
    
    # Process farm alerts
    farm_alerts = [email for email in overnight_emails if "farm" in email.subject.lower()]
    for alert in farm_alerts:
        process_farm_alert(alert)
    
    # Check today's calendar
    today_events = workspace.calendar.get_events(
        start_date=datetime.now(),
        end_date=datetime.now() + timedelta(days=1)
    )
    
    # Create daily task list
    tasks = create_task_list(today_events, overnight_emails)
    
    # Save to Drive
    workspace.drive.upload_json(
        data={"tasks": tasks, "alerts": farm_alerts},
        path=f"/Daily Reports/{datetime.now().strftime('%Y-%m-%d')}_tasks.json"
    )
```

## Troubleshooting

### Common Issues

**Authentication Problems:**
```bash
# Re-authorize if tokens expire
python3 ~/.openclaw/google_auth.py

# Check token status
python3 ~/.openclaw/test_google_workspace.py
```

**Rate Limiting:**
```python
# Implement exponential backoff
workspace = GoogleWorkspace(
    retry_policy="exponential",
    max_retries=5,
    base_delay=1.0
)
```

**API Errors:**
```python
# Enable debug logging
import logging
logging.getLogger('google_workspace').setLevel(logging.DEBUG)

# Check API quotas
quota_info = workspace.get_quota_info()
print(f"Gmail quota: {quota_info['gmail']}")
print(f"Calendar quota: {quota_info['calendar']}")
print(f"Drive quota: {quota_info['drive']}")
```

## CLI Usage

```bash
# Check Gmail
openclaw google-workspace gmail --unread --limit 10

# Search calendar
openclaw google-workspace calendar --search "farm meeting" --date 2024-02-20

# Upload to Drive
openclaw google-workspace drive upload --file report.pdf --folder "/Farm Reports/"

# Get daily summary
openclaw google-workspace summary --today
```

## Best Practices

1. **Token Management**: Keep tokens secure and refresh regularly
2. **Error Handling**: Implement proper error handling and retry logic
3. **Rate Limiting**: Respect API quotas and implement rate limiting
4. **Caching**: Use intelligent caching to reduce API calls
5. **Security**: Never expose credentials in logs or error messages
6. **Monitoring**: Set up monitoring for API usage and errors
7. **Backup**: Regularly backup important data from Google Workspace

## Performance Metrics

- **Response Time**: < 2 seconds for basic operations
- **Throughput**: 100+ operations per minute
- **Cache Hit Rate**: > 80% for frequently accessed data
- **Error Rate**: < 1% for production operations
- **Token Refresh**: Automatic with 5-minute buffer

This integration provides enterprise-grade Google Workspace functionality specifically optimized for agricultural operations and business management.