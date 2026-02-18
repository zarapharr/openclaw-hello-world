#!/bin/bash

OLLAMA_URL="http://192.168.68.61:11434/v1"
MODEL="phi4-mini"
LOG_DIR="logs"
HEARTBEAT_LOG="${LOG_DIR}/heartbeat.log"
METRICS_LOG="${LOG_DIR}/metrics.csv"
SESSION_ID=$(cat .session_id 2>/dev/null || echo "unknown")
TEST_PROMPT="Status check"

mkdir -p "$LOG_DIR"

TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')
EPOCH=$(date +%s)

log() {
    echo "[$TIMESTAMP] $1" | tee -a "$HEARTBEAT_LOG"
}

check_health() {
    local start_time=$(date +%s%N)
    local response=$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 "${OLLAMA_URL}/models" 2>/dev/null)
    local end_time=$(date +%s%N)
    local latency=$(( (end_time - start_time) / 1000000 ))
    if [ "$response" == "200" ]; then
        echo "UP|$latency"
    else
        echo "DOWN|$latency"
    fi
}

test_inference() {
    local start_time=$(date +%s%N)
    local result=$(curl -s --max-time 30 -H "Content-Type: application/json" -d "{\"model\": \"$MODEL\", \"messages\": [{\"role\": \"user\", \"content\": \"$TEST_PROMPT\"}], \"stream\": false, \"max_tokens\": 50}" "${OLLAMA_URL}/chat/completions" 2>/dev/null)
    local end_time=$(date +%s%N)
    local latency=$(( (end_time - start_time) / 1000000 ))
    if echo "$result" | grep -q '"choices"'; then
        local tokens=$(echo "$result" | grep -o '"total_tokens":[0-9]*' | cut -d: -f2)
        echo "SUCCESS|$latency|$tokens"
    else
        echo "FAILED|$latency|0"
    fi
}

check_disk() {
    local usage=$(df . | tail -1 | awk '{print $5}' | sed 's/%//')
    if [ "$usage" -gt 90 ]; then
        echo "WARNING"
    else
        echo "OK"
    fi
}

log "--- Heartbeat Check ---"

HEALTH=$(check_health)
HEALTH_STATUS=$(echo "$HEALTH" | cut -d'|' -f1)
HEALTH_LATENCY=$(echo "$HEALTH" | cut -d'|' -f2)

if [ "$HEALTH_STATUS" == "UP" ]; then
    log "✓ Ollama API: UP (${HEALTH_LATENCY}ms)"
else
    log "✗ Ollama API: DOWN (timeout after ${HEALTH_LATENCY}ms)"
fi

INFERENCE=$(test_inference)
INF_STATUS=$(echo "$INFERENCE" | cut -d'|' -f1)
INF_LATENCY=$(echo "$INFERENCE" | cut -d'|' -f2)
INF_TOKENS=$(echo "$INFERENCE" | cut -d'|' -f3)

if [ "$INF_STATUS" == "SUCCESS" ]; then
    log "✓ Model inference: SUCCESS (${INF_LATENCY}ms, ${INF_TOKENS} tokens)"
else
    log "✗ Model inference: FAILED (${INF_LATENCY}ms)"
fi

DISK_STATUS=$(check_disk)
if [ "$DISK_STATUS" == "OK" ]; then
    log "✓ Disk space: OK"
else
    log "⚠ Disk space: WARNING (>90% full)"
fi

echo "$TIMESTAMP,$EPOCH,$SESSION_ID,$HEALTH_STATUS,$HEALTH_LATENCY,$INF_STATUS,$INF_LATENCY,$INF_TOKENS" >> "$METRICS_LOG"

recent_calls=$(tail -n 288 "$METRICS_LOG" 2>/dev/null | wc -l)
avg_latency=$(tail -n 288 "$METRICS_LOG" 2>/dev/null | awk -F, '{sum+=$8; count++} END {if(count>0) printf "%.0f", sum/count}')
error_count=$(tail -n 288 "$METRICS_LOG" 2>/dev/null | grep -c "FAILED\|DOWN")
log "Session stats (24h): $recent_calls checks, avg ${avg_latency}ms latency, $error_count errors"

log "Heartbeat complete"
log ""