#!/usr/bin/env python3

# OpenClaw Automated Identity Backup System
# Manages daily backups and off-cycle triggers for major achievements

import os
import json
import shutil
import subprocess
from pathlib import Path
from datetime import datetime, timedelta
import logging

class AutomatedIdentityBackup:
    def __init__(self):
        self.workspace = Path("/home/epharr/.openclaw/workspace")
        self.backup_dir = Path("/home/epharr/.openclaw/identity-backup")
        self.repo_name = "openclaw-identity-backup"
        self.github_org = "zarapharr"
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging for backup operations"""
        log_file = self.backup_dir / "backup.log"
        log_file.parent.mkdir(exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('identity-backup')
    
    def should_create_backup(self, reason="scheduled"):
        """Determine if backup should be created"""
        # Check last backup
        last_backup = self.get_last_backup_info()
        
        if reason == "major_achievement":
            self.logger.info("Backup triggered by major achievement")
            return True
        
        if reason == "daily":
            if last_backup:
                last_date = datetime.fromisoformat(last_backup['date'])
                if datetime.now() - last_date < timedelta(hours=20):
                    self.logger.info("Daily backup not needed yet")
                    return False
            
            self.logger.info("Daily backup scheduled")
            return True
        
        return False
    
    def detect_major_achievements(self):
        """Detect if major achievements occurred since last backup"""
        last_backup = self.get_last_backup_info()
        if not last_backup:
            return True  # First backup
        
        last_date = datetime.fromisoformat(last_backup['date'])
        
        # Check for major achievements in recent memory files
        memory_dir = self.workspace / "memory"
        if memory_dir.exists():
            for memory_file in memory_dir.glob("*.md"):
                if memory_file.stat().st_mtime > last_date.timestamp():
                    content = memory_file.read_text()
                    
                    # Achievement indicators
                    achievements = [
                        "COMPLETE", "SUCCESS", "OPERATIONAL", "VALIDATED",
                        "DEPLOYED", "INTEGRATED", "CONFIGURED", "ACHIEVED"
                    ]
                    
                    for achievement in achievements:
                        if achievement in content.upper():
                            self.logger.info(f"Major achievement detected: {achievement} in {memory_file.name}")
                            return True
        
        return False
    
    def create_identity_backup(self, reason="scheduled"):
        """Create complete identity backup"""
        self.logger.info(f"Creating backup - Reason: {reason}")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"openclaw_identity_{timestamp}"
        backup_path = self.backup_dir / backup_name
        backup_path.mkdir(parents=True, exist_ok=True)
        
        # Create backup using existing system
        try:
            # Import and use our backup creator
            sys.path.append(str(Path(__file__).parent))
            from create_identity_backup import IdentityBackupCreator
            
            creator = IdentityBackupCreator()
            creator.backup_dir = backup_path
            
            # Create the backup
            backup_result = creator.create_backup_package()
            
            if backup_result:
                # Create backup metadata
                metadata = {
                    "backup_date": datetime.now().isoformat(),
                    "reason": reason,
                    "backup_path": str(backup_result),
                    "status": "completed",
                    "size": sum(f.stat().st_size for f in backup_result.rglob('*') if f.is_file())
                }
                
                # Save metadata
                metadata_path = backup_path / "backup_metadata.json"
                with open(metadata_path, 'w') as f:
                    json.dump(metadata, f, indent=2)
                
                self.logger.info(f"✅ Backup created: {backup_name}")
                return backup_result
            else:
                self.logger.error("❌ Backup creation failed")
                return None
                
        except Exception as e:
            self.logger.error(f"❌ Backup creation error: {e}")
            return None
    
    def push_to_github(self, backup_path):
        """Push backup to GitHub repository"""
        try:
            self.logger.info("Pushing backup to GitHub...")
            
            # Check if repository exists
            repo_check = subprocess.run(
                ['gh', 'repo', 'view', f'{self.github_org}/{self.repo_name}'],
                capture_output=True, text=True
            )
            
            if repo_check.returncode != 0:
                self.logger.info("Creating private GitHub repository...")
                create_result = subprocess.run([
                    'gh', 'repo', 'create', self.repo_name,
                    '--description', 'Private backup of OpenClaw AI assistant identity',
                    '--private', '--confirm'
                ], capture_output=True, text=True, cwd=self.backup_dir.parent)
                
                if create_result.returncode != 0:
                    self.logger.error(f"Failed to create repository: {create_result.stderr}")
                    return False
            
            # Clone or update repository
            repo_path = self.backup_dir.parent / self.repo_name
            if repo_path.exists():
                # Update existing repo
                subprocess.run(['git', 'pull'], cwd=repo_path, check=True)
            else:
                # Clone repository
                clone_result = subprocess.run([
                    'gh', 'repo', 'clone', f'{self.github_org}/{self.repo_name}'
                ], cwd=self.backup_dir.parent, capture_output=True, text=True)
                
                if clone_result.returncode != 0:
                    self.logger.error(f"Failed to clone repository: {clone_result.stderr}")
                    return False
            
            # Copy backup to repository
            backup_name = backup_path.name
            target_path = repo_path / backup_name
            
            if target_path.exists():
                shutil.rmtree(target_path)
            
            shutil.copytree(backup_path, target_path)
            
            # Commit and push
            subprocess.run(['git', 'add', '.'], cwd=repo_path, check=True)
            subprocess.run([
                'git', 'commit', '-m', 
                f'Identity backup - {backup_name}'
            ], cwd=repo_path, check=True)
            
            subprocess.run(['git', 'push', 'origin', 'main'], cwd=repo_path, check=True)
            
            self.logger.info(f"✅ Pushed to GitHub: {backup_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ GitHub push error: {e}")
            return False
    
    def get_last_backup_info(self):
        """Get information about the last backup"""
        try:
            # Check local backup directory
            if self.backup_dir.exists():
                backups = sorted(self.backup_dir.glob("openclaw_identity_*"))
                if backups:
                    latest = backups[-1]
                    metadata_file = latest / "backup_metadata.json"
                    if metadata_file.exists():
                        with open(metadata_file) as f:
                            return json.load(f)
            return None
        except Exception as e:
            self.logger.error(f"Error getting backup info: {e}")
            return None
    
    def run_daily_backup(self):
        """Run daily backup routine"""
        self.logger.info("Starting daily backup routine")
        
        # Check if backup is needed
        if not self.should_create_backup("daily"):
            return
        
        # Check for major achievements
        if self.detect_major_achievements():
            self.logger.info("Major achievements detected - upgrading to achievement backup")
            reason = "major_achievement"
        else:
            reason = "daily"
        
        # Create backup
        backup_path = self.create_identity_backup(reason)
        if backup_path:
            # Push to GitHub
            self.push_to_github(backup_path)
            
            # Log completion
            self.logger.info(f"🎉 Backup routine completed: {reason}")
        else:
            self.logger.error("❌ Backup routine failed")
    
    def run_achievement_backup(self, achievement_description):
        """Run backup triggered by major achievement"""
        self.logger.info(f"Achievement backup triggered: {achievement_description}")
        
        backup_path = self.create_identity_backup(f"achievement_{achievement_description.replace(' ', '_')}")
        if backup_path:
            self.push_to_github(backup_path)
            self.logger.info(f"🎉 Achievement backup completed: {achievement_description}")
        else:
            self.logger.error("❌ Achievement backup failed")
    
    def get_backup_status(self):
        """Get current backup status"""
        last_backup = self.get_last_backup_info()
        
        if last_backup:
            return {
                "status": "active",
                "last_backup": last_backup["backup_date"],
                "reason": last_backup.get("reason", "unknown"),
                "repository": f"{self.github_org}/{self.repo_name}",
                "next_scheduled": (datetime.fromisoformat(last_backup["backup_date"]) + timedelta(days=1)).isoformat()
            }
        else:
            return {
                "status": "never_backed_up",
                "repository": f"{self.github_org}/{self.repo_name}",
                "next_action": "run_initial_backup"
            }

if __name__ == "__main__":
    backup_system = AutomatedIdentityBackup()
    
    # Run daily backup
    backup_system.run_daily_backup()
    
    # Show status
    status = backup_system.get_backup_status()
    print(f"\\n📊 Backup Status: {status['status']}")
    if "last_backup" in status:
        print(f"🕐 Last backup: {status['last_backup']}")
        print(f"🎯 Reason: {status['reason']}")
        print(f"📁 Repository: {status['repository']}")
        print(f"⏰ Next scheduled: {status['next_scheduled']}")
    else:
        print(f"📁 Repository: {status['repository']}")
        print(f"🎯 Next action: {status['next_action']}")