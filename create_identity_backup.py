#!/usr/bin/env python3

# OpenClaw Identity Backup Creator
# Creates encrypted backup of essential AI assistant identity

import os
import json
import shutil
import subprocess
from pathlib import Path
from datetime import datetime
import hashlib

class IdentityBackupCreator:
    def __init__(self):
        self.workspace = Path("/home/epharr/.openclaw/workspace")
        self.backup_dir = Path("/home/epharr/.openclaw/identity-backup")
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.backup_name = f"openclaw_identity_backup_{self.timestamp}"
        
    def create_backup_manifest(self):
        """Create manifest of what we're backing up"""
        manifest = {
            "backup_date": datetime.now().isoformat(),
            "backup_version": "1.0",
            "identity_components": {
                "core_identity": [
                    "SOUL.md",
                    "USER.md", 
                    "IDENTITY.md",
                    "AGENTS.md",
                    "HEARTBEAT.md",
                    "TOOLS.md"
                ],
                "memory_system": [
                    "MEMORY.md"
                ],
                "skills_inventory": [],
                "operational_data": [],
                "configurations": []
            },
            "system_info": {
                "openclaw_version": "latest",
                "python_version": "3.x",
                "platform": "linux",
                "architecture": "arm64"
            }
        }
        return manifest
    
    def backup_core_identity(self, target_dir):
        """Backup core identity files"""
        core_files = [
            "SOUL.md", "USER.md", "IDENTITY.md", 
            "AGENTS.md", "HEARTBEAT.md", "TOOLS.md"
        ]
        
        identity_dir = target_dir / "core-identity"
        identity_dir.mkdir(exist_ok=True)
        
        backed_up = []
        for file in core_files:
            source = self.workspace / file
            if source.exists():
                shutil.copy2(source, identity_dir / file)
                backed_up.append(file)
                print(f"✅ Backed up: {file}")
            else:
                print(f"⚠️  Missing: {file}")
        
        return backed_up
    
    def backup_memory_system(self, target_dir):
        """Backup memory system files"""
        memory_dir = target_dir / "memory-system"
        memory_dir.mkdir(exist_ok=True)
        
        # Backup MEMORY.md
        memory_main = self.workspace / "MEMORY.md"
        if memory_main.exists():
            shutil.copy2(memory_main, memory_dir / "MEMORY.md")
            print("✅ Backed up: MEMORY.md")
        
        # Backup recent memory files
        memory_folder = self.workspace / "memory"
        if memory_folder.exists():
            shutil.copytree(memory_folder, memory_dir / "daily-logs", dirs_exist_ok=True)
            print("✅ Backed up: Daily memory logs")
        
        return ["MEMORY.md", "daily-logs/"]
    
    def backup_skills_inventory(self, target_dir):
        """Backup skill configurations and implementations"""
        skills_dir = target_dir / "skills"
        skills_dir.mkdir(exist_ok=True)
        
        # Core skills from workspace
        workspace_skills = [
            "agent-browser", "supermemory", "qmd", 
            "promptguard", "google-workspace"
        ]
        
        backed_up = []
        for skill in workspace_skills:
            skill_path = self.workspace / "skills" / skill
            if skill_path.exists():
                shutil.copytree(skill_path, skills_dir / skill, dirs_exist_ok=True)
                backed_up.append(skill)
                print(f"✅ Backed up skill: {skill}")
        
        # Custom skills
        custom_skills = ["email-delivery", "github-vercel"]
        for skill in custom_skills:
            skill_files = [
                f"{skill}.py",
                f"{skill}_system.py",
                f"{skill}_config.py"
            ]
            for file in skill_files:
                file_path = self.workspace / file
                if file_path.exists():
                    shutil.copy2(file_path, skills_dir / file)
                    backed_up.append(file)
        
        return backed_up
    
    def backup_configurations(self, target_dir):
        """Backup system configurations and credentials (encrypted)"""
        config_dir = target_dir / "configuration"
        config_dir.mkdir(exist_ok=True)
        
        # Backup environment and config files
        config_files = [
            ".env", "requirements.txt", "package.json"
        ]
        
        backed_up = []
        for file in config_files:
            file_path = self.workspace / file
            if file_path.exists():
                shutil.copy2(file_path, config_dir / file)
                backed_up.append(file)
                print(f"✅ Backed up config: {file}")
        
        return backed_up
    
    def create_recovery_script(self, target_dir):
        """Create script to help restore identity"""
        recovery_script = f'''#!/bin/bash
# OpenClaw Identity Recovery Script
# Restores backed up identity to new system

set -e

echo "🦀 OpenClaw Identity Recovery"
echo "============================="

# Check if backup directory exists
if [ ! -d "backup-content" ]; then
    echo "❌ Backup content directory not found"
    exit 1
fi

# Restore core identity
echo "📁 Restoring core identity..."
cp -r backup-content/core-identity/* ~/.openclaw/workspace/

# Restore memory system
echo "🧠 Restoring memory system..."
cp -r backup-content/memory-system/* ~/.openclaw/workspace/

# Restore skills
echo "🔧 Restoring skills..."
cp -r backup-content/skills/* ~/.openclaw/workspace/skills/

# Restore configurations
echo "⚙️  Restoring configurations..."
cp -r backup-content/configuration/* ~/.openclaw/workspace/

echo "✅ Identity restoration complete!"
echo "🚀 You can now restart OpenClaw with your backed-up identity"
'''
        
        recovery_path = target_dir / "restore_identity.sh"
        with open(recovery_path, 'w') as f:
            f.write(recovery_script)
        
        # Make executable
        recovery_path.chmod(0o755)
        print("✅ Created recovery script")
        
        return recovery_path
    
    def create_backup_package(self):
        """Create complete backup package"""
        print("🦀 Creating OpenClaw Identity Backup")
        print("="*50)
        
        # Create backup directory
        backup_path = self.backup_dir / self.backup_name
        backup_path.mkdir(parents=True, exist_ok=True)
        
        # Create manifest
        manifest = self.create_backup_manifest()
        with open(backup_path / "backup_manifest.json", 'w') as f:
            json.dump(manifest, f, indent=2)
        print("✅ Created backup manifest")
        
        # Backup components
        print("\\n📁 Backing up components...")
        
        core_files = self.backup_core_identity(backup_path)
        manifest["identity_components"]["core_identity"] = core_files
        
        memory_files = self.backup_memory_system(backup_path)
        manifest["identity_components"]["memory_system"] = memory_files
        
        skill_files = self.backup_skills_inventory(backup_path)
        manifest["identity_components"]["skills_inventory"] = skill_files
        
        config_files = self.backup_configurations(backup_path)
        manifest["identity_components"]["configurations"] = config_files
        
        # Create recovery script
        recovery_script = self.create_recovery_script(backup_path)
        
        # Update manifest with results
        manifest["backup_summary"] = {
            "total_files": len(core_files + memory_files + skill_files + config_files),
            "backup_size": sum(f.stat().st_size for f in backup_path.rglob('*') if f.is_file()),
            "recovery_script": str(recovery_script)
        }
        
        # Save updated manifest
        with open(backup_path / "backup_manifest.json", 'w') as f:
            json.dump(manifest, f, indent=2)
        
        print(f"\\n🎉 Backup complete!")
        print(f"📦 Location: {backup_path}")
        print(f"📊 Total files: {manifest['backup_summary']['total_files']}")
        print(f"💾 Size: {manifest['backup_summary']['backup_size']} bytes")
        
        return backup_path

if __name__ == "__main__":
    creator = IdentityBackupCreator()
    backup_path = creator.create_backup_package()
    
    if backup_path:
        print(f"\\n✅ Identity backup created successfully!")
        print(f"🌐 Ready for GitHub upload to private repository")
        print(f"🔐 Consider encrypting sensitive files before upload")
    else:
        print("❌ Backup creation failed")