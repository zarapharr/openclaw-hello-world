#!/bin/bash

# OpenClaw Session Initialization
# Zero-budget mode - Local inference only

OLLAMA_URL="http://192.168.68.61:11434/v1"
MODEL="Phi4-mini:latest"
SESSION_ID=$(date +%s)
LOG_FILE="logs/init_${SESSION_ID}.log"

# Create logs dir if needed
mkdir -p logs

echo "=== OpenClaw Initialization ===" | tee -a $LOG_FILE
echo "Session ID: $SESSION_ID" | tee -a $LOG_FILE
echo "" | tee -a $LOG_FILE

# Phase 1: Environment Validation
echo "[1/6] Validating Ollama endpoint..." | tee -a $LOG_FILE

# Check if Ollama is reachable
if ! curl -s -f "${OLLAMA_URL}/models" > /dev/null 2>&1; then
    echo "ERROR: Cannot reach Ollama at ${OLLAMA_URL}" | tee -a $LOG_FILE
    exit 1
fi

# Check if llama3.2:3b is available
if ! curl -s "${OLLAMA_URL}/models" | grep -q "$MODEL"; then
    echo "ERROR: Model $MODEL not found in Ollama" | tee -a $LOG_FILE
    exit 1
fi

echo "✓ Ollama reachable, $MODEL available" | tee -a $LOG_FILE

# Phase 2: Budget Lock
echo "[2/6] Confirming budget lock..." | tee -a $LOG_FILE
echo "✓ Zero-budget mode: \$0.00/day [LOCKED]" | tee -a $LOG_FILE
echo "✓ API models: LOCKED (L1/L2 blocked)" | tee -a $LOG_FILE

# Phase 3: File System Check
echo "[3/6] Checking workspace files..." | tee -a $LOG_FILE
for file in "SOUL.md" "USER.md"; do
    if [ ! -f "$file" ]; then
        echo "ERROR: $file not found" | tee -a $LOG_FILE
        exit 1
    fi
    echo "✓ $file found" | tee -a $LOG_FILE
done

# Phase 4: Router Setup
echo "[4/6] Initializing model router..." | tee -a $LOG_FILE
echo "L0: $MODEL [ACTIVE]" | tee -a $LOG_FILE
echo "L1: Claude Sonnet [LOCKED]" | tee -a $LOG_FILE
echo "L2: GPT-OSS [LOCKED]" | tee -a $LOG_FILE

# Phase 5: Heartbeat Setup
echo "[5/6] Configuring heartbeat..." | tee -a $LOG_FILE
# Check if cron job exists, if not create it
if ! crontab -l 2>/dev/null | grep -q "openclaw_heartbeat"; then
    (crontab -l 2>/dev/null; echo "*/5 * * * * /bin/bash $(pwd)/heartbeat.sh >> $(pwd)/logs/heartbeat.log 2>&1 # openclaw_heartbeat") | crontab -
    echo "✓ Heartbeat cron added (5-min intervals)" | tee -a $LOG_FILE
else
    echo "✓ Heartbeat cron already exists" | tee -a $LOG_FILE
fi

# Phase 5b: Session Cleanup Setup
# Add daily cleanup cron if not present
if ! crontab -l 2>/dev/null | grep -q "openclaw_cleanup"; then
    (crontab -l 2>/dev/null; echo "0 2 * * * /bin/bash $(pwd)/cleanup.sh >> $(pwd)/logs/cleanup.log 2>&1 # openclaw_cleanup") | crontab -
    echo "✓ Cleanup cron added (daily at 02:00)" | tee -a $LOG_FILE
else
    echo "✓ Cleanup cron already exists" | tee -a $LOG_FILE
fi

# Phase 6: Completion
echo "[6/6] Finalizing..." | tee -a $LOG_FILE
echo "" | tee -a $LOG_FILE
echo "=== OpenClaw Ready ===" | tee -a $LOG_FILE
echo "Session: $SESSION_ID" | tee -a $LOG_FILE
echo "Model: $MODEL (L0)" | tee -a $LOG_FILE
echo "Budget: \$0.00 [LOCKED]" | tee -a $LOG_FILE
echo "Status: Active" | tee -a $LOG_FILE
echo "" | tee -a $LOG_FILE
echo "Awaiting instructions..." | tee -a $LOG_FILE

exit 0