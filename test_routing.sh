#!/bin/bash

# OpenClaw Tier Routing Test
# Simulates L0 -> L1 escalation

OLLAMA_URL="http://192.168.68.61:11434/v1"
GROQ_URL="https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL="openai/gpt-oss-120b"

echo "=== OpenClaw Tier Routing Test ==="
echo ""

# Test 1: L0 Task (Simple - should use Llama 3.2)
echo "[TEST 1] L0 Task: Simple system command info"
echo "Task: What is the current time and date?"
echo "Expected: L0 (Llama 3.2) - Fast, factual"
echo ""

start_time=$(date +%s%N)
response=$(curl -s -H "Content-Type: application/json" \
    -d '{
        "model": "llama3.2:3b",
        "messages": [
            {"role": "system", "content": "You are Zara. Be concise."},
            {"role": "user", "content": "What is the current time and date? Keep it brief."}
        ],
        "stream": false
    }' \
    "$OLLAMA_URL/chat/completions" 2>/dev/null)
end_time=$(date +%s%N)
duration=$(( (end_time - start_time) / 1000000 ))

content=$(echo "$response" | grep -o '"content":"[^"]*"' | cut -d'"' -f4)
tokens=$(echo "$response" | grep -o '"total_tokens":[0-9]*' | cut -d: -f2)

echo "L0 Response: $content"
echo "Latency: ${duration}ms | Tokens: $tokens | Cost: $0.00"
echo ""
sleep 1

# Test 2: L1 Task (Complex reasoning - should escalate to GPT-OSS)
echo "[TEST 2] L1 Task: Complex reasoning"
echo "Task: Compare the pros/cons of using local LLMs vs cloud APIs for personal assistants"
echo "Expected: L1 (GPT-OSS 120B) - Detailed, nuanced"
echo ""

if [ -z "$GROQ_API_KEY" ]; then
    echo "ERROR: GROQ_API_KEY not set. Cannot test L1."
    exit 1
fi

start_time=$(date +%s%N)
response=$(curl -s -H "Authorization: Bearer $GROQ_API_KEY" \
    -H "Content-Type: application/json" \
    -d '{
        "model": "'$GROQ_MODEL'",
        "messages": [
            {"role": "system", "content": "You are Zara, a helpful assistant."},
            {"role": "user", "content": "Compare pros/cons of local LLMs vs cloud APIs for personal assistants. Be concise but thorough."}
        ],
        "stream": false,
        "max_tokens": 500
    }' \
    "$GROQ_URL" 2>/dev/null)
end_time=$(date +%s%N)
duration=$(( (end_time - start_time) / 1000000 ))

content=$(echo "$response" | grep -o '"content":"[^"]*"' | cut -d'"' -f4 | head -c 200)
tokens=$(echo "$response" | grep -o '"total_tokens":[0-9]*' | cut -d: -f2)
cost=$(echo "scale=4; $tokens * 0.0000006" | bc 2>/dev/null || echo "0.00")

echo "L1 Response: ${content}..."
echo "Latency: ${duration}ms | Tokens: $tokens | Cost: ~$$cost"
echo ""

# Test 3: Router Decision Simulation
echo "[TEST 3] Router Decision Logic"
echo "Simulating task classification..."
echo ""

tasks=(
    "Check disk space:ROUTER->L0"
    "Explain quantum computing:ROUTER->L1"
    "List files in directory:ROUTER->L0"
    "Write a Python script:ROUTER->L1"
    "Heartbeat check:ROUTER->L0"
    "Debug this error:ROUTER->L1"
)

for task in "${tasks[@]}"; do
    IFS=':' read -r description decision <<< "$task"
    echo "  '$description' -> $decision"
done

echo ""
echo "=== Routing Test Complete ==="
echo "Summary:"
echo "  L0 (Llama 3.2): Fast, free, good for system tasks"
echo "  L1 (GPT-OSS): Smarter, costs ~$0.60/1M tokens, better for reasoning"
echo ""
echo "Next: Implement automatic routing based on task complexity"