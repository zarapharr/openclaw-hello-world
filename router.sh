#!/bin/bash
# Token optimisation tweaks
MAX_EXCHANGES=5
# router.sh - Intelligent model routing with context compression and budget enforcement
# Usage: ./router.sh <thread_id> <user_message> [force_tier]

THREAD_ID=$1
USER_MSG=$2
FORCE_TIER=$3
WORKSPACE="/home/epharr/.openclaw/workspace"

# Validate inputs
if [ -z "$THREAD_ID" ] || [ -z "$USER_MSG" ]; then
    echo "Error: Missing arguments"
    echo "Usage: $0 <thread_id> <user_message> [force_tier]"
    exit 1
fi

# Rate limiting (5 seconds between calls per thread)
RATE_LIMIT_FILE="/tmp/openclaw_rate_${THREAD_ID}"
if [ -f "$RATE_LIMIT_FILE" ]; then
    LAST=$(cat "$RATE_LIMIT_FILE")
    NOW=$(date +%s)
    DIFF=$((NOW - LAST))
    if [ $DIFF -lt 5 ]; then
        sleep $((5 - DIFF))
    fi
fi
date +%s > "$RATE_LIMIT_FILE"

# Cache lookup for static responses
CACHE_FILE="$WORKSPACE/cache/responses.json"
if [ -f "$CACHE_FILE" ]; then
    CACHE_RESP=$(jq -r --arg msg "$USER_MSG" '.[$msg] // empty' "$CACHE_FILE")
    if [ -n "$CACHE_RESP" ]; then
        echo "$CACHE_RESP"
        exit 0
    fi
fi

# Guard max exchanges per thread
EXCHANGES_COUNT=$(sqlite3 "$WORKSPACE/memory/conversations.db" "SELECT COUNT(*) FROM messages WHERE thread_id='$THREAD_ID';")
if [ $EXCHANGES_COUNT -ge $((MAX_EXCHANGES*2)) ]; then
    echo "Error: Maximum exchanges ($MAX_EXCHANGES) reached for thread $THREAD_ID."
    exit 1
fi


# Simple query fallback and budget guard
SIMPLE_QUERY_MAX_LEN=10
SECOND_TIER_MAX=30
if [ -n "$FORCE_TIER" ]; then
    TIER=$FORCE_TIER
else
    # Check budget status first
    BUDGET_CHECK=$("$WORKSPACE/budgetd.sh" check "L1" 1200)
    if [ "$BUDGET_CHECK" = "ALLOW_WARNING" ]; then
        # Token spend >75% of budget, tighten limits
        SIMPLE_QUERY_MAX_LEN=5
        TIER="L0"
        WARNING="⚠️ Budget at 75%+ of daily limit (token guard active)"
    else
        MSG_LEN=$(echo "$USER_MSG" | wc -c)
        if [ $MSG_LEN -le $SIMPLE_QUERY_MAX_LEN ]; then
            TIER="L0"
            WARNING=""
        elif [ $MSG_LEN -le $SECOND_TIER_MAX ]; then
            TIER="L0"
            WARNING=""
        else
            case "$BUDGET_CHECK" in
                EXCEEDED_DAILY|EXCEEDED_MONTHLY)
                    TIER="L0"
                    WARNING="⚠️ BUDGET EXCEEDED: Running on local Phi-4 Mini (Daily limit: ~$0.33)"
                    ;;
                *)
                    TIER="L1"
                    WARNING=""
                    ;;
            esac
        fi
    fi
fi

# Get compressed context from contextd
CONTEXT=$("$WORKSPACE/contextd.sh" get-context "$THREAD_ID" "$USER_MSG")

# Check if contextd failed
if [ $? -ne 0 ] || [ -z "$CONTEXT" ]; then
    echo "Error: Failed to retrieve context"
    exit 1
fi

case $TIER in
    L0|ollama|local)
        # Local Phi-4 Mini via Ollama (FREE)
        RESPONSE=$(curl -s http://192.168.68.61:11434/api/chat \
            -d "{
                \"model\": \"phi4-mini\",
                \"messages\": $CONTEXT,
                \"stream\": false,
                \"options\": {
                    \"temperature\": 0.7
                }
            }" 2>/dev/null | jq -r '.message.content // empty')
        
        if [ -z "$RESPONSE" ]; then
            RESPONSE="Error: Local L0 model (Phi-4 Mini) failed to respond. Check Ollama at 192.168.68.61:11434"
        else
            # Prepend warning if budget was exceeded
            [ -n "$WARNING" ] && RESPONSE="$WARNING\n\n$RESPONSE"
        fi
        ;;
        
    L1|groq)
        # Groq with correct model path and fallback to L0 on error
        MODEL_ID="openai/gpt-oss-120b"  # FIXED: Full path from diagnostic
        
        API_RESPONSE=$(curl -s https://api.groq.com/openai/v1/chat/completions \
            -H "Authorization: Bearer $GROQ_API_KEY" \
            -H "Content-Type: application/json" \
            -d "{
                \"model\": \"$MODEL_ID\",
                \"messages\": $CONTEXT,
                \"max_tokens\": 800,
                \"temperature\": 0.7
            }" 2>/dev/null)
        
        # Check for Groq errors
        ERROR_MSG=$(echo "$API_RESPONSE" | jq -r '.error.message // empty')
        if [ -n "$ERROR_MSG" ]; then
            RESPONSE="Error: Groq API - $ERROR_MSG\n\nFalling back to L0 (Phi-4 Mini)..."
            # Automatic fallback to L0
            sleep 1
            L0_RESPONSE=$(curl -s http://192.168.68.61:11434/api/chat \
                -d "{
                    \"model\": \"phi4-mini\",
                    \"messages\": $CONTEXT,
                    \"stream\": false,
                    \"options\": {
                        \"temperature\": 0.7
                    }
                }" 2>/dev/null | jq -r '.message.content // empty')
            
            if [ -n "$L0_RESPONSE" ]; then
                RESPONSE="$RESPONSE\n\n$L0_RESPONSE"
            else
                RESPONSE="$RESPONSE\n\nL0 Fallback also failed."
            fi
        else
            RESPONSE=$(echo "$API_RESPONSE" | jq -r '.choices[0].message.content // empty')
            TOKENS_USED=$(echo "$API_RESPONSE" | jq -r '.usage.total_tokens // 0')
            PROMPT_TOKENS=$(echo "$API_RESPONSE" | jq -r '.usage.prompt_tokens // 0')
            COMPLETION_TOKENS=$(echo "$API_RESPONSE" | jq -r '.usage.completion_tokens // 0')
            
            # Record actual spend
            if [ "$TOKENS_USED" -gt 0 ]; then
                "$WORKSPACE/budgetd.sh" spend "L1" "$TOKENS_USED" "$THREAD_ID" >/dev/null
            fi
            
            # Append warning if budget is running low
            [ -n "$WARNING" ] && RESPONSE="$WARNING\n\n$RESPONSE"
        fi
        ;;
        
    L2|claude|sonnet)
        RESPONSE="Error: L2 (Claude Sonnet) not yet configured. Use L0 or L1."
        ;;
        
    *)
        RESPONSE="Error: Unknown tier '$TIER'. Valid options: L0, L1, L2"
        ;;
esac

# Store the exchange in context manager (async to not block response)
    ("$WORKSPACE/contextd.sh" store-exchange "$THREAD_ID" "$USER_MSG" "$RESPONSE") &
    # Append brief summary to MEMORY.md (first sentence of response)
    SUMMARY=$(echo "$RESPONSE" | grep -o '^[^.]*\.' | head -n1 | tr -d '\n')
    echo "[$(date '+%Y-%m-%d %H:%M')] Thread $THREAD_ID: $USER_MSG => $SUMMARY" >> "$WORKSPACE/MEMORY.md"

# Output response
echo -e "$RESPONSE"