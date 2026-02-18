#!/bin/bash
echo "=== OpenClaw Diagnostic Report ==="
echo "Timestamp: $(date)"
echo ""

echo "=== 1. FILE SIZES (Token Estimates) ==="
for file in SOUL.md USER.md; do
    if [ -f "$file" ]; then
        chars=$(wc -c < "$file")
        # Rough estimate: 1 token ≈ 4 characters
        tokens=$((chars / 4))
        echo "$file: $chars chars (~$tokens tokens)"
    else
        echo "$file: NOT FOUND"
    fi
done
echo ""

echo "=== 2. CONTEXT OUTPUT STRUCTURE ==="
TEST_CONTEXT=$(./contextd.sh get-context "diag_test_$(date +%s)" "Diagnostic message")
echo "Total characters: $(echo "$TEST_CONTEXT" | wc -c)"
echo "JSON items in array: $(echo "$TEST_CONTEXT" | jq '. | length')"
echo ""
echo "First 500 chars of context:"
echo "$TEST_CONTEXT" | head -c 500
echo ""
echo ""

echo "=== 3. JSON VALIDATION ==="
if echo "$TEST_CONTEXT" | jq . > /dev/null 2>&1; then
    echo "✓ Valid JSON"
    echo "Structure breakdown:"
    echo "$TEST_CONTEXT" | jq 'map({role: .role, content_length: (.content | length)})'
else
    echo "✗ INVALID JSON"
    echo "Raw output:"
    echo "$TEST_CONTEXT"
fi
echo ""

echo "=== 4. GROQ MODEL AVAILABILITY ==="
if [ -n "$GROQ_API_KEY" ]; then
    echo "API Key present: ${GROQ_API_KEY:0:5}...${GROQ_API_KEY: -4}"
    MODELS=$(curl -s https://api.groq.com/openai/v1/models -H "Authorization: Bearer $GROQ_API_KEY")
    echo "Available models:"
    echo "$MODELS" | jq -r '.data[].id' 2>/dev/null || echo "Failed to fetch models: $MODELS"
else
    echo "✗ GROQ_API_KEY not set"
fi
echo ""

echo "=== 5. BUDGET DATABASE STATE ==="
./budgetd.sh status
echo ""

echo "=== 6. SQLITE DATABASE CHECK ==="
if command -v sqlite3 &> /dev/null; then
    echo "SQLite version: $(sqlite3 --version)"
    echo "Tables in conversations.db:"
    sqlite3 /home/epharr/.openclaw/workspace/memory/conversations.db ".tables" 2>/dev/null || echo "No DB yet"
    echo "Message count by thread:"
    sqlite3 /home/epharr/.openclaw/workspace/memory/conversations.db "SELECT thread_id, COUNT(*) FROM messages GROUP BY thread_id;" 2>/dev/null || echo "No messages"
else
    echo "SQLite not installed"
fi
echo ""

echo "=== 7. SYSTEM RESOURCES ==="
echo "Disk space:"
df -h /home/epharr/.openclaw | tail -1
echo ""
echo "Memory:"
free -h | grep Mem
echo ""

echo "=== END DIAGNOSTICS ==="