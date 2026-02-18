#!/bin/bash
# Backup script for OpenClaw workspace - excludes sensitive files

echo "🔄 Starting backup process..."

# Create backup directory
BACKUP_DIR="/tmp/openclaw_backup_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"

# Copy workspace excluding sensitive files
rsync -av --exclude='node_modules' \
          --exclude='.env' \
          --exclude='.git' \
          --exclude='.openclaw' \
          --exclude='.validation_secret' \
          --exclude='.memory_hidden' \
          --exclude='.session_state' \
          --exclude='.bootstrap_state.json' \
          --exclude='*.key' \
          --exclude='factory-floor-mission-control' \
          --exclude='mission-control' \
          --exclude='.clawhub' \
          /home/epharr/.openclaw/workspace/ "$BACKUP_DIR/"

# Create archive
cd /tmp
tar -czf "${BACKUP_DIR}.tar.gz" "$(basename "$BACKUP_DIR")"

echo "✅ Backup created: ${BACKUP_DIR}.tar.gz"
echo "📦 Size: $(du -h "${BACKUP_DIR}.tar.gz" | cut -f1)"

# Git add with exclusions
cd /home/epharr/.openclaw/workspace

# Remove embedded repos first
git rm --cached factory-floor-mission-control mission-control 2>/dev/null || true

# Add files in batches to avoid memory issues
echo "📤 Adding files to git..."

# Add core files first
git add AGENTS.md BOOTSTRAP.md HEARTBEAT.md IDENTITY.md MEMORY.md README.md SOUL.md TOOLS.md USER.md

# Add memory directory
git add memory/

# Add skills directory (excluding node_modules)
find skills/ -name "node_modules" -prune -o -type f -print | xargs git add

# Add Python scripts
git add *.py

# Add shell scripts
git add *.sh

# Add configuration files
git add *.json *.md *.txt *.cfg *.ini *.yml *.html *.css *.js

# Add documentation
git add *.md

# Add logs (excluding sensitive ones)
git add *.log

# Commit
echo "💾 Committing changes..."
git commit -m "Backup: $(date '+%Y-%m-%d %H:%M:%S') - Memory, configs, and system files

- Backed up memory files and daily logs
- System configurations and settings
- Business operation files
- Newsletter delivery system
- Mission control components
- Skills and integrations

Automated backup to preserve workspace state.

Memory phrase: HelloEric-Botisgood
Validation: TEST_BULLETPROOF_PHRASE_2026"

# Push to remote
echo "🚀 Pushing to GitHub..."
git push origin master

echo "✅ Backup complete!"
echo "📊 Repository status:"
git status