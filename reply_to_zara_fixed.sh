#!/usr/bin/env bash

# Load API key
if [[ -f .env ]]; then
  export $(grep -v '^#' .env | xargs)
fi
API_KEY="$AGENTMAIL_API_KEY"
if [[ -z "$API_KEY" ]]; then
  echo "AGENTMAIL_API_KEY not set" >&2
  exit 1
fi

INBOX_ID="zara1@agentmail.to"

# List messages
LIST_MSG_RESP=$(curl -s -H "Authorization: Bearer $API_KEY" "https://api.agentmail.to/v0/inboxes/$INBOX_ID/messages")
MESSAGE_ID_RAW=$(python -c "import json, sys; obj=json.loads(sys.argv[1]); msgs=obj.get('messages', []); first=msgs[0] if msgs else {}; print(first.get('message_id') or first.get('id') or '')" "$LIST_MSG_RESP")

if [[ -z "$MESSAGE_ID_RAW" ]]; then
  echo "No messages found in inbox $INBOX_ID" >&2
  echo "Response: $LIST_MSG_RESP" >&2
  exit 1
fi

echo "Raw message ID: $MESSAGE_ID_RAW"
# Remove leading/trailing angle brackets if present
MESSAGE_ID="${MESSAGE_ID_RAW#<}"
MESSAGE_ID="${MESSAGE_ID%>}"

# URL‑encode the cleaned ID
ENCODED_ID=$(python -c "import urllib.parse, sys; print(urllib.parse.quote(sys.argv[1], safe=''))" "$MESSAGE_ID")

echo "Encoded message ID: $ENCODED_ID"

# Send reply
REPLY_RESP=$(curl -s -X POST \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"text": "Thanks for your email!"}' \
  "https://api.agentmail.to/v0/inboxes/$INBOX_ID/messages/$ENCODED_ID/reply")

echo "Reply response: $REPLY_RESP"

if echo "$REPLY_RESP" | grep -q "message_id"; then
  echo "✅ Reply sent successfully"
else
  echo "⚠️ Reply may have failed"
fi
