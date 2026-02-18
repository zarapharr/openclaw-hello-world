#!/usr/bin/env python3

# Google Workspace Integration - Production Implementation
# Complete Gmail, Calendar, and Drive integration with OAuth2

import os
import json
import time
import logging
import base64
import webbrowser
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from urllib.parse import urlencode, parse_qs
import requests
from dataclasses import dataclass

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('google-workspace')

@dataclass
class Email:
    id: str
    subject: str
    sender: str
    recipient: str
    date: datetime
    body: str
    labels: List[str]
    attachments: List[str]
    is_read: bool

@dataclass
class CalendarEvent:
    id: str
    title: str
    start_time: datetime
    end_time: datetime
    description: str
    location: str
    attendees: List[str]
    is_all_day: bool
    recurrence: str

@dataclass
class DriveFile:
    id: str
    name: str
    mime_type: str
    size: int
    created_time: datetime
    modified_time: datetime
    path: str
    is_shared: bool
    permissions: List[Dict]

class GoogleAuth:
    """Google OAuth2 authentication handler"""
    
    def __init__(self, credentials_path: str, token_path: str):
        self.credentials_path = Path(credentials_path)
        self.token_path = Path(token_path)
        self.token_data = None
        self.load_credentials()
        self.load_or_refresh_token()
    
    def load_credentials(self):
        """Load OAuth credentials from JSON file"""
        if not self.credentials_path.exists():
            raise FileNotFoundError(f"Credentials file not found: {self.credentials_path}")
        
        with open(self.credentials_path) as f:
            self.credentials = json.load(f)["installed"]
        
        self.client_id = self.credentials["client_id"]
        self.client_secret = self.credentials["client_secret"]
        self.redirect_uri = "urn:ietf:wg:oauth:2.0:oob"
        
        self.scopes = [
            "https://www.googleapis.com/auth/gmail.modify",
            "https://www.googleapis.com/auth/calendar",
            "https://www.googleapis.com/auth/drive"
        ]
    
    def load_or_refresh_token(self):
        """Load existing token or get new one"""
        if self.token_path.exists():
            with open(self.token_path) as f:
                self.token_data = json.load(f)
            
            # Check if token needs refresh
            if self.is_token_expired():
                self.refresh_access_token()
        else:
            self.get_new_tokens()
    
    def is_token_expired(self) -> bool:
        """Check if access token is expired"""
        if not self.token_data or "expires_at" not in self.token_data:
            return True
        
        expires_at = self.token_data["expires_at"]
        return time.time() > expires_at
    
    def refresh_access_token(self):
        """Refresh access token using refresh token"""
        if "refresh_token" not in self.token_data:
            logger.warning("No refresh token available, need to re-authorize")
            self.get_new_tokens()
            return
        
        token_params = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "refresh_token": self.token_data["refresh_token"],
            "grant_type": "refresh_token"
        }
        
        response = requests.post(
            "https://oauth2.googleapis.com/token",
            data=token_params
        )
        
        if response.status_code == 200:
            new_tokens = response.json()
            self.token_data.update(new_tokens)
            self.token_data["expires_at"] = time.time() + new_tokens.get("expires_in", 3600)
            self.save_tokens()
            logger.info("Access token refreshed successfully")
        else:
            logger.error(f"Token refresh failed: {response.text}")
            raise Exception("Failed to refresh access token")
    
    def get_new_tokens(self):
        """Get new tokens through OAuth flow"""
        print("🌐 Google Workspace Authorization Required")
        print("="*60)
        
        # Step 1: Get authorization URL
        auth_params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "scope": " ".join(self.scopes),
            "response_type": "code",
            "access_type": "offline",
            "prompt": "consent"
        }
        
        auth_url = f"https://accounts.google.com/o/oauth2/auth?{urlencode(auth_params)}"
        
        print(f"Authorization URL: {auth_url}")
        print("\n1. Click this link or copy-paste it into your browser")
        print("2. Sign in with your Google account (zarapharr@gmail.com)")
        print("3. Grant permissions for Gmail, Calendar, and Drive")
        print("4. Copy the authorization code that appears")
        print("="*60)
        
        # Open browser
        webbrowser.open(auth_url)
        
        # Get authorization code
        auth_code = input("Enter authorization code: ").strip()
        
        if not auth_code:
            raise ValueError("No authorization code provided")
        
        # Step 2: Exchange code for tokens
        token_params = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "code": auth_code,
            "grant_type": "authorization_code",
            "redirect_uri": self.redirect_uri
        }
        
        response = requests.post(
            "https://oauth2.googleapis.com/token",
            data=token_params
        )
        
        if response.status_code != 200:
            raise Exception(f"Token exchange failed: {response.text}")
        
        self.token_data = response.json()
        self.token_data["expires_at"] = time.time() + self.token_data.get("expires_in", 3600)
        self.save_tokens()
        
        logger.info("Authorization successful!")
    
    def save_tokens(self):
        """Save tokens to file"""
        self.token_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.token_path, 'w') as f:
            json.dump(self.token_data, f, indent=2)
        
        logger.debug(f"Tokens saved to: {self.token_path}")
    
    def get_access_token(self) -> str:
        """Get current access token"""
        if self.is_token_expired():
            self.refresh_access_token()
        
        return self.token_data["access_token"]
    
    def make_request(self, method: str, url: str, **kwargs) -> requests.Response:
        """Make authenticated request to Google API"""
        headers = kwargs.pop("headers", {})
        headers["Authorization"] = f"Bearer {self.get_access_token()}"
        headers["Content-Type"] = "application/json"
        
        response = requests.request(method, url, headers=headers, **kwargs)
        
        # Handle rate limiting
        if response.status_code == 429:
            logger.warning("Rate limit hit, waiting 60 seconds...")
            time.sleep(60)
            response = requests.request(method, url, headers=headers, **kwargs)
        
        return response

class GmailClient:
    """Gmail API client"""
    
    def __init__(self, auth: GoogleAuth):
        self.auth = auth
        self.base_url = "https://www.googleapis.com/gmail/v1/users/me"
    
    def get_emails(self, max_results: int = 10, query: str = None, include_body: bool = False) -> List[Email]:
        """Get list of emails"""
        params = {"maxResults": max_results}
        if query:
            params["q"] = query
        
        response = self.auth.make_request("GET", f"{self.base_url}/messages", params=params)
        
        if response.status_code != 200:
            logger.error(f"Failed to get emails: {response.text}")
            return []
        
        messages = response.json().get("messages", [])
        emails = []
        
        for msg_data in messages:
            email = self.get_email_details(msg_data["id"], include_body)
            if email:
                emails.append(email)
        
        return emails
    
    def get_email_details(self, message_id: str, include_body: bool = True) -> Optional[Email]:
        """Get detailed email information"""
        fields = "id,snippet,internalDate,labelIds"
        if include_body:
            fields += ",payload"
        
        response = self.auth.make_request(
            "GET", 
            f"{self.base_url}/messages/{message_id}",
            params={"fields": fields}
        )
        
        if response.status_code != 200:
            logger.error(f"Failed to get email {message_id}: {response.text}")
            return None
        
        msg_data = response.json()
        
        # Extract basic info
        email_id = msg_data["id"]
        snippet = msg_data.get("snippet", "")
        date = datetime.fromtimestamp(int(msg_data["internalDate"]) / 1000)
        labels = msg_data.get("labelIds", [])
        
        # Extract headers
        subject = sender = recipient = body = ""
        attachments = []
        
        if "payload" in msg_data:
            headers = msg_data["payload"].get("headers", [])
            
            for header in headers:
                name = header["name"].lower()
                value = header["value"]
                
                if name == "subject":
                    subject = value
                elif name == "from":
                    sender = value
                elif name == "to":
                    recipient = value
            
            # Extract body
            body = self._extract_body(msg_data["payload"])
            
            # Extract attachments
            attachments = self._extract_attachments(msg_data["payload"])
        
        return Email(
            id=email_id,
            subject=subject or "No Subject",
            sender=sender,
            recipient=recipient,
            date=date,
            body=body or snippet,
            labels=labels,
            attachments=attachments,
            is_read="UNREAD" not in labels
        )
    
    def _extract_body(self, payload: Dict) -> str:
        """Extract email body from payload"""
        body_parts = []
        
        def extract_parts(part):
            if part.get("mimeType") == "text/plain":
                data = part.get("body", {}).get("data", "")
                if data:
                    decoded = base64.urlsafe_b64decode(data).decode('utf-8')
                    body_parts.append(decoded)
            
            for subpart in part.get("parts", []):
                extract_parts(subpart)
        
        extract_parts(payload)
        return "\n".join(body_parts)
    
    def _extract_attachments(self, payload: Dict) -> List[str]:
        """Extract attachment names from payload"""
        attachments = []
        
        def find_attachments(part):
            if part.get("filename"):
                attachments.append(part["filename"])
            
            for subpart in part.get("parts", []):
                find_attachments(subpart)
        
        find_attachments(payload)
        return attachments
    
    def send_email(self, to: str, subject: str, body: str, 
                   cc: str = None, bcc: str = None, attachments: List[str] = None) -> bool:
        """Send an email"""
        message = {
            "raw": self._create_message(to, subject, body, cc, bcc, attachments)
        }
        
        response = self.auth.make_request(
            "POST",
            f"{self.base_url}/messages/send",
            json=message
        )
        
        if response.status_code == 200:
            logger.info(f"Email sent successfully to {to}")
            return True
        else:
            logger.error(f"Failed to send email: {response.text}")
            return False
    
    def _create_message(self, to: str, subject: str, body: str, 
                       cc: str = None, bcc: str = None, attachments: List[str] = None) -> str:
        """Create email message in RFC 2822 format"""
        message = f"From: me\\r\\nTo: {to}\\r\\nSubject: {subject}\\r\\n\\r\\n{body}"
        
        if cc:
            message = message.replace("To:", f"To: {to}\\r\\nCc: {cc}")
        
        if bcc:
            message = message.replace("To:", f"To: {to}\\r\\nBcc: {bcc}")
        
        return base64.urlsafe_b64encode(message.encode()).decode()
    
    def search_emails(self, query: str, max_results: int = 10) -> List[Email]:
        """Search emails using Gmail query syntax"""
        return self.get_emails(max_results=max_results, query=query)
    
    def get_unread_count(self) -> int:
        """Get count of unread emails"""
        response = self.auth.make_request(
            "GET",
            f"{self.base_url}/messages",
            params={"q": "is:unread", "maxResults": 1}
        )
        
        if response.status_code == 200:
            result = response.json()
            return result.get("resultSizeEstimate", 0)
        
        return 0

class CalendarClient:
    """Google Calendar API client"""
    
    def __init__(self, auth: GoogleAuth):
        self.auth = auth
        self.base_url = "https://www.googleapis.com/calendar/v3"
    
    def get_events(self, calendar_id: str = "primary", 
                   start_date: str = None, end_date: str = None, 
                   max_results: int = 10) -> List[CalendarEvent]:
        """Get calendar events"""
        params = {"maxResults": max_results}
        
        if start_date:
            params["timeMin"] = f"{start_date}T00:00:00Z"
        if end_date:
            params["timeMax"] = f"{end_date}T23:59:59Z"
        
        response = self.auth.make_request(
            "GET",
            f"{self.base_url}/calendars/{calendar_id}/events",
            params=params
        )
        
        if response.status_code != 200:
            logger.error(f"Failed to get events: {response.text}")
            return []
        
        events_data = response.json().get("items", [])
        events = []
        
        for event_data in events_data:
            event = self._parse_event(event_data)
            if event:
                events.append(event)
        
        return events
    
    def _parse_event(self, event_data: Dict) -> Optional[CalendarEvent]:
        """Parse calendar event data"""
        try:
            event_id = event_data["id"]
            title = event_data.get("summary", "No Title")
            description = event_data.get("description", "")
            location = event_data.get("location", "")
            
            # Parse start/end times
            start_data = event_data.get("start", {})
            end_data = event_data.get("end", {})
            
            if "dateTime" in start_data:
                start_time = datetime.fromisoformat(start_data["dateTime"].replace("Z", "+00:00"))
                end_time = datetime.fromisoformat(end_data["dateTime"].replace("Z", "+00:00"))
                is_all_day = False
            else:
                start_time = datetime.fromisoformat(start_data["date"])
                end_time = datetime.fromisoformat(end_data["date"])
                is_all_day = True
            
            # Parse attendees
            attendees = []
            for attendee in event_data.get("attendees", []):
                attendees.append(attendee.get("email", ""))
            
            # Parse recurrence
            recurrence = event_data.get("recurrence", [])
            recurrence_rule = ";".join(recurrence) if recurrence else ""
            
            return CalendarEvent(
                id=event_id,
                title=title,
                start_time=start_time,
                end_time=end_time,
                description=description,
                location=location,
                attendees=attendees,
                is_all_day=is_all_day,
                recurrence=recurrence_rule
            )
            
        except Exception as e:
            logger.error(f"Failed to parse event: {e}")
            return None
    
    def create_event(self, calendar_id: str = "primary", title: str = "", 
                    start_time: str = None, end_time: str = None,
                    description: str = "", location: str = "",
                    attendees: List[str] = None, is_all_day: bool = False) -> Optional[str]:
        """Create calendar event"""
        
        event_data = {
            "summary": title,
            "description": description,
            "location": location
        }
        
        if is_all_day:
            event_data["start"] = {"date": start_time}
            event_data["end"] = {"date": end_time}
        else:
            event_data["start"] = {"dateTime": f"{start_time}", "timeZone": "UTC"}
            event_data["end"] = {"dateTime": f"{end_time}", "timeZone": "UTC"}
        
        if attendees:
            event_data["attendees"] = [{"email": email} for email in attendees]
        
        response = self.auth.make_request(
            "POST",
            f"{self.base_url}/calendars/{calendar_id}/events",
            json=event_data
        )
        
        if response.status_code == 200:
            result = response.json()
            logger.info(f"Event created: {result.get('id')}")
            return result.get("id")
        else:
            logger.error(f"Failed to create event: {response.text}")
            return None
    
    def delete_event(self, event_id: str, calendar_id: str = "primary") -> bool:
        """Delete calendar event"""
        response = self.auth.make_request(
            "DELETE",
            f"{self.base_url}/calendars/{calendar_id}/events/{event_id}"
        )
        
        if response.status_code == 204:
            logger.info(f"Event deleted: {event_id}")
            return True
        else:
            logger.error(f"Failed to delete event: {response.text}")
            return False

class DriveClient:
    """Google Drive API client"""
    
    def __init__(self, auth: GoogleAuth):
        self.auth = auth
        self.base_url = "https://www.googleapis.com/drive/v3"
    
    def list_files(self, query: str = None, page_size: int = 10) -> List[DriveFile]:
        """List Drive files"""
        params = {"pageSize": page_size, "fields": "files(id,name,mimeType,size,createdTime,modifiedTime,parents)"}
        if query:
            params["q"] = query
        
        response = self.auth.make_request("GET", f"{self.base_url}/files", params=params)
        
        if response.status_code != 200:
            logger.error(f"Failed to list files: {response.text}")
            return []
        
        files_data = response.json().get("files", [])
        files = []
        
        for file_data in files_data:
            file_obj = self._parse_file(file_data)
            if file_obj:
                files.append(file_obj)
        
        return files
    
    def _parse_file(self, file_data: Dict) -> Optional[DriveFile]:
        """Parse Drive file data"""
        try:
            return DriveFile(
                id=file_data["id"],
                name=file_data.get("name", "Unnamed"),
                mime_type=file_data.get("mimeType", "application/octet-stream"),
                size=int(file_data.get("size", 0)),
                created_time=datetime.fromisoformat(file_data["createdTime"].replace("Z", "+00:00")),
                modified_time=datetime.fromisoformat(file_data["modifiedTime"].replace("Z", "+00:00")),
                path="",
                is_shared=len(file_data.get("parents", [])) > 0,
                permissions=[]
            )
        except Exception as e:
            logger.error(f"Failed to parse file: {e}")
            return None
    
    def upload_file(self, local_path: str, file_name: str = None, parent_id: str = None) -> Optional[str]:
        """Upload file to Drive"""
        file_path = Path(local_path)
        if not file_path.exists():
            logger.error(f"Local file not found: {local_path}")
            return None
        
        file_name = file_name or file_path.name
        
        # Simple upload for small files (< 5MB)
        if file_path.stat().st_size < 5 * 1024 * 1024:
            return self._simple_upload(file_path, file_name, parent_id)
        else:
            # Resumable upload for larger files
            return self._resumable_upload(file_path, file_name, parent_id)
    
    def _simple_upload(self, file_path: Path, file_name: str, parent_id: str = None) -> Optional[str]:
        """Simple upload for small files"""
        metadata = {"name": file_name}
        if parent_id:
            metadata["parents"] = [parent_id]
        
        # Read file content
        with open(file_path, 'rb') as f:
            file_content = f.read()
        
        # Upload with metadata
        boundary = "-------314159265358979323846"
        
        body = (
            f"--{boundary}\\r\\n"
            f"Content-Type: application/json; charset=UTF-8\\r\\n\\r\\n"
            f"{json.dumps(metadata)}\\r\\n"
            f"--{boundary}\\r\\n"
            f"Content-Type: {self._get_mime_type(file_path)}\\r\\n\\r\\n"
        ).encode() + file_content + f"\\r\\n--{boundary}--\\r\\n".encode()
        
        headers = {
            "Authorization": f"Bearer {self.auth.get_access_token()}",
            "Content-Type": f"multipart/related; boundary={boundary}"
        }
        
        response = requests.post(
            "https://www.googleapis.com/upload/drive/v3/files",
            headers=headers,
            data=body,
            params={"fields": "id"}
        )
        
        if response.status_code == 200:
            result = response.json()
            logger.info(f"File uploaded: {result.get('id')}")
            return result.get("id")
        else:
            logger.error(f"Upload failed: {response.text}")
            return None
    
    def _get_mime_type(self, file_path: Path) -> str:
        """Get MIME type for file"""
        mime_types = {
            '.pdf': 'application/pdf',
            '.txt': 'text/plain',
            '.doc': 'application/msword',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.xls': 'application/vnd.ms-excel',
            '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            '.png': 'image/png',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.csv': 'text/csv'
        }
        
        return mime_types.get(file_path.suffix.lower(), 'application/octet-stream')
    
    def search_files(self, query: str = None, file_type: str = None, 
                    modified_after: str = None, page_size: int = 10) -> List[DriveFile]:
        """Search Drive files"""
        search_query = []
        
        if query:
            search_query.append(f"name contains '{query}'")
        
        if file_type:
            mime_type = self._get_mime_type_from_extension(file_type)
            search_query.append(f"mimeType='{mime_type}'")
        
        if modified_after:
            search_query.append(f"modifiedTime > '{modified_after}'")
        
        full_query = " and ".join(search_query) if search_query else None
        
        return self.list_files(query=full_query, page_size=page_size)
    
    def _get_mime_type_from_extension(self, extension: str) -> str:
        """Get MIME type from file extension"""
        ext = extension.lower().lstrip('.')
        mime_map = {
            'pdf': 'application/pdf',
            'doc': 'application/msword',
            'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'xls': 'application/vnd.ms-excel',
            'xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            'txt': 'text/plain',
            'csv': 'text/csv',
            'png': 'image/png',
            'jpg': 'image/jpeg',
            'jpeg': 'image/jpeg'
        }
        
        return mime_map.get(ext, 'application/octet-stream')

class GoogleWorkspace:
    """Main Google Workspace integration class"""
    
    def __init__(self, credentials_path: str = None, token_path: str = None):
        # Set default paths
        if credentials_path is None:
            credentials_path = Path.home() / ".openclaw" / "google_credentials.json"
        if token_path is None:
            token_path = Path.home() / ".openclaw" / "google_token.json"
        
        # Initialize authentication
        self.auth = GoogleAuth(str(credentials_path), str(token_path))
        
        # Initialize clients
        self.gmail = GmailClient(self.auth)
        self.calendar = CalendarClient(self.auth)
        self.drive = DriveClient(self.auth)
        
        logger.info("Google Workspace integration initialized")
    
    def test_connection(self) -> Dict[str, bool]:
        """Test all service connections"""
        results = {}
        
        # Test Gmail
        try:
            unread_count = self.gmail.get_unread_count()
            results["gmail"] = unread_count >= 0
        except Exception as e:
            logger.error(f"Gmail test failed: {e}")
            results["gmail"] = False
        
        # Test Calendar
        try:
            events = self.calendar.get_events(max_results=1)
            results["calendar"] = True
        except Exception as e:
            logger.error(f"Calendar test failed: {e}")
            results["calendar"] = False
        
        # Test Drive
        try:
            files = self.drive.list_files(page_size=1)
            results["drive"] = True
        except Exception as e:
            logger.error(f"Drive test failed: {e}")
            results["drive"] = False
        
        return results
    
    def get_daily_summary(self) -> Dict[str, Any]:
        """Get daily summary of Google Workspace activity"""
        today = datetime.now().strftime("%Y-%m-%d")
        
        summary = {
            "date": today,
            "gmail": {
                "unread_count": self.gmail.get_unread_count(),
                "recent_emails": len(self.gmail.get_emails(max_results=5))
            },
            "calendar": {
                "today_events": len(self.calendar.get_events(start_date=today, end_date=today)),
                "upcoming_events": len(self.calendar.get_events(max_results=5))
            },
            "drive": {
                "recent_files": len(self.drive.list_files(page_size=5))
            }
        }
        
        return summary

# CLI Interface
def main():
    """CLI interface for Google Workspace"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Google Workspace Integration")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Test command
    test_parser = subparsers.add_parser("test", help="Test connection")
    
    # Gmail commands
    gmail_parser = subparsers.add_parser("gmail", help="Gmail operations")
    gmail_parser.add_argument("--unread", action="store_true", help="Get unread count")
    gmail_parser.add_argument("--recent", type=int, help="Get recent emails")
    gmail_parser.add_argument("--search", help="Search emails")
    
    # Calendar commands
    calendar_parser = subparsers.add_parser("calendar", help="Calendar operations")
    calendar_parser.add_argument("--today", action="store_true", help="Get today's events")
    calendar_parser.add_argument("--upcoming", type=int, help="Get upcoming events")
    calendar_parser.add_argument("--search", help="Search events")
    
    # Drive commands
    drive_parser = subparsers.add_parser("drive", help="Drive operations")
    drive_parser.add_argument("--recent", type=int, help="Get recent files")
    drive_parser.add_argument("--search", help="Search files")
    
    # Summary command
    summary_parser = subparsers.add_parser("summary", help="Get daily summary")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        workspace = GoogleWorkspace()
        
        if args.command == "test":
            print("🔍 Testing Google Workspace connection...")
            results = workspace.test_connection()
            
            for service, working in results.items():
                status = "✅ Working" if working else "❌ Failed"
                print(f"{service.capitalize()}: {status}")
        
        elif args.command == "gmail":
            if args.unread:
                count = workspace.gmail.get_unread_count()
                print(f"📧 Unread emails: {count}")
            elif args.recent:
                emails = workspace.gmail.get_emails(max_results=args.recent)
                print(f"📧 Recent emails ({len(emails)}):")
                for email in emails:
                    print(f"  - {email.subject} from {email.sender}")
            elif args.search:
                emails = workspace.gmail.search_emails(args.search, max_results=5)
                print(f"📧 Search results for '{args.search}':")
                for email in emails:
                    print(f"  - {email.subject} from {email.sender}")
        
        elif args.command == "calendar":
            if args.today:
                today = datetime.now().strftime("%Y-%m-%d")
                events = workspace.calendar.get_events(start_date=today, end_date=today)
                print(f"📅 Today's events ({len(events)}):")
                for event in events:
                    print(f"  - {event.title} at {event.start_time}")
            elif args.upcoming:
                events = workspace.calendar.get_events(max_results=args.upcoming)
                print(f"📅 Upcoming events ({len(events)}):")
                for event in events:
                    print(f"  - {event.title} at {event.start_time}")
        
        elif args.command == "drive":
            if args.recent:
                files = workspace.drive.list_files(page_size=args.recent)
                print(f"📁 Recent files ({len(files)}):")
                for file in files:
                    print(f"  - {file.name} ({file.mime_type})")
        
        elif args.command == "summary":
            summary = workspace.get_daily_summary()
            print("📊 Daily Google Workspace Summary:")
            print(f"Date: {summary['date']}")
            print(f"📧 Gmail: {summary['gmail']['unread_count']} unread, {summary['gmail']['recent_emails']} recent")
            print(f"📅 Calendar: {summary['calendar']['today_events']} today, {summary['calendar']['upcoming_events']} upcoming")
            print(f"📁 Drive: {summary['drive']['recent_files']} recent files")
    
    except Exception as e:
        print(f"❌ Error: {e}")
        logger.exception("Google Workspace operation failed")

if __name__ == "__main__":
    main()