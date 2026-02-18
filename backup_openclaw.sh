#!/usr/bin/env bash
# Daily backup of the entire OpenClaw instance
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
DEST="/home/epharr/.openclaw/backups"
mkdir -p "$DEST"
# Archive the whole .openclaw directory (config, workspace, etc.)
# -C to change to the parent of .openclaw so the tar contains the folder name
cd /home/epharr && tar -czf "$DEST/openclaw_backup_${TIMESTAMP}.tar.gz" .openclaw
# Optional: keep only the most recent 30 backups
ls -1t "$DEST"/openclaw_backup_*.tar.gz | tail -n +31 | xargs -r rm --
