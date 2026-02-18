#!/bin/bash
# budgetd.sh - High-precision atomic budget tracking (tenths of cents)

DB_PATH="/home/epharr/.openclaw/workspace/memory/budget.db"
MONTHLY_BUDGET_TENTHS=10000
DAILY_BUDGET_TENTHS=330

init_db() {
    mkdir -p "$(dirname "$DB_PATH")"
    sqlite3 "$DB_PATH" "CREATE TABLE IF NOT EXISTS spending (date TEXT PRIMARY KEY, day_tenths INTEGER DEFAULT 0, month_tenths INTEGER DEFAULT 0, last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP);"
    sqlite3 "$DB_PATH" "CREATE TABLE IF NOT EXISTS transactions (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP, model TEXT, tokens INTEGER, cost_tenths INTEGER, thread_id TEXT);"
}

get_cost_tenths() {
    local model=$1
    local tokens=$2
    case $model in
        L1|groq|gpt-oss) echo $(( (tokens * 6 + 5000) / 10000 )) ;;
        L2|claude|sonnet) echo $(( (tokens * 3 + 500) / 1000 )) ;;
        L0|ollama|phi4) echo 0 ;;
        *) echo 1 ;;
    esac
}

format_currency() {
    local tenths=$1
    local cents=$((tenths / 10))
    local frac=$((tenths % 10))
    echo "$cents.$frac"
}

check_budget() {
    local model=$1
    local estimated_tokens=${2:-1000}
    [ "$model" = "L0" ] || [ "$model" = "ollama" ] && { echo "ALLOW"; return 0; }
    init_db
    local today=$(date +%Y-%m-%d)
    local cost=$(get_cost_tenths "$model" "$estimated_tokens")
    local current_day=$(sqlite3 "$DB_PATH" "SELECT COALESCE(day_tenths,0) FROM spending WHERE date='$today';")
    local current_month=$(sqlite3 "$DB_PATH" "SELECT COALESCE(month_tenths,0) FROM spending WHERE date='$today';")
    [ -z "$current_day" ] && current_day=0
    [ -z "$current_month" ] && current_month=0
    
    if [ $((current_day + cost)) -gt $DAILY_BUDGET_TENTHS ]; then
        echo "EXCEEDED_DAILY"
        return 1
    fi
    if [ $((current_month + cost)) -gt $MONTHLY_BUDGET_TENTHS ]; then
        echo "EXCEEDED_MONTHLY"
        return 1
    fi
    if [ $((current_day * 100 / DAILY_BUDGET_TENTHS)) -gt 75 ]; then
        echo "ALLOW_WARNING"
    else
        echo "ALLOW"
    fi
}

record_spend() {
    local model=$1
    local tokens=$2
    local thread_id=$3
    local today=$(date +%Y-%m-%d)
    local cost=$(get_cost_tenths "$model" "$tokens")
    init_db
    sqlite3 "$DB_PATH" "INSERT OR IGNORE INTO spending (date, day_tenths, month_tenths) VALUES ('$today', 0, 0);"
    sqlite3 "$DB_PATH" "UPDATE spending SET day_tenths = day_tenths + $cost, month_tenths = month_tenths + $cost, last_updated = CURRENT_TIMESTAMP WHERE date='$today';"
    sqlite3 "$DB_PATH" "INSERT INTO transactions (model, tokens, cost_tenths, thread_id) VALUES ('$model', $tokens, $cost, '$thread_id');"
    echo "Recorded: $(format_currency $cost)¢ for $tokens tokens"
}

get_status() {
    init_db
    local today=$(date +%Y-%m-%d)
    local day_tenths=$(sqlite3 "$DB_PATH" "SELECT COALESCE(day_tenths,0) FROM spending WHERE date='$today';")
    local month_tenths=$(sqlite3 "$DB_PATH" "SELECT COALESCE(month_tenths,0) FROM spending WHERE date='$today';")
    [ -z "$day_tenths" ] && day_tenths=0
    [ -z "$month_tenths" ] && month_tenths=0
    
    local day_cents=$(format_currency $day_tenths)
    local month_cents=$(format_currency $month_tenths)
    local day_pct=$((day_tenths * 100 / DAILY_BUDGET_TENTHS))
    local month_pct=$((month_tenths * 100 / MONTHLY_BUDGET_TENTHS))
    
    echo "Daily: ${day_cents}¢/33.0¢ (${day_pct}%)"
    echo "Monthly: ${month_cents}¢/1000.0¢ (${month_pct}%)"
    echo "Remaining today: $(format_currency $((DAILY_BUDGET_TENTHS - day_tenths)))¢"
    echo ""
    echo "Recent transactions:"
    sqlite3 "$DB_PATH" "SELECT time(timestamp), model, tokens, printf('%.1f¢',cost_tenths/10.0) FROM transactions WHERE date(timestamp)=date('now') ORDER BY timestamp DESC LIMIT 3;" 2>/dev/null || echo "None"
}

reset_budget() {
    local today=$(date +%Y-%m-%d)
    init_db
    sqlite3 "$DB_PATH" "DELETE FROM spending WHERE date='$today';"
    sqlite3 "$DB_PATH" "DELETE FROM transactions WHERE date(timestamp)=date('now');"
    echo "Reset complete"
}

case $1 in
    check) check_budget "$2" "$3" ;;
    spend) record_spend "$2" "$3" "$4" ;;
    status) get_status ;;
    reset) reset_budget ;;
    *) echo "Usage: $0 check|spend|status|reset" ;;
esac
