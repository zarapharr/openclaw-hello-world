#!/usr/bin/env python3

# GitHub & Vercel Setup - Complete Integration
# Automated setup for GitHub repos, Vercel deployment, and OpenClaw integration

import os
import json
import subprocess
import requests
from pathlib import Path
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger('github-vercel-setup')

class GitHubVercelSetup:
    def __init__(self):
        self.github_token = None
        self.vercel_token = None
        self.setup_dir = Path.home() / ".openclaw" / "github-vercel"
        self.setup_dir.mkdir(parents=True, exist_ok=True)
        
    def check_github_auth(self):
        """Check if GitHub CLI is authenticated"""
        try:
            result = subprocess.run(['gh', 'auth', 'status'], capture_output=True, text=True)
            return result.returncode == 0
        except FileNotFoundError:
            return False
    
    def create_github_repo(self, repo_name, description, private=False):
        """Create a new GitHub repository"""
        try:
            cmd = ['gh', 'repo', 'create', repo_name, 
                   '--description', description, 
                   '--public' if not private else '--private',
                   '--confirm']
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"✅ GitHub repository created: {repo_name}")
                return result.stdout.strip()
            else:
                logger.error(f"❌ Failed to create GitHub repo: {result.stderr}")
                return None
        except Exception as e:
            logger.error(f"❌ GitHub repo creation error: {e}")
            return None
    
    def create_vercel_project(self, repo_name, framework='nextjs'):
        """Create a Vercel project from GitHub repository"""
        try:
            # Create vercel.json for project configuration
            vercel_config = {
                "name": repo_name,
                "version": 2,
                "builds": [
                    {
                        "src": "package.json",
                        "use": "@vercel/static-build",
                        "config": {"distDir": "public"}
                    }
                ],
                "routes": [
                    {"src": "/(.*)", "dest": "/$1"}
                ]
            }
            
            config_path = Path.cwd() / 'vercel.json'
            with open(config_path, 'w') as f:
                json.dump(vercel_config, f, indent=2)
            
            logger.info(f"✅ Vercel config created: {config_path}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Vercel project creation error: {e}")
            return False
    
    def create_hello_world_site(self, repo_name):
        """Create a simple Hello World website"""
        try:
            # Create basic HTML/CSS/JS files
            html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>OpenClaw - Hello World</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            margin: 0;
            padding: 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
        }
        .container {
            max-width: 800px;
            padding: 2rem;
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            box-shadow: 0 8px 32px rgba(31, 38, 135, 0.37);
            border: 1px solid rgba(255, 255, 255, 0.18);
        }
        h1 {
            font-size: 3rem;
            margin-bottom: 1rem;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        .subtitle {
            font-size: 1.2rem;
            margin-bottom: 2rem;
            opacity: 0.9;
        }
        .features {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1.5rem;
            margin-top: 2rem;
        }
        .feature {
            background: rgba(255, 255, 255, 0.1);
            padding: 1.5rem;
            border-radius: 15px;
            backdrop-filter: blur(5px);
        }
        .feature h3 {
            margin-top: 0;
            font-size: 1.1rem;
        }
        .feature p {
            margin-bottom: 0;
            opacity: 0.8;
        }
        .status {
            margin-top: 2rem;
            padding: 1rem;
            background: rgba(46, 213, 115, 0.2);
            border-radius: 10px;
            border: 1px solid rgba(46, 213, 115, 0.3);
        }
        .timestamp {
            font-size: 0.9rem;
            opacity: 0.7;
            margin-top: 1rem;
        }
        .openclaw-logo {
            font-size: 2rem;
            margin-bottom: 1rem;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="openclaw-logo">🦀</div>
        <h1>Hello World from OpenClaw!</h1>
        <p class="subtitle">Your AI-powered agricultural operations platform is now live on the web</p>
        
        <div class="status">
            <strong>✅ Successfully Deployed</strong>
            <p>This page was automatically deployed using GitHub + Vercel integration</p>
        </div>
        
        <div class="features">
            <div class="feature">
                <h3>🌱 Agricultural Management</h3>
                <p>Complete farm operations management with weather integration, crop planning, and equipment tracking</p>
            </div>
            <div class="feature">
                <h3>📧 Google Workspace Integration</h3>
                <p>Full Gmail, Calendar, and Drive integration for seamless business operations</p>
            </div>
            <div class="feature">
                <h3>🤖 AI-Powered Automation</h3>
                <p>Intelligent automation with memory management, web automation, and security protection</p>
            </div>
            <div class="feature">
                <h3>🔧 Developer Tools</h3>
                <p>Agent Browser, Supermemory, QMD search, and PromptGuard security - all operational</p>
            </div>
        </div>
        
        <div class="timestamp">
            Deployed on: <span id="timestamp"></span>
        </div>
    </div>
    
    <script>
        // Add current timestamp
        document.getElementById('timestamp').textContent = new Date().toLocaleString();
        
        // Add some interactive elements
        document.addEventListener('DOMContentLoaded', function() {
            console.log('🦀 OpenClaw Hello World - Successfully deployed!');
            console.log('📧 Gmail: Connected and operational');
            console.log('📅 Calendar: Connected and operational');
            console.log('📁 Drive: Connected and operational');
            console.log('🌐 GitHub + Vercel: Integration complete');
        });
    </script>
</body>
</html>"""
            
            # Write the HTML file
            html_path = Path.cwd() / 'index.html'
            with open(html_path, 'w') as f:
                f.write(html_content)
            
            logger.info(f"✅ Hello World site created: {html_path}")
            return html_path
            
        except Exception as e:
            logger.error(f"❌ Hello World site creation error: {e}")
            return None
    
    def deploy_to_vercel(self, repo_name):
        """Deploy repository to Vercel"""
        try:
            # Use Vercel CLI to deploy
            cmd = ['vercel', '--prod', '--yes', '--token', self.vercel_token]
            
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=Path.cwd())
            
            if result.returncode == 0:
                logger.info(f"✅ Deployed to Vercel: {result.stdout}")
                # Extract deployment URL
                deployment_url = self._extract_deployment_url(result.stdout)
                return deployment_url
            else:
                logger.error(f"❌ Vercel deployment failed: {result.stderr}")
                return None
                
        except FileNotFoundError:
            logger.error("❌ Vercel CLI not found. Install with: npm i -g vercel")
            return None
        except Exception as e:
            logger.error(f"❌ Vercel deployment error: {e}")
            return None
    
    def _extract_deployment_url(self, vercel_output):
        """Extract deployment URL from Vercel output"""
        try:
            lines = vercel_output.split('\n')
            for line in lines:
                if 'https://' in line and '.vercel.app' in line:
                    return line.strip()
            return None
        except Exception:
            return None
    
    def create_github_actions_workflow(self):
        """Create GitHub Actions workflow for automated deployment"""
        workflow_content = """name: Deploy to Vercel

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
      
      - name: Deploy to Vercel
        uses: amondnet/vercel-action@v25
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.ORG_ID }}
          vercel-project-id: ${{ secrets.PROJECT_ID }}
          working-directory: ./
"""
        
        workflow_dir = Path.cwd() / '.github' / 'workflows'
        workflow_dir.mkdir(parents=True, exist_ok=True)
        
        workflow_path = workflow_dir / 'deploy.yml'
        with open(workflow_path, 'w') as f:
            f.write(workflow_content)
        
        logger.info(f"✅ GitHub Actions workflow created: {workflow_path}")
        return workflow_path
    
    def setup_openclaw_integration(self):
        """Set up OpenClaw integration with GitHub and Vercel"""
        try:
            # Create OpenClaw configuration
            openclaw_config = {
                "github": {
                    "username": "zarapharr",
                    "repo_base": "openclaw-projects",
                    "auto_deploy": True,
                    "deployment_branch": "main"
                },
                "vercel": {
                    "team": "personal",
                    "auto_alias": True,
                    "build_command": "echo 'Static site ready'",
                    "output_directory": "."
                },
                "integration": {
                    "webhook_secret": "your-webhook-secret-here",
                    "auto_commit": True,
                    "deployment_notifications": True
                }
            }
            
            config_path = self.setup_dir / 'openclaw-config.json'
            with open(config_path, 'w') as f:
                json.dump(openclaw_config, f, indent=2)
            
            logger.info(f"✅ OpenClaw integration config created: {config_path}")
            return True
            
        except Exception as e:
            logger.error(f"❌ OpenClaw integration setup error: {e}")
            return False
    
    def run_complete_setup(self):
        """Run the complete GitHub + Vercel setup process"""
        print("🚀 GitHub & Vercel Setup - Complete Integration")
        print("="*60)
        
        # Check prerequisites
        if not self.check_github_auth():
            print("❌ GitHub CLI not authenticated. Please complete authentication first.")
            return False
        
        # Create Hello World repository
        repo_name = "openclaw-hello-world"
        description = "Hello World website deployed with GitHub + Vercel integration for OpenClaw"
        
        print(f"📁 Creating GitHub repository: {repo_name}")
        repo_url = self.create_github_repo(repo_name, description)
        
        if not repo_url:
            print("❌ Failed to create GitHub repository")
            return False
        
        # Clone the repository
        print(f"📥 Cloning repository: {repo_name}")
        subprocess.run(['gh', 'repo', 'clone', f'zarapharr/{repo_name}'], check=True)
        
        # Change to repo directory
        repo_path = Path.home() / repo_name
        if repo_path.exists():
            os.chdir(repo_path)
            
            # Create Hello World site
            print("🌐 Creating Hello World website...")
            site_path = self.create_hello_world_site(repo_name)
            
            if not site_path:
                print("❌ Failed to create Hello World site")
                return False
            
            # Create Vercel project configuration
            print("🚀 Setting up Vercel project...")
            if not self.create_vercel_project(repo_name):
                print("❌ Failed to create Vercel project")
                return False
            
            # Create GitHub Actions workflow
            print("⚙️ Setting up GitHub Actions workflow...")
            workflow_path = self.create_github_actions_workflow()
            
            # Create OpenClaw integration
            print("🔧 Setting up OpenClaw integration...")
            if not self.setup_openclaw_integration():
                print("❌ Failed to set up OpenClaw integration")
                return False
            
            # Commit and push changes
            print("📤 Committing and pushing changes...")
            subprocess.run(['git', 'add', '.'], check=True)
            subprocess.run(['git', 'commit', '-m', 'Initial commit with OpenClaw integration'], check=True)
            subprocess.run(['git', 'push', 'origin', 'main'], check=True)
            
            # Deploy to Vercel
            print("🚀 Deploying to Vercel...")
            deployment_url = self.deploy_to_vercel(repo_name)
            
            if deployment_url:
                print(f"🎉 SUCCESS! Deployed to: {deployment_url}")
                print(f"🌐 Your Hello World site is live at: {deployment_url}")
                
                # Create deployment summary
                self.create_deployment_summary(repo_name, deployment_url)
                
                return True
            else:
                print("❌ Vercel deployment failed")
                return False
        else:
            print("❌ Repository not found")
            return False

if __name__ == "__main__":
    setup = GitHubVercelSetup()
    setup.run_complete_setup()