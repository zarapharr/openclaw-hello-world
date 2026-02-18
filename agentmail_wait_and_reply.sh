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

INBOX_ID="nastyidea67@agentmail.to"
MAX_ATTEMPTS=6
SLEEP_SEC=10

for ((i=1;i<=MAX_ATTEMPTS;i++)); do
  echo "Attempt $i: checking inbox for messages..."
  LIST_MSG_RESP=$(curl -s -H "Authorization: Bearer $API_KEY" "https://api.agentmail.to/v0/inboxes/$INBOX_ID/messages")
  COUNT=$(echo "$LIST_MSG_RESP" | python -c "import json, sys; obj=json.loads(sys.argv[1]); print(len(obj.get('messages', [])))" "$LIST_MSG_RESP")
  if [[ "$COUNT" -gt 0 ]]; then
    MESSAGE_ID=$(python -c "import json, sys; obj=json.loads(sys.argv[1]); msgs=obj.get('messages', []); first=msgs[0]; print(first.get('message_id') or first.get('id') or '')" "$LIST_MSG_RESP")
    echo "Found message ID: $MESSAGE_ID"
    # Send reply
    REPLY_RESP=$(curl -s -X POST \
      -H "Authorization: Bearer $API_KEY" \
      -H "Content-Type: application/json" \
      -d '{"text": "Thanks for your email!"}' \
      "https://api.agentmail.to/v0/inboxes/$INBOX_ID/messages/$MESSAGE_ID/reply")
    echo "Reply response: $REPLY_RESP"
    if echo "$REPLY_RESP" | grep -q "message_id"; then
      echo "✅ Reply sent"
    else
      echo "⚠️ Reply may have failed"
    fi
    exit 0
  else
    echo "No messages yet. Waiting $SLEEP_SEC seconds..."
    sleep $SLEEP_SEC
  fi
done

echo "No messages arrived after $MAX_ATTEMPTS attempts."
exit 1
