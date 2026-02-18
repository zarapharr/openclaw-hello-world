#!/bin/bash

# Test Groq GPT-OSS 120B connectivity
# Usage: ./test_groq.sh

GROQ_URL="https://api.groq.com/openai/v1/chat/completions"
MODEL="openai/gpt-oss-120b"
API_KEY="${GROQ_API_KEY}"

echo "=== Testing Groq GPT-OSS 120B ==="

if [ -z "$API_KEY" ]; then
    echo "ERROR: GROQ_API_KEY not set"
    echo "Run: export GROQ_API_KEY='your_key_here'"
    exit 1
fi

echo "API Key: ${API_KEY:0:10}... (masked)"

# Test 1: Simple ping
echo ""
echo "[Test 1] Simple ping..."
response=$(curl -s -w "\n%{http_code}" \
    -H "Authorization: Bearer $API_KEY" \
    -H "Content-Type: application/json" \
    -d '{
        "model": "'$MODEL'",
        "messages": [
            {"role": "system", "content": "You are Zara, a helpful assistant."},
            {"role": "user", "content": "Say Groq test passed"}
        ],
        "max_tokens": 50
    }' \
    "$GROQ_URL")

http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | sed '$d')

if [ "$http_code" == "200" ]; then
    content=$(echo "$body" | grep -o '"content":"[^"]*"' | head -1)
    echo "✓ Groq API: UP"
    echo "✓ Response: $content"
else
    echo "✗ Groq API: FAILED (HTTP $http_code)"
    echo "Response: $body"
    exit 1
fi

# Test 2: Cost check
echo ""
echo "[Test 2] Checking cost tracking..."
# Groq returns usage info
tokens=$(echo "$body" | grep -o '"total_tokens":[0-9]*' | cut -d: -f2)
if [ -n "$tokens" ]; then
    echo "✓ Tokens used: $tokens"
    # GPT-OSS 120B: $0.60 per 1M output tokens = $0.0000006 per token
    # Rough cost: tokens * 0.0000006
    echo "✓ Estimated cost: ~$0.000$(($tokens * 6))"
else
    echo "⚠ Could not extract token count"
fi

echo ""
echo "=== Groq Test Complete ==="
echo "GPT-OSS 120B is ready as L1"