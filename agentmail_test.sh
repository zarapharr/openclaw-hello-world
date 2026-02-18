#!/usr/bin/env bash

# Load the API key from .env
if [[ -f .env ]]; then
  export $(grep -v '^#' .env | xargs)
fi

API_KEY="$AGENTMAIL_API_KEY"
if [[ -z "$API_KEY" ]]; then
  echo "Error: AGENTMAIL_API_KEY not set in .env"
  exit 1
fi

# -------------------------------------------------
# 1️⃣ List existing inboxes (use the first one)
# -------------------------------------------------
LIST_RESP=$(curl -s -H "Authorization: Bearer $API_KEY" https://api.agentmail.to/v0/inboxes)
# Extract the full inbox ID (including the @domain) using Python
INBOX_ID=$(python -c "import json, sys; obj=json.loads(sys.argv[1]); inboxes=obj.get('inboxes', []); \
first = inboxes[0] if inboxes else {}; inbox = first.get('inbox_id') or first.get('inboxId') or ''; print(inbox)" "$LIST_RESP")

if [[ -z "$INBOX_ID" ]]; then
  echo "Failed to obtain an existing inbox. Response:" >&2
  echo "$LIST_RESP" >&2
  exit 1
fi

echo "Using existing inbox ID: $INBOX_ID"

# -------------------------------------------------
# 2️⃣ Send the test email via that inbox
# -------------------------------------------------
SEND_RESP=$(curl -s -X POST \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"to":["wirelesseric1@gmail.com"],"subject":"Test from OpenClaw","text":"This is a test email sent via the AgentMail OpenClaw integration."}' \
  "https://api.agentmail.to/v0/inboxes/$INBOX_ID/messages")

echo "Send response: $SEND_RESP"

# -------------------------------------------------
# 3️⃣ Report result
# -------------------------------------------------
if echo "$SEND_RESP" | grep -q "message_id"; then
  echo "✅ Email was accepted for delivery. Check your Gmail inbox shortly."
else
  echo "⚠️ Email may not have been sent. See response above."
fi
