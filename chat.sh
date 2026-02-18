#!/bin/bash

# OpenClaw Chat Interface - Simple Version
GROQ_URL="https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL="openai/gpt-oss-120b"

echo "=== OpenClaw Chat Interface ==="
echo "Model: GPT-OSS 120B (L1) via Groq"
echo "Type 'exit' to quit | 'status' for budget"
echo ""

TOTAL_TOKENS=0

while true; do
    echo "You:"
    read -p "> " user_input
    
    if [ "$user_input" == "exit" ]; then
        echo ""
        echo "Session complete. Total tokens: $TOTAL_TOKENS"
        echo "Estimated cost: $(echo "scale=4; $TOTAL_TOKENS * 0.0000006" | bc 2>/dev/null || echo "unknown") USD"
        exit 0
    fi
    
    if [ "$user_input" == "status" ]; then
        echo "Tokens used: $TOTAL_TOKENS | Budget: $4.00/day"
        continue
    fi
    
    if [ -z "$user_input" ]; then
        continue
    fi
    
    echo "Zara is thinking..."
    
    # Call API
    response=$(curl -s \
        -H "Authorization: Bearer $GROQ_API_KEY" \
        -H "Content-Type: application/json" \
        -d "{
            \"model\": \"$GROQ_MODEL\",
            \"messages\": [
                {\"role\": \"system\", \"content\": \"You are Zara. Be helpful and concise.\"},
                {\"role\": \"user\", \"content\": \"$user_input\"}
            ],
            \"max_tokens\": 500
        }" \
        "$GROQ_URL")
    
    # Extract content
    content=$(echo "$response" | grep -o '"content":"[^"]*"' | head -1 | sed 's/"content":"//;s/"$//' | sed 's/\\n/\n/g')
    
    # Extract tokens
    tokens=$(echo "$response" | grep -o '"total_tokens":[0-9]*' | cut -d: -f2)
    if [ -z "$tokens" ]; then
        tokens=0
    fi
    
    TOTAL_TOKENS=$((TOTAL_TOKENS + tokens))
    
    # Display
    echo ""
    echo "Zara:"
    echo "$content"
    echo ""
    if [ $tokens -gt 0 ]; then
        echo "[$tokens tokens]"
    else
        echo "[Error: No response]"
    fi
    echo ""
done