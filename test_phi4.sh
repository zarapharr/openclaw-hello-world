#!/bin/bash

OLLAMA_URL="http://192.168.68.61:11434/v1"
MODEL="phi4-mini"

echo "=== Testing Phi-4 Mini (L0 Candidate) ==="
echo ""

# Test 1: Simple factual question (where Llama 3.2 failed)
echo "[Test 1] Factual question (Llama 3.2 failed this)"
start=$(date +%s%N)
response=$(curl -s -H "Content-Type: application/json" \
    -d '{"model": "'$MODEL'", "messages": [{"role": "user", "content": "What day of the week is it? Answer with just the day name."}], "stream": false}' \
    "$OLLAMA_URL/chat/completions")
end=$(date +%s%N)
duration=$(( (end - start) / 1000000 ))

content=$(echo "$response" | grep -o '"content":"[^"]*"' | cut -d'"' -f4)
tokens=$(echo "$response" | grep -o '"total_tokens":[0-9]*' | cut -d: -f2)

echo "Response: $content"
echo "Latency: ${duration}ms | Tokens: $tokens"
echo ""

# Test 2: System command knowledge
echo "[Test 2] System task knowledge"
start=$(date +%s%N)
response=$(curl -s -H "Content-Type: application/json" \
    -d '{"model": "'$MODEL'", "messages": [{"role": "user", "content": "How do I check disk space on Linux? Give the command only."}], "stream": false}' \
    "$OLLAMA_URL/chat/completions")
end=$(date +%s%N)
duration=$(( (end - start) / 1000000 ))

content=$(echo "$response" | grep -o '"content":"[^"]*"' | cut -d'"' -f4)
echo "Response: $content"
echo "Latency: ${duration}ms"
echo ""

# Test 3: Heartbeat-style check
echo "[Test 3] Structured response (heartbeat format)"
start=$(date +%s%N)
response=$(curl -s -H "Content-Type: application/json" \
    -d '{"model": "'$MODEL'", "messages": [{"role": "user", "content": "Status check. Respond with exactly: STATUS: OK"}], "stream": false}' \
    "$OLLAMA_URL/chat/completions")
end=$(date +%s%N)
duration=$(( (end - start) / 1000000 ))

content=$(echo "$response" | grep -o '"content":"[^"]*"' | cut -d'"' -f4)
echo "Response: $content"
echo "Latency: ${duration}ms"
echo ""

echo "=== Phi-4 Mini Test Complete ==="
echo ""
echo "Comparison with Llama 3.2 3B:"
echo "  - Should be faster than 6168ms"
echo "  - Should answer factually (not hallucinate)"
echo "  - Better for system/structured tasks"