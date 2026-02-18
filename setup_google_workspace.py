#!/usr/bin/env python3

# Google Workspace Setup Script for OpenClaw
# Manual OAuth authorization helper

import os
import json
import webbrowser
from pathlib import Path
from typing import Dict, List, Optional
import requests
from datetime import datetime

class GoogleWorkspaceSetup:
    """Helper class for Google Workspace OAuth setup"""
    
    def __init__(self):
        self.credentials_path = Path.home() / ".openclaw" / "google_credentials.json"
        self.token_path = Path.home() / ".openclaw" / "google_token.json"
        self.scopes = [
            'https://www.googleapis.com/auth/gmail.modify',
            'https://www.googleapis.com/auth/calendar',
            'https://www.googleapis.com/auth/drive'
        ]
    
    def setup_instructions(self):
        """Print step-by-step setup instructions"""
        print("""
🚀 GOOGLE WORKSPACE SETUP FOR OPENCLAW
======================================

I'll walk you through setting up Google Workspace integration step by step.

STEP 1: Create Google Cloud Project
------------------------------------
1. Go to: https://console.cloud.google.com
2. Click "Select a project" at the top
3. Click "New Project"
4. Project name: Enter "OpenClaw"
5. Click "Create"

STEP 2: Enable Required APIs
-----------------------------
1. In the search bar, type each API and enable them:
   - Gmail API
   - Google Calendar API  
   - Google Drive API

STEP 3: Configure OAuth Consent Screen
---------------------------------------
1. Go to: APIs & Services > OAuth consent screen
2. Choose "External" and click "Create"
3. App name: "OpenClaw"
4. User support email: Select your email
5. Developer contact: Your email
6. Click "Save and Continue"

STEP 4: Add Required Scopes
---------------------------
1. Click "Add or Remove Scopes"
2. Add these scopes:
   - https://www.googleapis.com/auth/gmail.modify
   - https://www.googleapis.com/auth/calendar
   - https://www.googleapis.com/auth/drive
3. Click "Update" then "Save and Continue"

STEP 5: Create OAuth Credentials
--------------------------------
1. Go to: APIs & Services > Credentials
2. Click "Create Credentials" > "OAuth client ID"
3. Application type: "Desktop app"
4. Name: "OpenClaw Desktop Client"
5. Click "Create"
6. Click the download button and save the JSON file

When you have the credentials JSON file, save it as: ~/.openclaw/google_credentials.json
        """)
    
    def create_authorization_script(self):
        """Create Python script for OAuth authorization"""
        script_content = '''#!/usr/bin/env python3

import json
import requests
from urllib.parse import urlencode, parse_qs
import webbrowser
import time
from pathlib import Path

def authorize_google_workspace():
    """Handle Google Workspace OAuth authorization"""
    
    # Load credentials
    creds_path = Path.home() / ".openclaw" / "google_credentials.json"
    
    if not creds_path.exists():
        print("❌ Credentials file not found!")
        print(f"Please save your downloaded credentials to: {creds_path}")
        return
    
    with open(creds_path) as f:
        credentials = json.load(f)
    
    client_id = credentials["installed"]["client_id"]
    client_secret = credentials["installed"]["client_secret"]
    redirect_uri = "urn:ietf:wg:oauth:2.0:oob"
    
    scopes = [
        "https://www.googleapis.com/auth/gmail.modify",
        "https://www.googleapis.com/auth/calendar",
        "https://www.googleapis.com/auth/drive"
    ]
    
    # Step 1: Get authorization URL
    auth_params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "scope": " ".join(scopes),
        "response_type": "code",
        "access_type": "offline",
        "prompt": "consent"
    }
    
    auth_url = f"https://accounts.google.com/o/oauth2/auth?{urlencode(auth_params)}"
    
    print("🌐 Authorization URL:")
    print(auth_url)
    print("\\n" + "="*60)
    print("STEP 1: Click this link or copy-paste it into your browser:")
    print(auth_url)
    print("="*60 + "\\n")
    
    # Open browser automatically
    webbrowser.open(auth_url)
    
    print("STEP 2: Sign in with your Google account and grant permissions")
    print("STEP 3: Copy the authorization code that appears")
    print("STEP 4: Paste it here:\\n")
    
    auth_code = input("Enter authorization code: ").strip()
    
    if not auth_code:
        print("❌ No authorization code provided!")
        return
    
    # Step 2: Exchange code for tokens
    token_params = {
        "client_id": client_id,
        "client_secret": client_secret,
        "code": auth_code,
        "grant_type": "authorization_code",
        "redirect_uri": redirect_uri
    }
    
    token_response = requests.post(
        "https://oauth2.googleapis.com/token",
        data=token_params
    )
    
    if token_response.status_code != 200:
        print(f"❌ Token exchange failed: {token_response.text}")
        return
    
    tokens = token_response.json()
    
    # Save tokens
    token_path = Path.home() / ".openclaw" / "google_token.json"
    with open(token_path, 'w') as f:
        json.dump(tokens, f, indent=2)
    
    print("✅ Authorization successful!")
    print(f"Tokens saved to: {token_path}")
    print(f"Access token expires in: {tokens.get('expires_in', 'unknown')} seconds")
    
    if 'refresh_token' in tokens:
        print("✅ Refresh token obtained - you'll stay authenticated")
    else:
        print("⚠️  No refresh token - you'll need to re-authorize when the access token expires")

if __name__ == "__main__":
    authorize_google_workspace()
'''
        
        script_path = Path.home() / ".openclaw" / "google_auth.py"
        script_path.parent.mkdir(exist_ok=True)
        
        with open(script_path, 'w') as f:
            f.write(script_content)
        
        script_path.chmod(0o755)
        print(f"✅ Authorization script created: {script_path}")
        return script_path
    
    def create_test_script(self):
        """Create script to test Google Workspace integration"""
        script_content = '''#!/usr/bin/env python3

import json
import requests
from pathlib import Path
from datetime import datetime

def test_google_workspace():
    """Test Google Workspace integration"""
    
    token_path = Path.home() / ".openclaw" / "google_token.json"
    
    if not token_path.exists():
        print("❌ Token file not found! Please run the authorization first.")
        return
    
    with open(token_path) as f:
        tokens = json.load(f)
    
    access_token = tokens["access_token"]
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    print("🔍 Testing Google Workspace Integration...")
    print("="*50)
    
    # Test Gmail
    print("\\n📧 Testing Gmail...")
    try:
        gmail_response = requests.get(
            "https://www.googleapis.com/gmail/v1/users/me/messages",
            headers=headers,
            params={"maxResults": 1}
        )
        
        if gmail_response.status_code == 200:
            messages = gmail_response.json().get("messages", [])
            if messages:
                # Get message details
                msg_id = messages[0]["id"]
                msg_response = requests.get(
                    f"https://www.googleapis.com/gmail/v1/users/me/messages/{msg_id}",
                    headers=headers
                )
                if msg_response.status_code == 200:
                    msg_data = msg_response.json()
                    subject = "No subject"
                    for header in msg_data.get("payload", {}).get("headers", []):
                        if header["name"] == "Subject":
                            subject = header["value"]
                            break
                    print(f"✅ Gmail working - Latest email: {subject}")
                else:
                    print(f"⚠️  Gmail partial success - can list but not read messages")
            else:
                print("✅ Gmail working - no messages found")
        else:
            print(f"❌ Gmail test failed: {gmail_response.status_code}")
    except Exception as e:
        print(f"❌ Gmail test error: {e}")
    
    # Test Calendar
    print("\\n📅 Testing Calendar...")
    try:
        calendar_response = requests.get(
            "https://www.googleapis.com/calendar/v3/users/me/calendarList",
            headers=headers
        )
        
        if calendar_response.status_code == 200:
            calendars = calendar_response.json().get("items", [])
            print(f"✅ Calendar working - found {len(calendars)} calendars")
            for cal in calendars[:3]:
                print(f"  - {cal.get('summary', 'Unnamed calendar')}")
        else:
            print(f"❌ Calendar test failed: {calendar_response.status_code}")
    except Exception as e:
        print(f"❌ Calendar test error: {e}")
    
    # Test Drive
    print("\\n📁 Testing Drive...")
    try:
        drive_response = requests.get(
            "https://www.googleapis.com/drive/v3/files",
            headers=headers,
            params={"pageSize": 5, "fields": "files(id,name,mimeType,modifiedTime)"}
        )
        
        if drive_response.status_code == 200:
            files = drive_response.json().get("files", [])
            print(f"✅ Drive working - found {len(files)} files")
            for file in files[:3]:
                print(f"  - {file.get('name', 'Unnamed file')} ({file.get('mimeType', 'unknown')})")
        else:
            print(f"❌ Drive test failed: {drive_response.status_code}")
    except Exception as e:
        print(f"❌ Drive test error: {e}")
    
    print("\\n" + "="*50)
    print("✅ Testing complete!")
    print(f"Token expires: {tokens.get('expires_in', 'unknown')} seconds from now")
    if 'refresh_token' in tokens:
        print("✅ Refresh token available for automatic renewal")

if __name__ == "__main__":
    test_google_workspace()
'''
        
        script_path = Path.home() / ".openclaw" / "test_google_workspace.py"
        with open(script_path, 'w') as f:
            f.write(script_content)
        
        script_path.chmod(0o755)
        print(f"✅ Test script created: {script_path}")
        return script_path
    
    def run_setup(self):
        """Run the complete setup process"""
        print("🚀 Starting Google Workspace setup for OpenClaw...")
        print()
        
        # Create directories
        openclaw_dir = Path.home() / ".openclaw"
        openclaw_dir.mkdir(exist_ok=True)
        
        # Print instructions
        self.setup_instructions()
        
        print("\\n" + "="*60)
        input("Press Enter when you've completed steps 1-5 and have the credentials JSON file...")
        
        # Create authorization script
        auth_script = self.create_authorization_script()
        
        print(f"\\n🎯 Next step: Run the authorization script")
        print(f"Command: python3 {auth_script}")
        print("This will open a browser window for you to authorize OpenClaw.")
        
        print("\\n📋 Summary of what this will give you:")
        print("• ✅ Read and modify Gmail messages")
        print("• ✅ Read and write Calendar events")
        print("• ✅ Read and write Drive files")
        print("• ✅ Automatic token refresh")
        
        # Create test script
        test_script = self.create_test_script()
        print(f"\\n🧪 After authorization, test with: python3 {test_script}")

if __name__ == "__main__":
    setup = GoogleWorkspaceSetup()
    setup.run_setup()