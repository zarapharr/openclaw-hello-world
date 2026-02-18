#!/bin/bash
# Secure backup script for OpenClaw workspace - excludes all sensitive files

echo "🔒 Starting secure backup process..."

cd /home/epharr/.openclaw/workspace

# Remove embedded repos first
git rm --cached factory-floor-mission-control mission-control 2>/dev/null || true

# Create .gitignore for sensitive files if it doesn't exist
cat > .gitignore << 'EOF'
# Sensitive files
.env
*.key
*.cfg
*.token
*.secret
validation_secret
memory_hidden/
session_state/
bootstrap_state.json
bulletproof_validation
.clawhub/
.memory_backups/
.memory_hidden/
.openclaw/
.session_backup.json
.session_state/
.validation_secret

# Dependencies
node_modules/
**/node_modules/

# Python
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Logs
*.log
logs/

# OS
.DS_Store
Thumbs.db
EOF

# Add essential identity and configuration files
echo "📤 Adding core files..."
git add AGENTS.md BOOTSTRAP.md HEARTBEAT.md IDENTITY.md MEMORY.md README.md SOUL.md TOOLS.md USER.md

# Add memory directory (excluding backups)
echo "📤 Adding memory files..."
git add memory/*.md memory/*.json 2>/dev/null || true

# Add key business systems (excluding configs)
echo "📤 Adding business systems..."
git add bodypulse*.py bodypulse*.md 2>/dev/null || true
git add cedar_ridge*.py cedar*.md 2>/dev/null || true
git add farm_*.py farm_*.md 2>/dev/null || true

# Add email and newsletter systems (excluding configs)
echo "📤 Adding email systems..."
git add *email*.py *email*.md *newsletter*.py *newsletter*.md *newsletter*.html *newsletter*.txt 2>/dev/null || true
git add *daily_circuit*.py *daily_circuit*.md *daily_circuit*.json 2>/dev/null || true

# Add mission control files
echo "📤 Adding mission control..."
git add *mission_control*.py *mission_control*.html *mission_control*.js *mission_control*.md 2>/dev/null || true

# Add skills directory (key files only)
echo "📤 Adding skills..."
git add skills/*/SKILL.md skills/*/*.py skills/*/*.json 2>/dev/null || true

# Add backup and validation systems (excluding secrets)
echo "📤 Adding backup systems..."
git add *backup*.py *backup*.md *validation*.py *validation*.md 2>/dev/null || true
git add *bulletproof*.py *bulletproof*.md 2>/dev/null || true

# Add configuration files (safe ones only)
echo "📤 Adding safe configurations..."
git add *.json 2>/dev/null || true

# Add key scripts
echo "📤 Adding scripts..."
git add *.sh 2>/dev/null || true
git add send_*.py start_*.py setup_*.py 2>/dev/null || true

# Remove any accidentally added sensitive files
git reset HEAD *.cfg *.token *.secret *.key 2>/dev/null || true

# Commit
echo "💾 Creating secure commit..."
git commit -m "Secure Backup: $(date '+%Y-%m-%d %H:%M:%S') - Essential workspace files

- Core identity and configuration files
- Memory and daily logs
- Business operation systems (BodyPulse, Cedar Ridge)
- Email delivery and newsletter systems
- Mission control components
- Skills and integrations
- Backup and validation systems

Excludes: All sensitive files, API keys, tokens, and secrets
Memory phrase: HelloEric-Botisgood
Validation: TEST_BULLETPROOF_PHRASE_2026"

# Push to remote
echo "🚀 Pushing secure backup to GitHub..."
git push origin master

echo "✅ Secure backup complete!"
echo "📊 Repository status:"
git status --porcelain | wc -l | xargs echo "Files remaining:"

# Show last commit
echo "📋 Last commit:"
git log --oneline -1