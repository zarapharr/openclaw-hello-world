#!/bin/bash
# Daily summarisation of SQLite messages into MEMORY.md and cleanup
WORKSPACE="/home/epharr/.openclaw/workspace"
DB="$WORKSPACE/memory/conversations.db"
MEMORY_MD="$WORKSPACE/MEMORY.md"
DATE=$(date '+%Y-%m-%d')

# Retrieve all message contents ordered by timestamp
ALL_CONTENT=$(sqlite3 "$DB" "SELECT content FROM messages ORDER BY timestamp;")
if [ -z "$ALL_CONTENT" ]; then
    exit 0
fi
# Build a concise paragraph (first 500 chars of concatenated messages)
PARAGRAPH=$(echo "$ALL_CONTENT" | tr '\n' ' ' | sed 's/  */ /g' | cut -c1-500)

# Append to MEMORY.md
echo -e "## Summary for $DATE\n$PARAGRAPH\n" >> "$MEMORY_MD"

# Delete raw rows to save space
sqlite3 "$DB" "DELETE FROM messages;"
