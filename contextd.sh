#!/bin/bash
DB_PATH="/home/epharr/.openclaw/workspace/memory/conversations.db"
MAX_PAIRS=2

init_db() {
    mkdir -p "$(dirname "$DB_PATH")"
    sqlite3 "$DB_PATH" "CREATE TABLE IF NOT EXISTS threads (thread_id TEXT PRIMARY KEY, summary TEXT);" 2>/dev/null
    sqlite3 "$DB_PATH" "CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, thread_id TEXT, role TEXT, content TEXT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP);" 2>/dev/null
}

get_context() {
    local thread_id="$1"
    local current_message="$2"
    init_db
    sqlite3 "$DB_PATH" "INSERT OR IGNORE INTO threads (thread_id) VALUES (\"$thread_id\");" 2>/dev/null
    local system_content="Zara: OpenClaw AI. Rules: 1) Concise 2) Route L0/L1 smartly 3) Budget: \$0.33/day 4) Remember prefs."
    local sys_json=$(echo "$system_content" | jq -Rs .)
    local cur_json=$(echo "$current_message" | jq -Rs .)
    echo "[{\"role\": \"system\", \"content\": $sys_json}, {\"role\": \"user\", \"content\": $cur_json}]"
}

store_exchange() {
    local thread_id="$1"
    local user_msg="$2"
    local assistant_msg="$3"
    init_db
    local u=$(echo "$user_msg" | sed 's/"/\\"/g')
    local a=$(echo "$assistant_msg" | sed 's/"/\\"/g')
    sqlite3 "$DB_PATH" "INSERT INTO messages (thread_id, role, content) VALUES (\"$thread_id\", \"user\", \"$u\");" 2>/dev/null
    sqlite3 "$DB_PATH" "INSERT INTO messages (thread_id, role, content) VALUES (\"$thread_id\", \"assistant\", \"$a\");" 2>/dev/null
}

case $1 in
    get-context) get_context "$2" "$3" ;;
    store-exchange) store_exchange "$2" "$3" "$4" ;;
    *) echo "Usage: $0 get-context <thread> [msg] | store-exchange <thread> <user> <assistant>" ;;
esac