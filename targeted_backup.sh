#!/bin/bash
# Targeted backup for essential OpenClaw files

echo "🔄 Starting targeted backup process..."

cd /home/epharr/.openclaw/workspace

# Remove embedded repos first
git rm --cached factory-floor-mission-control mission-control 2>/dev/null || true

# Add essential identity and configuration files
echo "📤 Adding core files..."
git add AGENTS.md BOOTSTRAP.md HEARTBEAT.md IDENTITY.md MEMORY.md README.md SOUL.md TOOLS.md USER.md

# Add memory directory (excluding backups)
echo "📤 Adding memory files..."
git add memory/*.md memory/*.json 2>/dev/null || true

# Add key business systems
echo "📤 Adding business systems..."
git add bodypulse*.py bodypulse*.json bodypulse*.md 2>/dev/null || true
git add cedar_ridge*.py cedar*.json cedar*.md 2>/dev/null || true
git add farm_*.py farm_*.json farm_*.md 2>/dev/null || true

# Add email and newsletter systems
echo "📤 Adding email systems..."
git add *email*.py *email*.json *email*.md *email*.log 2>/dev/null || true
git add *newsletter*.py *newsletter*.md *newsletter*.html *newsletter*.txt 2>/dev/null || true
git add *daily_circuit*.py *daily_circuit*.md *daily_circuit*.json 2>/dev/null || true

# Add mission control files
echo "📤 Adding mission control..."
git add *mission_control*.py *mission_control*.html *mission_control*.js *mission_control*.md 2>/dev/null || true

# Add skills directory (key files only)
echo "📤 Adding skills..."
git add skills/*/SKILL.md skills/*/*.py skills/*/*.json 2>/dev/null || true

# Add backup and validation systems
echo "📤 Adding backup systems..."
git add *backup*.py *backup*.md *validation*.py *validation*.md 2>/dev/null || true
git add *bulletproof*.py *bulletproof*.md 2>/dev/null || true

# Add configuration files
echo "📤 Adding configurations..."
git add *.json *.cfg *.ini 2>/dev/null || true
git add telegram_*.cfg telegram_*.log 2>/dev/null || true

# Add key scripts
echo "📤 Adding scripts..."
git add *.sh 2>/dev/null || true
git add send_*.py start_*.py setup_*.py 2>/dev/null || true

# Commit
echo "💾 Committing changes..."
git commit -m "Backup: $(date '+%Y-%m-%d %H:%M:%S') - Essential workspace files

- Core identity and configuration files
- Memory and daily logs
- Business operation systems (BodyPulse, Cedar Ridge)
- Email delivery and newsletter systems
- Mission control components
- Skills and integrations
- Backup and validation systems

Memory phrase: HelloEric-Botisgood
Validation: TEST_BULLETPROOF_PHRASE_2026"

# Push to remote
echo "🚀 Pushing to GitHub..."
git push origin master

echo "✅ Targeted backup complete!"
echo "📊 Repository status:"
git status --porcelain | wc -l | xargs echo "Files remaining:"

# Show last commit
echo "📋 Last commit:"
git log --oneline -1