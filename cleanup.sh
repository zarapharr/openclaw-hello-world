#!/bin/bash
# cleanup.sh - Remove old logs and memory files to free space

WORKDIR="$(pwd)"
LOG_DIR="$WORKDIR/logs"
MEMORY_DIR="$WORKDIR/memory"

# Delete log files older than 7 days
find "$LOG_DIR" -type f -name "*.log" -mtime +7 -exec rm -f {} \;

# Delete memory markdown files older than 30 days
find "$MEMORY_DIR" -type f -name "*.md" -mtime +30 -exec rm -f {} \;

# Prune old context messages older than 2 hours
sqlite3 "$WORKDIR/memory/conversations.db" "DELETE FROM messages WHERE timestamp < datetime('now', '-2 hours');"

METRICS="$LOG_DIR/metrics.csv"
if [ -f "$METRICS" ]; then
    # Keep header line and last 8640 lines (~30 days * 288)
    (head -n 1 "$METRICS" && tail -n 8640 "$METRICS") > "$METRICS.tmp" && mv "$METRICS.tmp" "$METRICS"
fi

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Cleanup completed"